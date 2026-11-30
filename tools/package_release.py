import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "ShoeStore-release"
DEPLOYMENT_FILES = (
    "compose.yaml",
    ".env.example",
    "database/shoe_store.sql",
    "database/catalog_seed.sql",
    "tables/Tovar.csv",
    "docker/db-check/.dockerignore",
    "docker/db-check/Dockerfile",
    "docker/db-check/check_db.py",
    "docker/db-check/requirements.txt",
)


def main():
    parser = argparse.ArgumentParser(description="Создать ZIP из Windows-сборки ShoeStore.")
    parser.add_argument("--build-dir", type=Path, default=ROOT / "dist" / "ShoeStore")
    parser.add_argument("--output", type=Path, default=ROOT / f"{PACKAGE}.zip")
    args = parser.parse_args()

    executable = args.build_dir / "ShoeStore.exe"
    if not executable.is_file() or not (args.build_dir / "_internal").is_dir():
        parser.error("Укажите полный каталог Windows-сборки с ShoeStore.exe и _internal.")
    with executable.open("rb") as binary:
        if binary.read(2) != b"MZ":
            parser.error("ShoeStore.exe должен быть Windows-исполняемым файлом.")

    bundled = sorted(path for path in (args.build_dir / "_internal").rglob("*") if path.is_file())
    excluded = {".git", ".env", "config.ini", "backups", ".venv"}
    if any(excluded.intersection(path.relative_to(args.build_dir).parts) for path in bundled):
        parser.error("В сборке обнаружены локальные или служебные файлы.")

    with ZipFile(args.output, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path in [executable, *bundled]:
            target = path.relative_to(args.build_dir).as_posix()
            archive.write(path, f"{PACKAGE}/application/ShoeStore/{target}")
        for name in DEPLOYMENT_FILES:
            archive.write(ROOT / name, f"{PACKAGE}/deployment/{name}")
        for name in ("README.md", "INSTALL.md"):
            archive.write(ROOT / name, f"{PACKAGE}/{name}")
        template = (ROOT / "config.ini.example").read_text(encoding="utf-8")
        template = template.replace("host = localhost", "host = 127.0.0.1")
        template = template.replace("port = 5432", "port = 5433")
        archive.writestr(f"{PACKAGE}/config.ini.example", template)

    print(args.output.resolve())


if __name__ == "__main__":
    main()
