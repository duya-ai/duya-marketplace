# Presentation preview publication proof

`publish-preview.py` is a plugin-side helper, not an installed Duya viewer or a public storage contract. An authorized caller first hashes the deck and renders numbered PNG pages into a fresh temporary directory using its existing tool grants. The helper verifies the deck still matches that hash and publishes a complete local revision; it does not launch rendering, watch workspaces, or hand paths to an iframe.

```sh
python3 plugins/presentations/skills/duya-pptx/scripts/publish-preview.py file.pptx rendered-pngs preview-output --source-sha256 "$HASH_BEFORE_RENDER"
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test-publish-pptx-preview.py
```

The acceptance test uses LibreOffice and Poppler and generates real two-page PPTX files offline. It checks image resource hashes, version updates, idempotent publication and that stale publication does not replace the previous pointer.

Output must be a dedicated, caller-owned directory. Old revisions are intentionally retained. Resource authorization, delivery and lease-based cleanup are not implemented here. Do not map this directory into an extension, ship these test files through the catalog, or use the attachment store to make the proof appear end to end.
