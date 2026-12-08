#!/usr/bin/env python3
"""Offline acceptance: real PPTX -> PDF -> PNG -> versioned local publication."""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "plugins/presentations/skills/duya-pptx/scripts/publish-preview.py"
spec = importlib.util.spec_from_file_location("publish_pptx_preview", MODULE)
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)

NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
      'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
      'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" '
      'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.2"')
MIMETYPE = "application/vnd.oasis.opendocument.presentation"


def make_slides(path, labels):
    slides = "".join(
        f'<draw:page draw:name="Page {i}"><draw:frame svg:x="2cm" svg:y="2cm" svg:width="18cm" svg:height="4cm">'
        f'<draw:text-box><text:p>{label}</text:p></draw:text-box></draw:frame></draw:page>'
        for i, label in enumerate(labels, 1)
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("mimetype", MIMETYPE)
        archive.writestr("content.xml", f'<office:document-content {NS}><office:body><office:presentation>'
                         f'{slides}</office:presentation></office:body></office:document-content>')
        archive.writestr("META-INF/manifest.xml", f'''<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0">
<manifest:file-entry manifest:full-path="/" manifest:media-type="{MIMETYPE}"/>
<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
</manifest:manifest>''')


@unittest.skipUnless(all(shutil.which(tool) for tool in ["libreoffice", "pdftoppm", "pdftotext"]), "Requires LibreOffice and Poppler")
class RealDeck(unittest.TestCase):
    def test_real_pages_revision_retry_and_failed_stale_publication(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            output = base / "store"
            temp_profile = (base / "lo-profile").as_uri()

            def render(labels):
                workspace = base / ("one" if labels[0] == "First slide" else "two")
                workspace.mkdir()
                source = workspace / "example.odp"
                make_slides(source, labels)
                for extension, source_ext in [("pptx", "odp"), ("pdf", "pptx")]:
                    subprocess.run(["libreoffice", f"-env:UserInstallation={temp_profile}", "--headless",
                                    "--convert-to", extension, "--outdir", str(workspace),
                                    str(source.with_suffix("." + source_ext))], check=True, capture_output=True, timeout=35)
                pdf = source.with_suffix(".pdf")
                text = subprocess.check_output(["pdftotext", str(pdf), "-"], timeout=15).decode()
                for label in labels:
                    self.assertIn(label, text)
                subprocess.run(["pdftoppm", "-r", "96", "-png", str(pdf), str(workspace / "page")],
                               check=True, timeout=20)
                return source.with_suffix(".pptx"), workspace

            deck, pages = render(["First slide", "Second slide"])
            old_hash = publisher.file_hash(deck)
            first = publisher.publish(deck, pages, output, old_hash)
            index_path = output / "revisions" / first / "index.json"
            raw_index = index_path.read_bytes()
            self.assertEqual(hashlib.sha256(raw_index).hexdigest(), first)
            index = json.loads(raw_index)
            self.assertEqual(len(index["pages"]), 2)
            for page in index["pages"]:
                data = (index_path.parent / page["resource"]).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), page["sha256"])
            self.assertEqual(publisher.publish(deck, pages, output, old_hash), first)
            new_deck, new_pages = render(["Revised first slide", "Second slide"])
            with self.assertRaisesRegex(ValueError, "changed"):
                publisher.publish(new_deck, new_pages, output, old_hash)
            self.assertEqual(json.loads((output / "current.json").read_text())["revision"], first)
            smoke = os.environ.get("DUYA_PREVIEW_SMOKE_ROOT")
            if smoke:
                shutil.copytree(output, Path(smoke) / "first")
            second = publisher.publish(new_deck, new_pages, output, publisher.file_hash(new_deck))
            if smoke:
                shutil.copytree(output, Path(smoke) / "next")
            self.assertNotEqual(first, second)
            self.assertTrue(index_path.is_file())
            self.assertEqual(json.loads((output / "current.json").read_text())["revision"], second)


if __name__ == "__main__":
    unittest.main()
