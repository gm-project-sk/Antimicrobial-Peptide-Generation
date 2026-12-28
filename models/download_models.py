"""Run with Python 3.9+ and curl to restore or verify the local GPT-2 snapshot."""
import hashlib
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVISION = "607a30d783dfa663caf39e06633721c8d4cfcd7e"
BASE = f"https://huggingface.co/openai-community/gpt2/resolve/{REVISION}"


def verify(path, expected, name):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != expected:
        raise SystemExit(f"SHA-256 mismatch for {name}. Move any bad local copy aside and retry.")


def main():
    entries = (ROOT / "SHA256SUMS").read_text().splitlines()
    for entry in entries:
        expected, name = entry.split("  ", 1)
        path = ROOT / name
        if path.exists():
            verify(path, expected, name)
            continue
        print(f"Downloading {name}", flush=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            part = Path(tmp) / path.name
            subprocess.run(["curl", "-fL", "--retry", "3", "--progress-bar",
                            "-o", part, f"{BASE}/{path.name}"], check=True)
            verify(part, expected, name)
            part.rename(path)
    print(f"Verified {len(entries)} GPT-2 files.")


if __name__ == "__main__":
    main()
