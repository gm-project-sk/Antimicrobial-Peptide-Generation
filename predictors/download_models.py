"""Restore the local predictor snapshots with Python 3.9+ and curl."""
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
HASHES = {name: digest for digest, name in (
    line.split("  ", 1) for line in (ROOT / "SHA256SUMS").read_text().splitlines()
)}
TSAMP_REV = "625f89f7e9ea65438a9a5bd386040804728946ac"
# Local path, GitHub repository, exact commit. Parents precede submodules.
REPOS = [
    ("activity/ANIA", "SilverGojo4/ANIA", "7bde436e0b5df8e44f9a598e312bd1944006cb3d"),
    ("activity/ANIA/src/utils/iFeature", "Superzchen/iFeature", "1442083e4a55afa80f82b65be4ef81c976b1282b"),
    ("activity/ANIA/src/utils/logging_toolkit", "SilverGojo4/Logging-Toolkit", "a35c4464873faefc0bebbaa5c05e9a184d0e2d83"),
    ("activity/HydrAMP-MIC", "szczurek-lab/BattleAMP-hydramp-mic-classifier", "af01113a0e3f8240a95ef3f3b820a77ddd37666d"),
    ("activity/LLAMP", "GIST-CSBL/LLAMP", "ca836f7ebe386c347e9462d04f46ce66a92aef47"),
    ("activity/MBC-Attention", "szczurek-lab/BattleAMP-mbc-attention", "df9e03fbc47714a4cf99dac5cd5fe0c572158a4f"),
    ("activity/SenseXAMP", "szczurek-lab/BattleAMP-senseXAMP", "e09c8e0d327e4b1ff71aa007daa4e61b02bd0aed"),
    ("activity/triAMPh", "BirolLab/triAMPh", "bf49522d5327b77b0d51cbe49b4479597a6badc5"),
    ("activity/tsAMP", "YangLab-BUPT/tsAMP", TSAMP_REV),
    ("amp_and_hemolysis/Macrel", "BigDataBiology/macrel", "d2b35eb0e8aa9f57027408b6b72722a9e36f6d5e"),
    ("hemolysis/HemoPI2/source", "raghavagps/hemopi2", "2b67a5c85422b25ae847100ebaa81ad586950928"),
    ("toxicity/ToxiPep", "GGCL7/ToxiPep", "18e5e52dfbaf4274317624b6988aa9ee173fdc21"),
    ("toxicity/ToxinPred3", "raghavagps/toxinpred3", "dcdba833cd48cc8a2090ac90f3319fd9bcb87a1c"),
]
APEX = "417a4441a1e6ef8b10d2352e1c059622d5259f3a"
ENCODER = "16b0dddc26541a33740a1bf084a7030b373622d5"
DRIVE = {
    "activity/LLAMP/model_weight/LLAMP.pth": "1hmfL7uRZsHo4pn0o0nqaqPcntxGJIhE7",
    "activity/SenseXAMP/weights/amp_cls/sensexamp_cls_balanced.ckpt": "18_ag5WLN1j88QymdxumsjBQglmsfyQb8",
    "activity/SenseXAMP/weights/amp_reg/sensexamp_reg_ecoli.ckpt": "1Q3P9qmHOj2oofLkIVmJJiKz9xcoMQ44K",
    "activity/SenseXAMP/weights/amp_reg/sensexamp_reg_saureus.ckpt": "1RR1kyuyYkCv9HoUdP6-MD2Jxj1pBjs_m",
}


def verify(path, name):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != HASHES[name]:
        raise SystemExit(f"SHA-256 mismatch for {name}. Move any bad local copy aside and retry.")


