from pathlib import Path

root = Path(SPECPATH)
a = Analysis(
    [str(root / "main.py")],
    datas=[(str(root / "ui"), "ui"), (str(root / "pics"), "pics")],
    hiddenimports=[],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ShoeStore",
    console=True,
    icon=str(root / "pics" / "Icon.ico"),
    upx=False,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    name="ShoeStore",
    upx=False,
)
