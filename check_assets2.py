import urllib.request
import urllib.error
import paramiko
import os

HOST = "iad1-shared-d12-03.dreamhost.com"
USER = "dh_rhw3jt"
PASSWORD = "PVu7LM8SLT"
REMOTE_ROOT = "/home/dh_rhw3jt/premiermedia.co"
SITE = "https://premiermedia.co"

# ── 1. Check all font URLs ──────────────────────────────────────────────────
FONTS = [
    "/fonts/ionicons.woff2",
    "/fonts/ionicons.woff",
    "/fonts/ionicons.ttf",
    "/fonts/ionicons.eot",
    "/fonts/ionicons.svg",
    "/css/fonts/raleway.woff2",
    "/css/fonts/oswald.woff2",
]

print("=== FONT HTTP STATUS ===")
print(f"{'Status':<8} {'Content-Type':<35} URL")
print("-" * 80)
for path in FONTS:
    url = SITE + path
    try:
        req = urllib.request.Request(url, method='HEAD')
        req.add_header('User-Agent', 'Mozilla/5.0')
        with urllib.request.urlopen(req, timeout=10) as resp:
            ct = resp.headers.get('Content-Type', 'unknown')
            flag = " *** HTML ***" if 'html' in ct else ""
            print(f"{resp.status:<8} {ct[:35]:<35} {path}{flag}")
    except urllib.error.HTTPError as e:
        print(f"{e.code:<8} {'ERROR':<35} {path}")
    except Exception as ex:
        print(f"{'ERR':<8} {str(ex)[:35]:<35} {path}")

# ── 2. Check remaining images ───────────────────────────────────────────────
MORE_IMAGES = [
    "/img/background/hero-bg-1-2.jpg",
    "/img/background/home-page-img-item-1.jpg",
    "/img/background/home-page-img-item-2.jpg",
    "/img/background/home-page-img-item-3.jpg",
    "/img/background/home-page-img-item-4.jpg",
    "/img/background/home-page-img-item-5.jpg",
    "/img/background/home-page-img-item-6.jpg",
    "/img/background/thumbnail-slider-bg-1.jpg",
    "/img/background/thumbnail-slider-bg-2.jpg",
    "/img/services/services-bg-5.jpg",
    "/img/services/services-bg-6.jpg",
    "/img/works/works-page-img-carousel-item-3.jpg",
    "/img/works/works-page-img-carousel-item-4.jpg",
    "/img/works/works-page-img-carousel-item-5.jpg",
    "/img/works/works-page-img-carousel-item-6.jpg",
    "/img/works/works-page-img-carousel-item-7.jpg",
    "/img/works/works-page-img-carousel-item-8.jpg",
    "/img/works/works-page-img-carousel-item-9.jpg",
    "/img/works/works-page-img-carousel-item-10.jpg",
    "/img/works/works-page-img-carousel-item-11.jpg",
    "/img/works/works-page-img-carousel-item-12.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-2.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-3.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-4.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-5.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-6.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-7.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-8.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-9.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-10.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-11.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-12.jpg",
    "/img/news/news-page-img-carousel-item-2.jpg",
    "/img/news/news-page-img-carousel-item-3.jpg",
    "/img/news/news-page-img-carousel-item-4.jpg",
    "/img/menu/menu-img-1.jpg",
    "/img/menu/menu-img-2.jpg",
    "/img/menu/menu-img-3.jpg",
    "/img/menu/menu-img-4.jpg",
    "/img/menu/menu-img-5.jpg",
    "/img/menu/menu-img-6.jpg",
    "/img/menu/menu-img-7.jpg",
]

print("\n=== REMAINING IMAGES ===")
failed = []
for path in MORE_IMAGES:
    url = SITE + path
    try:
        req = urllib.request.Request(url, method='HEAD')
        req.add_header('User-Agent', 'Mozilla/5.0')
        with urllib.request.urlopen(req, timeout=10) as resp:
            ct = resp.headers.get('Content-Type', '')
            if resp.status != 200 or 'html' in ct:
                print(f"FAIL {resp.status} {ct[:30]} {path}")
                failed.append(path)
    except urllib.error.HTTPError as e:
        print(f"FAIL {e.code} {path}")
        failed.append(path)
    except Exception as ex:
        print(f"ERR  {str(ex)[:40]} {path}")
        failed.append(path)
if not failed:
    print("All images OK (200 with correct MIME)")

# ── 3. SFTP: list fonts/ dir on server ─────────────────────────────────────
print("\n=== SERVER fonts/ DIRECTORY ===")
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=22, username=USER, password=PASSWORD, timeout=30)
sftp = client.open_sftp()
try:
    entries = sftp.listdir_attr(REMOTE_ROOT + "/fonts")
    for e in sorted(entries, key=lambda x: x.filename):
        print(f"  {e.filename:<40} {e.st_size:>10} bytes")
except Exception as ex:
    print(f"Error listing fonts/: {ex}")

# ── 4. SFTP: list css/fonts/ dir on server ─────────────────────────────────
print("\n=== SERVER css/fonts/ DIRECTORY ===")
try:
    entries = sftp.listdir_attr(REMOTE_ROOT + "/css/fonts")
    for e in sorted(entries, key=lambda x: x.filename):
        print(f"  {e.filename:<40} {e.st_size:>10} bytes")
except Exception as ex:
    print(f"Error listing css/fonts/: {ex}")

# ── 5. SFTP: check contact.php content start ───────────────────────────────
print("\n=== contact.php first 300 bytes ===")
with sftp.open(REMOTE_ROOT + "/contact.php") as f:
    print(repr(f.read(300)))

# ── 6. SFTP: local vs server file count comparison ─────────────────────────
print("\n=== SERVER img/ subdirectory counts ===")
for subdir in ["background", "about", "services", "works", "works/works-large", "news", "contact", "menu"]:
    try:
        entries = sftp.listdir(REMOTE_ROOT + f"/img/{subdir}")
        print(f"  img/{subdir}: {len(entries)} files")
    except Exception as ex:
        print(f"  img/{subdir}: ERROR - {ex}")

sftp.close()
client.close()
