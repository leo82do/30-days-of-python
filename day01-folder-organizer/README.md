# Day 01: Folder Organizer CLI

Sorts the messy files in a folder (Downloads, Desktop...) into category folders like `Images/`, `Documents/`, `Code/`. Safe by design: preview with `--dry-run`, revert with `--undo`.

## Run

```bash
python organizer.py ~/Downloads --dry-run   # preview
python organizer.py ~/Downloads             # organize
python organizer.py ~/Downloads --undo      # revert last run
```

## Features
- Categorizes by file extension (Images, Videos, Audio, Documents, Archives, Code, Installers, Other)
- Never overwrites: name clashes become `file (1).ext`
- Skips hidden files and subfolders
- Undo via a JSON move log
- Pure standard library, no installs

## Test

```bash
pip install pytest
pytest
```

## What I learned
- `pathlib` for clean path handling, `shutil.move` for moving files
- Designing for safety: dry-run + undo + no overwrites
- Testing file-system code with pytest's `tmp_path`

## Ideas to extend
- Custom category rules from a YAML/JSON config
- Organize by date (`2026/12/`)
- Watch mode that organizes new files automatically
