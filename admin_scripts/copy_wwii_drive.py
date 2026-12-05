"""Copy the 'WWII Unit Locations' Google Drive folder from scott@starsman.com
to scottstarsman@gmail.com, then check every file by MD5.

Run on Windows:  python copy_wwii_drive.py
Safe to re-run: files already copied are skipped, nothing is duplicated.
Needs Python 3.8+ and an internet connection. Keeps the PC awake while running.
"""
import ctypes, os, platform, subprocess, sys, urllib.request, zipfile
from pathlib import Path

FOLDER = "WWII Unit Locations"
SRC, DST = "work", "gmail"              # rclone remote names
HERE = Path(__file__).resolve().parent
CONF = HERE / "rclone.conf"             # holds the two Google sign-ins; keep it private
LOG = HERE / "copy_log.txt"
CHECK = HERE / "check_log.txt"
WIN = platform.system() == "Windows"


def rclone_path():
    exe = HERE / ("rclone.exe" if WIN else "rclone")
    if exe.exists():
        return exe
    if not WIN:
        sys.exit("Install rclone (https://rclone.org/install/) and put it next to this script.")
    print("Downloading rclone ...")
    url = "https://downloads.rclone.org/rclone-current-windows-amd64.zip"
    zpath = HERE / "rclone.zip"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(zpath, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
    except Exception as e:
        sys.exit(f"Could not download rclone ({e}).\nDownload {url} in your browser, "
                 f"unzip it, and put rclone.exe in {HERE}, then run this again.")
    with zipfile.ZipFile(zpath) as z:
        name = next(n for n in z.namelist() if n.endswith("/rclone.exe"))
        exe.write_bytes(z.read(name))
    zpath.unlink()
    return exe


def run(rc, *args, check=True):
    cmd = [str(rc), "--config", str(CONF), *args]
    print(">", " ".join(cmd))
    r = subprocess.run(cmd)
    if check and r.returncode != 0:
        sys.exit(f"rclone exited with code {r.returncode}")
    return r.returncode


def has_token(rc, name):
    out = subprocess.run([str(rc), "--config", str(CONF), "config", "show", name],
                         capture_output=True, text=True).stdout
    return any(l.strip().startswith("token") and "access_token" in l for l in out.splitlines())


def ensure_remote(rc, name, account):
    have = subprocess.run([str(rc), "--config", str(CONF), "listremotes"],
                          capture_output=True, text=True).stdout.split()
    if f"{name}:" in have:
        if has_token(rc, name):
            return
        # left over from a sign-in that failed; remove it and sign in again
        subprocess.run([str(rc), "--config", str(CONF), "config", "delete", name])
    input(f"\nA browser window will open. Sign in as {account} and click Allow.\n"
          "Press Enter to continue...")
    if run(rc, "config", "create", name, "drive", "scope=drive", check=False) != 0 \
            or not has_token(rc, name):
        subprocess.run([str(rc), "--config", str(CONF), "config", "delete", name])
        sys.exit(f"Sign-in for {account} did not finish. If the error mentions port 53682, run "
                 "'net stop winnat' in an Administrator PowerShell, run this script again, "
                 "then 'net start winnat' once the copy starts.")


def keep_awake(on):
    if WIN:  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if on else 0))


def main():
    rc = rclone_path()
    ensure_remote(rc, SRC, "scott@starsman.com")
    ensure_remote(rc, DST, "scottstarsman@gmail.com")
    src, dst = f"{SRC}:{FOLDER}", f"{DST}:{FOLDER}"
    keep_awake(True)
    try:
        run(rc, "copy", src, dst, "--transfers", "8", "--checkers", "16",
            "--timeout", "2m", "--contimeout", "30s", "--retries", "5",
            "--low-level-retries", "20", "--progress",
            "--log-file", str(LOG), "--log-level", "INFO")
        print("\nCopy finished. Checking every file by MD5 ...")
        code = run(rc, "check", src, dst, "--one-way", "--log-file", str(CHECK), check=False)
        print("\nLooking for duplicate names on the gmail side ...")
        run(rc, "dedupe", "--dedupe-mode", "list", dst, check=False)
    finally:
        keep_awake(False)
    print("\nAll files match." if code == 0 else
          f"\nSome files differ or are missing; see {CHECK.name}. Re-run the script to fill gaps.")


if __name__ == "__main__":
    main()
