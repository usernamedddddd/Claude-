# PyInstaller spec for AIM.AI V3. Build from the project root:
#   pyinstaller build/aim_ai.spec --noconfirm
# Output: dist/AIM_AI_V3/AIM_AI_V3.exe (one-folder build; starts faster than one-file).
from pathlib import Path

ROOT = Path(SPECPATH).parent

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / "data"), "data"), (str(ROOT / "assets"), "assets")],
    hiddenimports=[],
    excludes=["tkinter", "torch", "matplotlib", "PyQt5", "PyQt6", "PySide2"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="AIM_AI_V3",
    console=False,
    icon=str(ROOT / "assets" / "aimai.ico") if (ROOT / "assets" / "aimai.ico").exists() else None,
)
coll = COLLECT(exe, a.binaries, a.datas, name="AIM_AI_V3")
