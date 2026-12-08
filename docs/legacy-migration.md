# Migrating a legacy plug-in

`marketplace.json`, package `.duya-plugin/plugin.json` files and any legacy connector metadata are compatibility artifacts for older clients. A legacy-only package can be shown in v1 with a **migration required** reason. It is not automatically rewrapped or considered safe to install. Do not run `scripts/generate-catalog.py` for a v1 release; that historical tool can regenerate existing legacy directories and does not produce the current release descriptors.

1. Keep the package in its existing flat `plugins/<name>/` directory. Inventory its entry points and any client-only APIs, scripts, external assets and grants it expects.
2. Create a root `duya-plugin.json` for only the capabilities that the current installer and host actually support. Keep historical files for legacy clients if needed, but do not repeat editable v1 metadata there.
3. Write or review portable content and licenses. Release only the approved files from `scripts/release-files.json`. Legacy trees, old App/MCP bridges and proprietary helper scripts are not silently included.
4. Validate lifecycle and authorization in the new host. A working backend or a successfully built UI is not proof of safe end-to-end support. If the plug-in still needs unsupported capabilities, leave it marked migration-required with a specific reason.
5. Follow the [release checklist](releasing.md) after the new package works in an isolated client. Keep the legacy index available until the compatible migration is deliberate.
