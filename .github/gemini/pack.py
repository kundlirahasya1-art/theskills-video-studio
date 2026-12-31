#!/usr/bin/env python3
"""Pack a repo's code into one text file that Gemini can read (Mohit, 31 Dec 2026).

Why: Gemini's "Import code" from GitHub often sees only the file list, not the file contents.
A single text file (pasted or attached in Gemini) always works.

Usage:
  python3 gemini_pack.py <repo folder> [paths inside repo ...] [--max-kb 900] [--out FILE]
Examples:
  python3 gemini_pack.py ~/Desktop/theskills-video-studio
  python3 gemini_pack.py ~/code/easymeds-website backend/server.js frontend/login.html
Default output: ~/Desktop/gemini-work/packs/<repo>_<date>.txt
Skips: .git, node_modules, input/output, binaries, files over 200 KB, secrets (.env*, keys).
"""
import argparse, datetime, os, subprocess, sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "input", "output", "dist", "build", ".next", "__pycache__", ".venv", "venv"}
SKIP_NAMES = {".env", ".env.local", ".env.production", "package-lock.json", "pnpm-lock.yaml", "yarn.lock"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".mp4", ".mp3", ".wav", ".pdf", ".zip", ".woff",
            ".woff2", ".ttf", ".otf", ".pem", ".key", ".p12", ".jks", ".keystore", ".apk", ".aab", ".bin"}


def files_of(repo, picks):
    try:
        out = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True, check=True).stdout
        all_files = [repo / p for p in out.splitlines()]
    except Exception:
        all_files = [p for p in repo.rglob("*") if p.is_file()]
    for p in sorted(all_files):
        rel = p.relative_to(repo)
        if picks and not any(str(rel) == x or str(rel).startswith(x.rstrip("/") + "/") for x in picks):
            continue
        if set(rel.parts[:-1]) & SKIP_DIRS or rel.name in SKIP_NAMES or rel.name.startswith(".env"):
            continue
        if p.suffix.lower() in SKIP_EXT or not p.is_file() or p.stat().st_size > 200_000:
            continue
        yield p, rel


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo"); ap.add_argument("paths", nargs="*")
    ap.add_argument("--max-kb", type=int, default=900, help="stop when the pack reaches this size")
    ap.add_argument("--out")
    a = ap.parse_args()
    repo = Path(a.repo).expanduser().resolve()
    if not repo.is_dir():
        sys.exit(f"folder nahi mila: {repo}")
    out = Path(a.out).expanduser() if a.out else Path.home() / "Desktop" / "gemini-work" / "packs" / \
        f"{repo.name}_{datetime.date.today()}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    limit, size, n, skipped = a.max_kb * 1024, 0, 0, []
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Code pack: {repo.name} ({datetime.date.today()})\n# Har file '===== FILE: path =====' se shuru hoti hai.\n\n")
        for p, rel in files_of(repo, a.paths):
            try:
                text = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            block = f"===== FILE: {rel} =====\n{text}\n\n"
            if size + len(block.encode()) > limit:
                skipped.append(str(rel)); continue
            f.write(block); size += len(block.encode()); n += 1
        if skipped:
            f.write("# Size limit ki wajah se ye files nahi daali gayi (alag pack banao):\n# " + "\n# ".join(skipped) + "\n")
    print(f"Pack ban gaya: {out}  ({n} files, {size // 1024} KB, chhodi: {len(skipped)})")


if __name__ == "__main__":
    main()
