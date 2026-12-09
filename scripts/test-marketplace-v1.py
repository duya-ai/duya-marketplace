#!/usr/bin/env python3
"""Verify the catalog is a projection of the canonical package contracts."""
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

module_file = Path(__file__).with_name("generate-v1.py")
spec = importlib.util.spec_from_file_location("generate_catalog", module_file)
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)
root = generator.ROOT


class CurrentCatalog(unittest.TestCase):
    def test_canonical_manifests_and_assets_are_authoritative(self):
        outputs = generator.generate()
        catalog = json.loads(outputs[root / "marketplace-v3.json"])
        names = {"clickup", "documents", "github", "pdf", "presentations", "spreadsheets", "theme-presets"}
        self.assertEqual({row["id"] for row in catalog["plugins"]}, {"duya-official."+name for name in names})
        self.assertEqual({folder.name for folder in (root / "plugins").iterdir() if folder.is_dir()}, names | {"notion"})
        self.assertTrue(all(row["availability"] == "installable" for row in catalog["plugins"]))
        legacy = json.loads((root / "marketplace.json").read_bytes())
        self.assertEqual({row["name"] for row in legacy["plugins"]}, names - {"theme-presets", "clickup"})
        for row in catalog["plugins"]:
            if row["availability"] != "installable":
                self.assertNotIn("artifact", row)
                continue
            name = row["id"].removeprefix(generator.PUBLISHER + ".")
            descriptor = row["artifact"]
            payload = outputs[root / descriptor["path"]]
            self.assertEqual(len(payload), descriptor["bytes"])
            self.assertEqual(hashlib.sha256(payload).hexdigest(), descriptor["sha256"])
            index = json.loads(payload)
            self.assertEqual(index["manifest"], json.loads((root / "plugins" / name / "duya-plugin.json").read_bytes()))
            for f in index["files"]:
                self.assertEqual(f["source"], f"plugins/{name}/{f['path']}")
                raw = (root / f["source"]).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
                self.assertEqual(len(raw), f["bytes"])

    def test_github_connector_contains_no_skills_or_executable_payload(self):
        outputs = generator.generate()
        current = json.loads(outputs[root / "marketplace-v3.json"])
        old = json.loads(outputs[root / "marketplace-v1.json"])
        github = next(row for row in current["plugins"] if row["id"] == "duya-official.github")
        compat = next(row for row in old["plugins"] if row["id"] == github["id"])
        self.assertEqual(github["contributions"], ["mcp"])
        self.assertEqual(github["kind"], "connector")
        self.assertEqual(compat["availability"], "installable")
        self.assertEqual(compat["version"], "0.1.0")
        artifact = (root / compat["artifact"]["path"]).read_bytes()
        self.assertEqual(hashlib.sha256(artifact).hexdigest(), compat["artifact"]["sha256"])
        for entry in json.loads(artifact)["files"]:
            self.assertEqual(hashlib.sha256((root / entry["source"]).read_bytes()).hexdigest(), entry["sha256"])
        package = json.loads(outputs[root / github["artifact"]["path"]])
        self.assertEqual(package["files"], [])
        self.assertEqual(package["manifest"]["contributes"], {"connector": "github"})

    def test_clickup_has_no_payload_and_cannot_impersonate_a_connector(self):
        outputs = generator.generate()
        current = json.loads(outputs[root / "marketplace-v3.json"])
        old = json.loads(outputs[root / "marketplace-v1.json"])
        clickup = next(row for row in current["plugins"] if row["id"] == "duya-official.clickup")
        self.assertEqual(clickup["contributions"], ["mcp"])
        self.assertEqual(clickup["kind"], "connector")
        for compatibility in (old, json.loads(outputs[root / "marketplace-v2.json"])):
            self.assertNotIn(clickup["id"], {row["id"] for row in compatibility["plugins"]})
        package = json.loads(outputs[root / clickup["artifact"]["path"]])
        self.assertEqual(package["files"], [])
        self.assertEqual(package["manifest"]["contributes"], {"connector": "clickup"})
        with self.assertRaises(ValueError):
            generator.release_files(root / "plugins/clickup", {**package["manifest"], "contributes": {"connector": "github"}}, [])

    def test_declarative_connectors_use_current_catalog_only(self):
        outputs = generator.generate()
        v4 = json.loads(outputs[root / "marketplace-v4.json"])
        self.assertEqual(v4["schemaVersion"], 3)
        expected = {"github": "broker", "clickup": "cimd", "notion": "auto"}
        for row in (r for r in v4["plugins"] if r["kind"] == "connector"):
            name = row["id"].split(".", 1)[1]
            payload = outputs[root / row["artifact"]["path"]]
            self.assertEqual(hashlib.sha256(payload).hexdigest(), row["artifact"]["sha256"])
            artifact = json.loads(payload)
            self.assertEqual(artifact["files"], [])
            declaration = dict(artifact["manifest"]["contributes"]["connector"])
            self.assertEqual(declaration["auth"]["registration"], expected[name])
            self.assertNotIn("clientSecret", declaration["auth"])
            self.assertNotIn("brokerUrl", declaration["auth"])
            declaration["version"] = row["version"]
            self.assertEqual(declaration, json.loads((root / "plugins" / name / "connector.json").read_bytes()))
        v3 = json.loads(outputs[root / "marketplace-v3.json"])
        self.assertNotIn("duya-official.notion", [item["id"] for item in v3["plugins"]])

    def test_theme_is_inert_and_contains_three_named_presets(self):
        folder = root / "plugins/theme-presets"
        manifest = json.loads((folder / "duya-plugin.json").read_bytes())
        ui = manifest["contributes"]["ui"]
        self.assertEqual(set(ui), {"entry", "targets", "trustTier"})
        self.assertEqual(ui["trustTier"], "sandbox-iframe")
        html = (folder / ui["entry"]).read_text()
        self.assertEqual(html.count("<script"), 1)
        content = json.loads(html.split('id="duya-workbench-ui">', 1)[1].split("</script>", 1)[0])
        self.assertEqual(content["views"], [])
        self.assertEqual([entry["id"] for entry in content["themes"]], ["apple", "github", "windows"])
        for mode in ("light", "dark"):
            for palette in content["themes"]:
                self.assertIn("accent", palette[mode])
                for value in palette[mode].values():
                    self.assertRegex(value, r"^#[0-9a-f]{6}$")

    def test_packaging_refuses_files_outside_declared_contributions(self):
        folder = root / "plugins/documents"
        manifest = json.loads((folder / "duya-plugin.json").read_bytes())
        for invalid in ["README.md", ".duya-plugin/plugin.json", "../notion/duya-plugin.json"]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                generator.release_files(folder, manifest, [invalid])

    def test_template_has_one_unprivileged_declaration(self):
        starter = root / "templates/workbench-ui"
        manifest = json.loads((starter / "duya-plugin.json").read_bytes())
        ui = manifest["contributes"]["ui"]
        self.assertEqual(ui["trustTier"], "sandbox-iframe")
        self.assertFalse(ui.get("scopes"))
        html = (starter / ui["entry"]).read_text()
        marker = '<script type="application/json" id="duya-workbench-ui">'
        self.assertEqual(html.count(marker), 1)
        declaration = json.loads(html.split(marker)[1].split("</script>")[0])
        self.assertEqual(declaration["version"], 1)
        self.assertEqual({v["point"] for v in declaration["views"]}, {"workbench.panel/v1", "workbench.sidebar/v1"})
        self.assertIn("accent", declaration["tokens"])


if __name__ == "__main__":
    unittest.main()
