"""Create AIM_AI_V3_Standalone.zip (source distribution) next to the project folder,
or at the path given as the first argument."""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".venv", "dist", "build_tmp"}
SKIP_SUFFIX = {".pyc", ".sqlite3", ".log"}


def main(dest: Path) -> Path:
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ROOT.rglob("*")):
            rel = p.relative_to(ROOT)
            if p.is_dir() or SKIP_DIRS & set(rel.parts) or p.suffix in SKIP_SUFFIX:
                continue
            zf.write(p, Path("AIM_AI_V3") / rel)
    return dest


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "AIM_AI_V3_Standalone.zip"
    print(main(out))
