# Authoring a Marketplace plug-in

Keep one directory under `plugins/<name>/`. The suggested directories below describe responsibilities, not capability discovery. Add a directory only when the package has something to put in it.

| Directory | Use | Marketplace v1 distribution today |
| --- | --- | --- |
| `skills/` | Agent guidance, `SKILL.md`, and reviewed portable helpers | Yes, declared by `assets.skillsDir: "skills"` |
| `ui/` | Panel, sidebar contribution, or a supported renderer declaration | Yes, unprivileged sandbox view only |
| `mcp/` | MCP configuration and service code | Convention only; installation does not start or authorize services |
| `harness/` | Independent agent or harness logic | Convention only; agent programs are not installed |
| `themes/` | Theme assets or design tokens | Convention only as a separate package entry; a sandbox declaration can contribute supported tokens |
| `providers/` | Implementation of an extension resource service | Convention only; provider processes are not installed |
| `assets/` | Icons, screenshots, licensing or other presentation material | Not copied by default; distribution is limited to supported, reviewed assets |
| `tests/` | Local package checks and fixtures | Maintainer-only by default |

For a current official package, `plugins/<name>/duya-plugin.json` owns its name, ID, version, description and contribution entries. Its ID is `duya-official.<name>`. Use `schemaVersion: 1`, `marketplace.publisher: "duya-official"`, and a kind accepted by the installer: `skill-pack` for skills or `sandbox-view` for a UI package. A sandbox view can include reviewed skills; it remains one package. The reviewed GitHub package uses `connector`, a host-owned contribution with no installable files; it cannot declare endpoints or executable code. Use [the Presentations manifest](../plugins/presentations/duya-plugin.json) for an example of a combined package.

The index generator discovers canonical manifests directly beneath `plugins/`. `scripts/release-files.json` is the separate allowlist of files that are safe to distribute. It does not redeclare the ID, version, or contribution API. Adding a source file to a directory is not enough to ship it. Generated release descriptors copy the canonical manifest and add file hashes and sizes; do not use a generated descriptor as an authoring source.

## Add a workbench view

1. Copy [the starter](../templates/workbench-ui/) to a new local plug-in directory.
2. Change its ID and name. Point `contributes.ui.entry` at the HTML file. Declare the supported targets and keep `trustTier: "sandbox-iframe"` without scopes.
3. Put the contribution in the entry's inert `application/json` block with ID `duya-workbench-ui`. Define each view ID, title and mount point there once. Available examples are `workbench.panel/v1`, `workbench.sidebar/v1`, and a Design Token override such as `accent`. The Host decides which spots and tokens it supports; the declaration is not executable code.
4. Refresh Plugin Hub, enable the plug-in, and open Coding. Check that the panel is visible alongside Files and Changes, and that disabling removes the additions. This works independently of publishing an official package.

Keep HTML declarative. Do not depend on scripts inside a static view, privileged RPC, arbitrary workspace paths, or undisclosed network access. The presentation renderer is opt-in and reads only a user-selected preview folder. The root manifest declares its entry; the entry alone specifies the placement and renderer. If the host does not support a declaration, it should omit the contribution rather than fall back to broader permissions.

Next: [prepare a release](releasing.md) or [migrate a legacy package](legacy-migration.md).
