#!/usr/bin/env python3
"""context-sorter engine. Standard library only. Never deletes a file.

  scan  <folder>                 inventory every file, write .context-sorter/inventory.json and listing.tsv
  plan  <folder>                 seed .context-sorter/plan.json with the obvious buckets (screenshots, installers, duplicates)
  apply <folder> [--confirm]     dry run by default; --confirm moves files and writes an undo log
  undo  <folder> [--confirm]     put every file from the last apply back where it was
"""
import argparse, datetime as dt, hashlib, json, os, re, shutil, sys
from pathlib import Path

STATE = ".context-sorter"
KINDS = {
    "doc": {".pdf", ".doc", ".docx", ".pages", ".rtf", ".odt", ".key", ".ppt", ".pptx"},
    "sheet": {".xls", ".xlsx", ".csv", ".numbers", ".tsv"},
    "text": {".txt", ".md", ".markdown", ".json", ".yaml", ".yml", ".html", ".htm", ".xml", ".log", ".srt", ".vtt"},
    "code": {".py", ".js", ".ts", ".tsx", ".jsx", ".sh", ".rb", ".go", ".java", ".c", ".cpp", ".swift", ".sql", ".css", ".ipynb"},
    "image": {".png", ".jpg", ".jpeg", ".gif", ".heic", ".webp", ".svg", ".tif", ".tiff", ".bmp", ".psd", ".ai", ".fig"},
    "video": {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm"},
    "audio": {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"},
    "archive": {".zip", ".rar", ".7z", ".tar", ".gz", ".tgz", ".bz2"},
    "installer": {".dmg", ".pkg", ".exe", ".msi", ".app", ".deb", ".rpm", ".apk"},
}
PREVIEW_EXT = KINDS["text"] | KINDS["code"] | {".csv", ".tsv"}
SENSITIVE = (".env", ".pem", ".key", ".p12", ".pfx", ".keychain", ".kdbx", ".ovpn")
SENSITIVE_NAMES = ("id_rsa", "id_ed25519", "credentials", "secret", "password", "passwd", "token")
PROJECT_MARKERS = (".git", "node_modules", ".venv", "venv", "package.json", "pyproject.toml", "CLAUDE.md")
SCREENSHOT_PREFIXES = ("screenshot", "screen shot", "cleanshot", "screen recording", "simulator screenshot")
REFUSE = {Path("/"), Path.home(), Path.home() / "Library", Path("/System"), Path("/Applications"), Path("/usr"), Path("/etc")}


def kind_of(p: Path) -> str:
    ext = p.suffix.lower()
    for k, exts in KINDS.items():
        if ext in exts:
            return k
    return "other"


def is_sensitive(p: Path) -> bool:
    n = p.name.lower()
    return n.endswith(SENSITIVE) or n.startswith(".env") or any(s in n for s in SENSITIVE_NAMES)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def preview(p: Path, n=160) -> str:
    if p.suffix.lower() not in PREVIEW_EXT or p.stat().st_size > 2_000_000:
        return ""
    try:
        with open(p, "r", errors="ignore") as f:
            return " ".join(f.read(1200).split())[:n]
    except OSError:
        return ""


def root_of(arg: str) -> Path:
    root = Path(arg).expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"Not a folder: {root}")
    if root in REFUSE:
        sys.exit(f"Refusing to sort {root}. Point me at a folder like ~/Downloads or ~/Desktop.")
    if (root / ".git").exists():
        sys.exit(f"{root} is a code repository. Sorting it would break it. Pick a different folder.")
    return root


def state(root: Path) -> Path:
    d = root / STATE
    d.mkdir(exist_ok=True)
    return d


def cmd_scan(a):
    root = root_of(a.folder)
    files, projects, sensitive = [], [], []
    for dirpath, dirnames, filenames in os.walk(root):
        here = Path(dirpath)
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d != STATE)
        # A folder that is a project (repo, app, already has CLAUDE.md) moves as one unit, never opened.
        for d in list(dirnames):
            sub = here / d
            if d.endswith(".app") or any((sub / m).exists() for m in PROJECT_MARKERS):
                projects.append(str(sub.relative_to(root)))
                dirnames.remove(d)
        if here != root and here.relative_to(root).parts and len(here.relative_to(root).parts) > a.depth:
            dirnames[:] = []
        for fn in sorted(filenames):
            p = here / fn
            if fn.startswith(".") or p.is_symlink() or not p.is_file():
                continue
            rel = str(p.relative_to(root))
            if is_sensitive(p):
                sensitive.append(rel)
                continue
            st = p.stat()
            files.append({
                "id": len(files) + 1, "path": rel, "kind": kind_of(p), "size": st.st_size,
                "mtime": st.st_mtime, "date": dt.date.fromtimestamp(st.st_mtime).isoformat(),
                "preview": preview(p),
            })
            if len(files) >= a.max_files:
                break
        if len(files) >= a.max_files:
            print(f"Stopped at {a.max_files} files. Run again with --max-files to go higher.")
            break
    # Duplicates: hash only files that share a size with another file.
    by_size = {}
    for f in files:
        by_size.setdefault(f["size"], []).append(f)
    for group in by_size.values():
        if len(group) > 1 and group[0]["size"] > 0:
            for f in group:
                f["sha"] = sha(root / f["path"])
    by_hash = {}
    for f in files:
        if f.get("sha"):
            by_hash.setdefault(f["sha"], []).append(f)
    dupes = 0
    for group in by_hash.values():
        if len(group) > 1:
            keep = min(group, key=lambda f: (len(f["path"]), f["mtime"]))
            for f in group:
                if f is not keep:
                    f["duplicate_of"] = keep["id"]
                    dupes += 1
    inv = {"root": str(root), "scanned": dt.datetime.now().isoformat(timespec="seconds"),
           "files": files, "projects": projects, "sensitive": sensitive}
    sd = state(root)
    (sd / "inventory.json").write_text(json.dumps(inv, indent=1))
    with open(sd / "listing.tsv", "w") as out:
        out.write("id\tkind\tsize_kb\tdate\tpath\tpreview\n")
        for f in files:
            tag = f" [dup of {f['duplicate_of']}]" if "duplicate_of" in f else ""
            out.write(f"{f['id']}\t{f['kind']}\t{f['size']//1024}\t{f['date']}\t{f['path']}{tag}\t{f['preview']}\n")
    counts = {}
    for f in files:
        counts[f["kind"]] = counts.get(f["kind"], 0) + 1
    total_mb = sum(f["size"] for f in files) / 1e6
    print(f"Scanned {root}: {len(files)} files, {total_mb:,.0f} MB")
    print("By kind: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])))
    print(f"Duplicates: {dupes}. Project folders left whole: {len(projects)}. Sensitive files skipped: {len(sensitive)}.")
    print(f"Listing: {sd / 'listing.tsv'}")


def cmd_plan(a):
    root = root_of(a.folder)
    inv = json.loads((state(root) / "inventory.json").read_text())
    assign = {}
    shots = sum(Path(f["path"]).name.lower().startswith(SCREENSHOT_PREFIXES) for f in inv["files"])
    for f in inv["files"]:
        name = Path(f["path"]).name.lower()
        if "duplicate_of" in f:
            assign[str(f["id"])] = "_Review/Duplicates"
        elif f["kind"] == "installer":
            assign[str(f["id"])] = "_Review/Installers"
        elif name.startswith(SCREENSHOT_PREFIXES):
            m = re.search(r"(20\d\d)[-_.](\d\d)", name)
            month = f"{m.group(1)}-{m.group(2)}" if m else f["date"][:7]
            # Month folders only pay off when there are a lot of them.
            assign[str(f["id"])] = f"Screenshots/{month}" if shots > 30 else "Screenshots"
    plan = {"root": inv["root"], "folders": {
        "_Review/Duplicates": "Exact copies of a file that still exists elsewhere in this folder. Safe to delete after a look.",
        "_Review/Installers": "App installers. Usually safe to delete once the app is installed.",
        "Screenshots": "Screenshots, in month folders once there are more than 30.",
    }, "assign": assign, "projects": {}}
    (state(root) / "plan.json").write_text(json.dumps(plan, indent=1))
    left = len(inv["files"]) - len(assign)
    print(f"Seeded {len(assign)} obvious moves. {left} files still need a folder. Plan: {state(root) / 'plan.json'}")


def targets(root: Path, inv: dict, plan: dict):
    byid = {str(f["id"]): f for f in inv["files"]}
    taken, moves = set(), []
    for fid, folder in plan["assign"].items():
        f = byid.get(fid)
        if not f or not folder:
            continue
        src = root / f["path"]
        dest_dir = root / folder.strip("/")
        if root not in dest_dir.resolve().parents and dest_dir.resolve() != root:
            sys.exit(f"Plan sends id {fid} outside the folder: {folder}")
        dest = dest_dir / src.name
        if dest == src:
            continue
        n = 2
        while dest.exists() or str(dest) in taken:
            dest = dest_dir / f"{src.stem} ({n}){src.suffix}"
            n += 1
        taken.add(str(dest))
        moves.append((f, src, dest))
    for proj, folder in plan.get("projects", {}).items():
        src = root / proj
        dest = root / folder.strip("/") / src.name
        if src.exists() and dest != src and not dest.exists():
            moves.append(({"path": proj}, src, dest))
    return moves


def prune_empty(root: Path, dirs):
    """Remove only folders left empty, walking up toward the root. Never a file."""
    for d in sorted(set(dirs), key=lambda x: -len(x.parts)):
        while d != root and root in d.parents:
            try:
                d.rmdir()
            except OSError:
                break
            d = d.parent


def cmd_apply(a):
    root = root_of(a.folder)
    sd = state(root)
    inv = json.loads((sd / "inventory.json").read_text())
    plan = json.loads((sd / "plan.json").read_text())
    moves = targets(root, inv, plan)
    per, size = {}, {}
    for f, _, dest in moves:
        k = str(dest.parent.relative_to(root))
        per[k] = per.get(k, 0) + 1
        size[k] = size.get(k, 0) + f.get("size", 0)
    unassigned = len(inv["files"]) - len(plan["assign"])
    print(f"{len(moves)} moves into {len(per)} folders. {unassigned} files stay where they are.")
    for k, v in sorted(per.items()):
        print(f"  {v:>5}  {size[k] / 1e6:>8.1f} MB  {k}/")
    if not a.confirm:
        print("Dry run. Nothing moved. Add --confirm to move.")
        return
    log, skipped = [], 0
    for f, src, dest in moves:
        if not src.exists():
            skipped += 1
            continue
        if "size" in f and (src.stat().st_size != f["size"] or abs(src.stat().st_mtime - f["mtime"]) > 2):
            skipped += 1  # changed since the scan, leave it alone
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
        log.append({"from": str(src), "to": str(dest)})
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    (sd / f"undo-{stamp}.json").write_text(json.dumps(log, indent=1))
    prune_empty(root, [Path(m["from"]).parent for m in log])
    print(f"Moved {len(log)}. Skipped {skipped} that changed or vanished since the scan. Undo log: {sd / f'undo-{stamp}.json'}")


def cmd_undo(a):
    root = root_of(a.folder)
    logs = sorted(state(root).glob("undo-*.json"))
    if not logs:
        sys.exit("Nothing to undo.")
    log = json.loads(logs[-1].read_text())
    print(f"Undo {logs[-1].name}: {len(log)} files go back.")
    if not a.confirm:
        print("Dry run. Add --confirm to put them back.")
        return
    back = 0
    for m in reversed(log):
        src, dest = Path(m["to"]), Path(m["from"])
        if src.exists() and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            back += 1
    prune_empty(root, [Path(m["to"]).parent for m in log])
    logs[-1].rename(logs[-1].with_suffix(".undone"))
    print(f"Put back {back} of {len(log)}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("folder"); s.add_argument("--max-files", type=int, default=5000); s.add_argument("--depth", type=int, default=3)
    s.set_defaults(fn=cmd_scan)
    for name, fn in (("plan", cmd_plan), ("apply", cmd_apply), ("undo", cmd_undo)):
        p = sub.add_parser(name); p.add_argument("folder"); p.add_argument("--confirm", action="store_true"); p.set_defaults(fn=fn)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
