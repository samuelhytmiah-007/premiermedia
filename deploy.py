"""
DreamHost Auto-Deploy Script
Usage:
  python deploy.py                  — upload all site files
  python deploy.py path/to/file     — upload a single file
  python deploy.py --watch          — watch for changes and auto-upload
"""

import sys
import os
import time
import paramiko
from pathlib import Path

# ── DreamHost credentials ──────────────────────────────────────────────────────
HOST     = "iad1-shared-d12-03.dreamhost.com"
PORT     = 22
USERNAME = "dh_rhw3jt"
PASSWORD = "PVu7LM8SLT"
REMOTE_ROOT = "/home/dh_rhw3jt/premiermedia.co"

# ── Local project root (directory this script lives in) ───────────────────────
LOCAL_ROOT = Path(__file__).parent.resolve()

# Files/dirs to skip when doing a full upload
SKIP_PATTERNS = {
    "deploy.py", ".git", "__pycache__", ".DS_Store",
    "node_modules", "Thumbs.db", "autodeploy.log"
}


def should_skip(path: Path) -> bool:
    for part in path.parts:
        if part in SKIP_PATTERNS or part.startswith("."):
            return True
    return False


def get_sftp():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USERNAME, password=PASSWORD,
                   timeout=30, banner_timeout=30)
    sftp = client.open_sftp()
    return client, sftp


def ensure_remote_dirs(sftp, remote_path: str):
    """Create remote directories recursively if they don't exist."""
    dirs = []
    path = remote_path
    while path and path != "/":
        dirs.insert(0, path)
        path = os.path.dirname(path)
    for d in dirs:
        try:
            sftp.stat(d)
        except FileNotFoundError:
            try:
                sftp.mkdir(d)
            except Exception:
                pass


def upload_file(sftp, local_path: Path, label: str = None):
    rel = local_path.relative_to(LOCAL_ROOT)
    remote_path = REMOTE_ROOT + "/" + str(rel).replace("\\", "/")
    if str(rel) == "index-PARALLAX-SLIDER-IMG.html":
        remote_path = REMOTE_ROOT + "/public/index.html"
    ensure_remote_dirs(sftp, os.path.dirname(remote_path))
    sftp.put(str(local_path), remote_path)
    display = label or str(rel)
    print(f"  ✓ {display}")


def upload_all():
    print(f"Connecting to {HOST}…")
    client, sftp = get_sftp()
    print("Connected. Uploading all files…\n")
    files = [p for p in LOCAL_ROOT.rglob("*")
             if p.is_file() and not should_skip(p.relative_to(LOCAL_ROOT))]
    print(f"Found {len(files)} files to upload.\n")
    for f in files:
        try:
            upload_file(sftp, f)
        except Exception as e:
            print(f"  ✗ {f.relative_to(LOCAL_ROOT)} — {e}")
    sftp.close()
    client.close()
    print("\nDone — all files uploaded.")


def upload_single(path_arg: str):
    local = Path(path_arg)
    if not local.is_absolute():
        local = LOCAL_ROOT / local
    if not local.exists():
        print(f"File not found: {local}")
        sys.exit(1)
    print(f"Uploading {local.relative_to(LOCAL_ROOT)}…")
    client, sftp = get_sftp()
    try:
        upload_file(sftp, local)
    finally:
        sftp.close()
        client.close()


def watch_and_deploy():
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler

    print(f"👁  Watching {LOCAL_ROOT}")
    print(f"   Every save will be uploaded to {HOST}\n")

    class Handler(FileSystemEventHandler):
        def on_modified(self, event):
            if event.is_directory:
                return
            path = Path(event.src_path)
            try:
                rel = path.relative_to(LOCAL_ROOT)
            except ValueError:
                return
            if should_skip(rel):
                return
            timestamp = time.strftime("%H:%M:%S")
            print(f"[{timestamp}] Changed: {rel}")
            try:
                client, sftp = get_sftp()
                upload_file(sftp, path, str(rel))
                sftp.close()
                client.close()
            except Exception as e:
                print(f"  ✗ Upload failed: {e}")

        on_created = on_modified

    observer = Observer()
    observer.schedule(Handler(), str(LOCAL_ROOT), recursive=True)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        upload_all()
    elif args[0] == "--watch":
        watch_and_deploy()
    else:
        upload_single(args[0])
