"""Copy job description files into data/raw without touching the originals."""
import csv
import re
import shutil
from pathlib import Path


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def collect(sources, raw_dir):
    raw_dir = Path(raw_dir).resolve()
    sources = [Path(s).resolve() for s in sources]
    for source in sources:
        if not source.is_dir():
            raise FileNotFoundError(f"Folder not found: {source}")
        if source == raw_dir or source in raw_dir.parents or raw_dir in source.parents:
            raise ValueError(f"Source folder overlaps the output folder: {source}")

    raw_dir.mkdir(parents=True, exist_ok=True)
    for old in raw_dir.glob("*.txt"):
        old.unlink()

    rows = []
    for source in sources:
        for path in sorted(source.rglob("job_description*.txt")):
            folders = path.relative_to(source).parts[:-1]
            # Company folders sitting outside a role folder have no group.
            in_group = len(folders) > 1 or (folders and not folders[0].endswith("_auto"))
            file_id = slug("-".join([source.name, *folders, path.stem]))
            shutil.copyfile(path, raw_dir / f"{file_id}.txt")
            rows.append({
                "file_id": file_id,
                "role_group": folders[0] if in_group else "Other",
                "company_folder": folders[1 if in_group else 0].removesuffix("_auto")
                if len(folders) > in_group else "",
            })

    with open(raw_dir / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["file_id", "role_group", "company_folder"])
        writer.writeheader()
        writer.writerows(rows)
    return rows
