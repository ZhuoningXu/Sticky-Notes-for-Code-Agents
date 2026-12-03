#!/usr/bin/env python3
"""Build the Claude upload archive from an explicit source-file allowlist.

This only creates a local ZIP. It never installs, uploads, reads notes or changes
host settings. The archive contains the manifest and the draft bridge code.
"""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "development/integrations/claude-code"
FILES = (".claude-plugin/plugin.json", "hooks/hooks.json", "hooks/register.js", "hooks/protocol.js")


def package(output):
    manifest = json.loads((PLUGIN / FILES[0]).read_text())
    output = output.resolve()
    if output.suffix != ".zip":
        raise ValueError("Choose a .zip output file")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".tmp")
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in FILES:
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (PLUGIN / name).read_bytes())
    temporary.replace(output)
    return {"path": str(output), "version": manifest["version"], "files": list(FILES),
            "bytes": output.stat().st_size, "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "development/.runs/sticky-notes-bridge.zip")
    args = parser.parse_args()
    print(json.dumps(package(args.output), indent=2))
