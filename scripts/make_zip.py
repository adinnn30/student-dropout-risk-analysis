"""Membuat submission.zip dengan path berformat '/', sehingga folder data/ dan model/
terbentuk benar di macOS/Linux/Windows (mengatasi masalah backslash).
Jalankan dari folder submission:  python scripts/make_zip.py
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "submission.zip"
SKIP_DIRS = {".venv", "venv", "__pycache__", ".ipynb_checkpoints", ".git", ".streamlit"}

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
    for path in sorted(ROOT.rglob("*")):
        if path.is_dir() or SKIP_DIRS & set(path.relative_to(ROOT).parts):
            continue
        arcname = f"{ROOT.name}/{path.relative_to(ROOT).as_posix()}"   # as_posix() -> selalu '/'
        zf.write(path, arcname)
        print("tambah:", arcname)
print("\nSelesai:", OUT)
