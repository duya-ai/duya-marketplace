# Duya Marketplace

The [official catalog](https://github.com/duya-ai/duya-marketplace) for Duya plug-ins. A package lives at `plugins/<name>/` and can combine several capabilities. It does not move to a different directory just because it adds a panel, theme, or service.

## Find and install

On Desktop, open **Settings → Plug-ins → Marketplace**. Web can browse the same catalog, but installation is local to Desktop, TUI, and CLI. In TUI, use `/marketplace`, or use the CLI:

```sh
duya plugin marketplace list
duya plugin marketplace show duya-official.documents
duya plugin marketplace install duya-official.documents 0.3.0
```

The [current v3 index](marketplace-v3.json) contains seven packages. Earlier clients keep using the [v2 index](marketplace-v2.json) or [v1 index](marketplace-v1.json):

| Package | What it adds |
| --- | --- |
| [Documents](plugins/documents/) | Word editing and layout guidance |
| [PDF](plugins/pdf/) | Extraction, editing, and verification guidance |
| [Presentations](plugins/presentations/) | Authoring skill and a read-only preview panel on compatible clients |
| [Spreadsheets](plugins/spreadsheets/) | Workbook design and verification guidance |
| [GitHub](plugins/github/) | Connect an account to use GitHub’s read-only repository, issue and PR tools |
| [ClickUp](plugins/clickup/) | Browser sign-in and read-only task, workspace, and document tools |
| [Workbench themes](plugins/theme-presets/) | Apple-inspired, GitHub-style and Windows-inspired light/dark palettes |

Presentation preview only reads a folder you explicitly choose. GitHub is a connector-only package; repository access requires separate GitHub authorization. The theme adds only color tokens, not scripts or permissions.

ClickUp requires a Desktop release with the matching host connector. It does not appear in compatibility catalogs.

## Repository map

```text
marketplace-v3.json         Generated index consumed by current clients
marketplace-v2.json         Compatibility index before ClickUp support
marketplace-v1.json         Compatibility index for older clients
marketplace.json            Compatibility index for legacy clients
dist/catalog/<name>/<version>.json
                            Generated release manifest and asset hashes
plugins/<name>/             One directory per plug-in
  duya-plugin.json          Canonical manifest for a migrated plug-in
  skills/  ui/  mcp/        Optional contribution directories
  harness/  themes/         Optional contribution directories
  providers/  assets/       Optional contribution and display directories
  tests/                    Package-owned tests, not shipped by default
templates/                  Runnable development starters
scripts/                    Index generation, release checks and acceptance tests
docs/                       Authoring, releasing and migration guides
.github/workflows/          CI checks
```

These names are conventions, not triggers. Duya discovers entries declared in the manifest, and the Marketplace ships only reviewed files. The current installer accepts skill packs and unprivileged sandbox views; not every directory shown above is supported for public distribution.

## Work on a package

- [Author a plug-in and choose contribution directories](docs/authoring.md)
- [Start from the static workbench template](templates/workbench-ui/)
- [Validate, package and release a version](docs/releasing.md)
- [Migrate a legacy package without widening permissions](docs/legacy-migration.md)

Use `python3 scripts/generate-v1.py` to regenerate the indexes and `python3 scripts/generate-v1.py --check` to check them. Do not hand-edit the generated files or use the legacy generator to publish v1 packages.
