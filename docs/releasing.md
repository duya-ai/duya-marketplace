# Validating and releasing packages

## Prepare a version

1. Make package changes under `plugins/<name>/`. Increase the version in its canonical `duya-plugin.json` when an already released payload changes. Do not overwrite the files or hashes for a published version.
2. Review which files go into the release. Update `scripts/release-files.json` for that package. Check provenance and licenses, and exclude credentials, generated user data, dependencies and fixtures. Declare a UI entry in the manifest before including it.
3. Generate the distributed indexes, then verify the generator is reproducible:

   ```sh
   python3 scripts/generate-v1.py
   python3 scripts/generate-v1.py --check
   ```

4. Review the diff. The package release index at `dist/catalog/<name>/<version>.json` must contain the intended manifest and only the intended UTF-8 files. The searchable `marketplace-v3.json` contains the release index path and its SHA-256. The generator also writes the v2 and v1 compatibility indexes and does not edit the legacy `marketplace.json`.
5. Test the exact package with the matching Duya client before release. Set `DUYA_MARKETPLACE_CATALOG_FILE` to an absolute path to this checkout's `marketplace-v3.json`. Use a disposable user/profile or a dedicated test environment, not a personal installation. Confirm that the expected version installs, surfaces only its declared contributions, and disables cleanly. For a skill, check a new local session: existing sessions do not get new mounts retroactively.

For Presentations, the offline render-and-publish check requires LibreOffice and Poppler:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test-publish-pptx-preview.py
```

On a supported client, also select the output folder in the workbench, flip through the preview, then publish a new revision and check refresh. A live handle can check for updates; with snapshot import, the user must select the new snapshot. The helper is a publisher of derived pages, not a workspace watcher or a write API for the plugin.

## CI and publication

The [validation workflow](../.github/workflows/marketplace-validate.yml) runs on pull requests and pushes to `main`. It verifies generated indexes and digests, the starter and real PPTX rendering. Run its checks locally before opening a PR. Keep source files, the manifest, the allowlist and any generated descriptor/catalog changes in the same review. The validation workflow is not a release-publishing job.

Publication is manual: after review and successful checks, a maintainer brings the approved changes into the configured catalog branch and checks that the client can discover and install the exact new version from that source. Do not push a draft index to the live branch to test it. Install checksum mismatches are a reason to inspect the release, not to disable verification.

## What is trusted

The local installer checks namespace and package identity, relative paths, byte counts and SHA-256, then promotes the staged install. It does not execute install hooks, start agents or MCP providers, or grant a sandbox new permissions. HTTPS and content hashes protect delivery against mismatches; they are not publisher signatures. Enablement and use of any later user-granted resource are separate from installation.
