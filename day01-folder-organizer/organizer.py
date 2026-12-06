"""Folder Organizer CLI: sort files into category folders, with dry-run and undo."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

LOG_NAME = ".organizer_log.json"

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".heic"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm", ".flv"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".ppt", ".pptx", ".xls", ".xlsx", ".csv"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".json", ".ipynb"},
    "Installers": {".exe", ".msi", ".dmg", ".apk", ".deb"},
}
OTHER = "Other"


def category_for(path: Path, categories: dict[str, set[str]] = CATEGORIES) -> str:
    ext = path.suffix.lower()
    for name, exts in categories.items():
        if ext in exts:
            return name
    return OTHER


def unique_destination(dest: Path) -> Path:
    """Return a path that doesn't exist yet: file.txt -> file (1).txt -> file (2).txt"""
    if not dest.exists():
        return dest
    i = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({i}){dest.suffix}")
        if not candidate.exists():
            return candidate
        i += 1


def plan_moves(folder: Path) -> list[tuple[Path, Path]]:
    """Plan (source, destination) moves for files directly inside `folder`."""
    moves = []
    reserved = set()
    for item in sorted(folder.iterdir()):
        if not item.is_file() or item.name.startswith(".") or item.name == LOG_NAME:
            continue
        dest = unique_destination(folder / category_for(item) / item.name)
        # avoid two planned moves picking the same new name
        while dest in reserved:
            dest = unique_destination(dest.with_name(f"{dest.stem}_{len(reserved)}{dest.suffix}"))
        reserved.add(dest)
        moves.append((item, dest))
    return moves


def organize(folder: Path, dry_run: bool = False) -> list[tuple[Path, Path]]:
    moves = plan_moves(folder)
    if dry_run:
        return moves
    done = []
    for src, dest in moves:
        dest.parent.mkdir(exist_ok=True)
        shutil.move(str(src), str(dest))
        done.append((src, dest))
    if done:
        log = [{"from": str(s), "to": str(d)} for s, d in done]
        (folder / LOG_NAME).write_text(json.dumps(log, indent=2))
    return done


def undo(folder: Path) -> int:
    log_file = folder / LOG_NAME
    if not log_file.exists():
        return 0
    entries = json.loads(log_file.read_text())
    restored = 0
    for e in reversed(entries):
        src, dest = Path(e["from"]), Path(e["to"])
        if dest.exists():
            shutil.move(str(dest), str(unique_destination(src)))
            restored += 1
    for d in {Path(e["to"]).parent for e in entries}:
        if d.exists() and not any(d.iterdir()):
            d.rmdir()
    log_file.unlink()
    return restored


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Organize a folder's files by type.")
    p.add_argument("folder", type=Path, help="folder to organize")
    p.add_argument("--dry-run", action="store_true", help="show what would happen, move nothing")
    p.add_argument("--undo", action="store_true", help="revert the last organize run")
    args = p.parse_args(argv)

    if not args.folder.is_dir():
        print(f"Error: {args.folder} is not a folder", file=sys.stderr)
        return 1

    if args.undo:
        n = undo(args.folder)
        print(f"Restored {n} file(s)." if n else "Nothing to undo.")
        return 0

    moves = organize(args.folder, dry_run=args.dry_run)
    if not moves:
        print("Nothing to organize.")
        return 0
    verb = "Would move" if args.dry_run else "Moved"
    for src, dest in moves:
        print(f"{verb}: {src.name} -> {dest.parent.name}/{dest.name}")
    print(f"\n{verb} {len(moves)} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
