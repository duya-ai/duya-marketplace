#!/usr/bin/env python3
"""Generate the current and backwards-compatible catalogs from flat canonical plugin manifests and list legacy packages for migration."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLISHER = "duya-official"
HOST_CONNECTORS = frozenset({"github", "clickup"})
SAFE_PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")

def descriptor(path: str, data: bytes):
    return {"path": path, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}

def serialize(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()

def release_files(folder: Path, manifest: dict, allowed: list[str]):
    files = []
    skill_root = manifest.get("assets", {}).get("skillsDir")
    ui = manifest.get("contributes", {}).get("ui")
    connector = manifest.get("contributes", {}).get("connector")
    if manifest["marketplace"]["kind"] == "connector":
        if (connector not in HOST_CONNECTORS or manifest["id"] != f"{PUBLISHER}.{connector}"
                or manifest.get("contributes") != {"connector": connector}
                or "assets" in manifest or allowed):
            raise ValueError(f"Unsupported host connector package: {folder}")
        return files
    if connector:
        raise ValueError(f"Connector contribution requires connector package kind: {folder}")
    if manifest["marketplace"]["kind"] != ("sandbox-view" if ui else "skill-pack"):
        raise ValueError(f"Marketplace kind does not match contributions: {folder}")
    declared_ui = {ui["entry"], *ui.get("assets", [])} if ui else set()
    if ui and (ui.get("trustTier", "sandbox-iframe") != "sandbox-iframe" or ui.get("scopes")):
        raise ValueError(f"Marketplace UI is not unprivileged: {folder}")
    if not declared_ui.issubset(allowed) or len(allowed) != len(set(allowed)):
        raise ValueError(f"Missing UI entry or duplicate release files: {folder}")
    if skill_root not in (None, "skills"):
        raise ValueError(f"Unsupported Marketplace skill root: {folder}")
    skill_entries = 0
    for target in sorted(allowed):
        if (not SAFE_PATH.fullmatch(target) or any(part.startswith(".") or part == "node_modules"
                                                   for part in target.split("/"))):
            raise ValueError(f"Unexpected file: {target}")
        is_skill = skill_root == "skills" and bool(re.fullmatch(r"skills/[A-Za-z0-9_-]+/SKILL\.md", target))
        is_reviewed_helper = skill_root == "skills" and bool(re.fullmatch(
            r"skills/[A-Za-z0-9_-]+/scripts/[A-Za-z0-9_-]+\.py", target))
        if not is_skill and not is_reviewed_helper and target not in declared_ui:
            raise ValueError(f"Release file does not match a contribution: {target}")
        file = folder / target
        if not file.is_file() or file.resolve() != file or not file.is_relative_to(folder):
            raise ValueError(f"Release input is not a plain package file: {file}")
        data = file.read_bytes()
        data.decode("utf-8")
        limit = 65536 if is_skill else 2 * 1024 * 1024
        if not 0 < len(data) <= limit:
            raise ValueError(f"File is empty or too large: {target}")
        skill_entries += is_skill
        files.append({**descriptor(target, data), "source": file.relative_to(ROOT).as_posix()})
    if (skill_root and not skill_entries) or not files or len(files) > 512 or sum(row["bytes"] for row in files) > 8 * 1024 * 1024:
        raise ValueError(f"Missing skill entry or package exceeds limits: {folder}")
    return files

def listing_details(folder: Path, manifest: dict, legacy=False):
    contributes = manifest.get("contributes", {})
    tags = []
    if not legacy:
        if contributes.get("connector"):
            tags.append("mcp")
        if manifest.get("agent") or contributes.get("workerHarnesses"):
            tags.append("harness")
        if (ui := contributes.get("ui")):
            tags.append("ui")
            entry = folder / ui["entry"]
            marker = '<script type="application/json" id="duya-workbench-ui">'
            parts = entry.read_text(encoding="utf-8").split(marker)
            if len(parts) == 2:
                declaration = json.loads(parts[1].split("</script>", 1)[0])
                if declaration.get("themes") or declaration.get("tokens"):
                    tags.append("theme")
        if contributes.get("themes"):
            tags.append("theme")
        if manifest.get("assets", {}).get("skillsDir"):
            tags.append("skill")
        if contributes.get("providers"):
            tags.append("provider")
    else:
        if manifest.get("extensions", {}).get("com.duya.client", {}).get("apps"):
            tags.append("ui")
        if (folder / "skills").is_dir():
            tags.append("skill")
        if (folder / "mcp/servers.json").is_file() or (folder / ".app.json").is_file():
            tags.append("mcp")
    result = {"contributions": tags} if tags else {}
    source = folder / "README.md"
    if not legacy and source.is_file() and source.resolve() == source:
        readme = source.read_text(encoding="utf-8").strip()
        if not 0 < len(readme) <= 8000:
            raise ValueError(f"Package README must have up to 8000 characters: {folder}")
        result["readme"] = readme
    return result


def generate():
    legacy = json.loads((ROOT / "marketplace.json").read_bytes())
    policy = json.loads((ROOT / "scripts/release-files.json").read_bytes())
    if legacy["name"] != PUBLISHER:
        raise ValueError("Unexpected catalog publisher")
    old_entries = {item["name"]: item for item in legacy["plugins"]}
    root = ROOT / "plugins"
    canonical = {path.parent.name: path for path in root.glob("*/duya-plugin.json")}
    if canonical.keys() != policy.keys():
        raise ValueError("Every canonical manifest needs an explicit release-files review")
    outputs, listings = {}, []
    for name in sorted(old_entries.keys() | canonical.keys()):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError(f"Invalid plugin folder: {name}")
        folder = root / name
        plugin_id = f"{PUBLISHER}.{name}"
        category = {"category": old_entries[name]["category"]} if name in old_entries else {}
        if name in canonical:
            if folder.resolve() != folder or canonical[name].is_symlink():
                raise ValueError(f"Canonical plugin paths must not be symbolic links: {name}")
            manifest = json.loads(canonical[name].read_bytes())
            metadata = manifest["marketplace"]
            version = manifest["version"]
            if (manifest["schemaVersion"] != 1 or manifest["id"] != plugin_id or metadata["publisher"] != PUBLISHER
                    or not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version)):
                raise ValueError(f"Invalid manifest identity: {name}")
            artifact = serialize({"schemaVersion": 1, "manifest": manifest, "files": release_files(folder, manifest, policy[name])})
            relative = f"dist/catalog/{name}/{version}.json"
            outputs[ROOT / relative] = artifact
            listings.append({"id": plugin_id, "name": manifest["name"], "version": version, "publisher": PUBLISHER,
                             "description": manifest["description"], **category, **listing_details(folder, manifest), "availability": "installable",
                             "kind": metadata["kind"], "artifact": descriptor(relative, artifact)})
        else:
            old = old_entries[name]
            if old["source"] != {"source": "local", "path": f"./plugins/{name}"}:
                raise ValueError(f"Unexpected legacy source for {name}")
            old_manifest = json.loads((folder / ".duya-plugin/plugin.json").read_bytes())
            display_name = old_manifest.get("interface", {}).get("displayName", name)
            listings.append({"id": plugin_id, "name": display_name, "version": old_manifest["version"], "publisher": PUBLISHER,
                             "description": old_manifest.get("description", display_name), **category, **listing_details(folder, old_manifest, legacy=True), "availability": "migration-required",
                             "kind": "legacy", "reason": "This legacy plugin requires a compatibility review before installation."})
    # The URL denotes the host's connector capability cohort. The JSON schema is
    # still version 2; older v2 clients would reject an unrecognized connector.
    outputs[ROOT / "marketplace-v3.json"] = serialize(
        {"schemaVersion": 2, "id": PUBLISHER, "name": "Duya Official", "plugins": listings})
    v2_listings = [listing for listing in listings if listing["id"] != f"{PUBLISHER}.clickup"]
    outputs[ROOT / "marketplace-v2.json"] = serialize(
        {"schemaVersion": 2, "id": PUBLISHER, "name": "Duya Official", "plugins": v2_listings})
    # Keep the previously published GitHub skill and its immutable artifact
    # installable on clients that do not recognize host connectors.
    old_github = json.loads((ROOT / "scripts/compat/github-v1.json").read_text())
    legacy_listings = [old_github if row["id"] == old_github["id"] else row for row in v2_listings]
    outputs[ROOT / "marketplace-v1.json"] = serialize(
        {"schemaVersion": 1, "id": PUBLISHER, "name": "Duya Official", "plugins": legacy_listings})
    return outputs

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Check for stale generated files without modifying the repo.")
    args = parser.parse_args()
    for path, data in generate().items():
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                raise SystemExit(f"Out of date: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    print("Duya Marketplace: current and compatibility catalogs verified")

if __name__ == "__main__":
    main()
