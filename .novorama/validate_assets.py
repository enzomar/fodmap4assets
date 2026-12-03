"""Validate image signatures without rewriting public asset names."""
import json
from pathlib import Path

def inspect_assets(root):
    data = json.loads((root / "en.json").read_text())
    if not isinstance(data, dict) or not data or not (root / "index.html").is_file():
        raise ValueError("Invalid asset manifest or missing index")
    paths = list((root / "ingredients").glob("*.jpeg")) + list((root / "categories").glob("*.jpeg"))
    if not paths:
        raise ValueError("No images found")
    mismatch = 0
    for path in paths:
        with path.open("rb") as stream:
            header = stream.read(16)
        if header.startswith(bytes.fromhex("ffd8")):
            continue
        if header.startswith(bytes.fromhex("89504e470d0a1a0a")) or (header[:4] == b"RIFF" and header[8:12] == b"WEBP"):
            mismatch += 1
        else:
            raise ValueError("Unrecognized image signature: " + path.name)
    return mismatch

if __name__ == "__main__":
    print(f"Asset manifest and image signatures verified; {inspect_assets(Path.cwd())} filename/format mismatches")