def fetch(url, path, name=None):
    if path.is_file():
        return
    print("Downloading", path.name, flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        part = Path(tmp) / "download"
        subprocess.run(["curl", "-fL", "--retry", "3", "--progress-bar", "-o", part, url], check=True)
        if name:
            verify(part, name)
        part.rename(path)


def unpack(archive, dest, strip=False, only=None, skip_prefix=None):
    with ZipFile(archive) as z:
        for item in z.infolist():
            if item.is_dir() or (only and item.filename != only):
                continue
            relative = item.filename.split("/", 1)[1] if strip else item.filename
            if skip_prefix and relative.startswith(skip_prefix):
                continue
            path = dest / relative
            if not path.resolve().is_relative_to(dest.resolve()):
                raise ValueError(item.filename)
            if path.exists():
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                part = Path(tmp) / "file"
                with z.open(item) as src, part.open("xb") as out:
                    shutil.copyfileobj(src, out)
                part.rename(path)
            if item.external_attr >> 16 & 0o111:
                path.chmod(0o755)


def restore_tsamp(url, dest):
    archive = dest.with_name(f"tsAMP-{TSAMP_REV}.zip")
    fetch(url, archive)
    # The authors' feature directory has 248 distinct DBAMP/dbAMP filename pairs.
    # On a case-insensitive volume, preserve that directory only in the original ZIP.
    alternate = archive.with_suffix(".ZIP")
    skip = "data/AMPesm1v/" if alternate.exists() and alternate.samefile(archive) else None
    if skip:
        print(f"Keeping {skip} in {archive.name} to preserve case-sensitive filenames.")
    unpack(archive, dest, strip=True, skip_prefix=skip)


def main():
    urls = {folder: f"https://codeload.github.com/{repo}/zip/{rev}" for folder, repo, rev in REPOS}
    urls["activity/APEX-Pathogen"] = (
        f"https://gitlab.com/machine-biology-group-public/apex-pathogen/-/archive/{APEX}/apex-pathogen-{APEX}.zip"
    )
    for folder, url in urls.items():
        dest = ROOT / folder
        if folder == "activity/tsAMP":
            restore_tsamp(url, dest)
            continue
        bundled = [ROOT / name for name in HASHES if name.startswith(folder + "/")
                   and name not in DRIVE and "/torch-cache/" not in name
                   and "/peptide_tuned_ESM-2/" not in name and not name.endswith(".pkl")]
        if folder == "toxicity/ToxinPred3":
            bundled.append(dest / "model/toxinpred3.0_model.pkl.zip")
        if dest.is_dir() and any(dest.iterdir()) and all(p.is_file() for p in bundled):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / (dest.name + ".zip")
            fetch(url, archive)
            unpack(archive, dest, strip=True)

    hemo = ROOT / "hemolysis/HemoPI2"
    wheel = hemo / "hemopi2-1.3-py3-none-any.whl"
    if not wheel.exists():
        with tempfile.TemporaryDirectory() as tmp:
            meta = Path(tmp) / "hemopi2.json"
            fetch("https://pypi.org/pypi/hemopi2/1.3/json", meta)
            url = next(f["url"] for f in json.loads(meta.read_text())["urls"] if f["filename"] == wheel.name)
            fetch(url, wheel, wheel.relative_to(ROOT).as_posix())
    verify(wheel, wheel.relative_to(ROOT).as_posix())
    unpack(wheel, hemo / "package")
    toxin = ROOT / "toxicity/ToxinPred3/model"
    unpack(toxin / "toxinpred3.0_model.pkl.zip", toxin, only="toxinpred3.0_model.pkl")

    for name in HASHES:
        path = ROOT / name
        if path.exists():
            verify(path, name)
        elif name in DRIVE:
            fetch(f"https://drive.usercontent.google.com/download?id={DRIVE[name]}&export=download&confirm=t", path, name)
        elif "/peptide_tuned_ESM-2/" in name:
            fetch(f"https://huggingface.co/Daehun/peptide_tuned_ESM-2/resolve/{ENCODER}/{path.name}", path, name)
        elif "/torch-cache/" in name:
            kind = "regression" if "contact-regression" in name else "models"
            fetch(f"https://dl.fbaipublicfiles.com/fair-esm/{kind}/{path.name}", path, name)
        else:
            raise SystemExit(f"Missing snapshot file: {name}")
    link = ROOT / "activity/LLAMP/Daehun/peptide_tuned_ESM-2"
    if not link.exists():
        link.parent.mkdir(exist_ok=True)
        link.symlink_to("../model_weight/peptide_tuned_ESM-2", target_is_directory=True)
    print(f"Verified {len(HASHES)} predictor files.")


if __name__ == "__main__":
    main()
