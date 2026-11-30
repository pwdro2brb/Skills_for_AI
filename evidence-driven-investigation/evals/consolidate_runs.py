#!/usr/bin/env python3
"""Merge exported conversations (one text file per run) into one file for review.

Typical use: the same prompt was sent to an assistant without the skill and
with it in each mode; each conversation was exported to its own .txt file.

  python evals/consolidate_runs.py --out runs/consolidated.txt \\
      runs/01_sem_skill.txt runs/02_light.txt runs/03_investigative.txt runs/04_rigorous.txt
  python evals/consolidate_runs.py --out runs/consolidated.txt runs/     # every .txt in the folder

Runs are ordered by file name (number them 01_, 02_ ...). Each block keeps the
run name, the date, the source file and its SHA-256, then the full text
unchanged except for line endings:

  ============================================================
  EXECUÇÃO: 01_sem_skill
  ============================================================
  Arquivo: 01_sem_skill.txt
  Data: 2026-11-27
  SHA-256: 3f1c...

  [conteúdo]

The date is --date when given, otherwise the file's modification date. UTF-8
(with or without BOM), UTF-16 with BOM and Windows-1252 files are read. Refuses
to overwrite --out without --force. Standard library only.
"""

import argparse
import datetime as dt
import hashlib
import sys
from pathlib import Path

RULE = "=" * 60


def read_text(path: Path) -> str:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = data.decode("utf-16")
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1252", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def collect(inputs, out: Path):
    files = []
    for item in inputs:
        p = Path(item)
        if p.is_dir():
            files += sorted(f for f in p.glob("*.txt") if f.is_file())
        elif p.is_file():
            files.append(p)
        else:
            raise SystemExit(f"not found: {p}")
    seen, unique = set(), []
    for f in files:
        key = f.resolve()
        if key != out.resolve() and key not in seen:
            seen.add(key)
            unique.append(f)
    return sorted(unique, key=lambda f: f.name)


def block(path: Path, heading: str, date: str) -> str:
    text = read_text(path).strip("\n")
    when = date or dt.date.fromtimestamp(path.stat().st_mtime).isoformat()
    return (f"{RULE}\n{heading}: {path.stem}\n{RULE}\n"
            f"Arquivo: {path.name}\nData: {when}\nSHA-256: {hashlib.sha256(path.read_bytes()).hexdigest()}\n\n"
            f"{text}\n")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("inputs", nargs="+", help="Exported conversation files, or folders of .txt files")
    p.add_argument("--out", required=True, type=Path, help="Consolidated file to write")
    p.add_argument("--date", default="", help="Date to record for every run (default: each file's modification date)")
    p.add_argument("--heading", default="EXECUÇÃO", help="Label before each run name (default: EXECUÇÃO)")
    p.add_argument("--force", action="store_true", help="Overwrite --out")
    args = p.parse_args(argv)
    if args.out.exists() and not args.force:
        raise SystemExit(f"{args.out} exists; use --force to overwrite it")
    files = collect(args.inputs, args.out)
    if not files:
        raise SystemExit("no input files")
    text = "\n".join(block(f, args.heading, args.date) for f in files)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"wrote {args.out}: {len(files)} run(s): {', '.join(f.stem for f in files)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
