import paramiko
import os

HOST = "iad1-shared-d12-03.dreamhost.com"
USER = "dh_rhw3jt"
PASSWORD = "PVu7LM8SLT"
REMOTE_ROOT = "/home/dh_rhw3jt/premiermedia.co"
LOCAL_ROOT = r"C:\Users\Samue\Downloads\WebDevelopment\Premieremediagroup\Wox-Template"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=22, username=USER, password=PASSWORD, timeout=30)
sftp = client.open_sftp()

print("=== SERVER img/menu/ ACTUAL FILES ===")
for e in sorted(sftp.listdir_attr(REMOTE_ROOT + "/img/menu"), key=lambda x: x.filename):
    print(f"  {e.filename:<50} {e.st_size:>10} bytes")

print("\n=== SERVER img/background/ ACTUAL FILES ===")
for e in sorted(sftp.listdir_attr(REMOTE_ROOT + "/img/background"), key=lambda x: x.filename):
    print(f"  {e.filename:<50} {e.st_size:>10} bytes")

print("\n=== SERVER fonts/ ACTUAL FILES ===")
for e in sorted(sftp.listdir_attr(REMOTE_ROOT + "/fonts"), key=lambda x: x.filename):
    print(f"  {e.filename:<50} {e.st_size:>10} bytes")

print("\n=== SERVER css/fonts/ ACTUAL FILES ===")
for e in sorted(sftp.listdir_attr(REMOTE_ROOT + "/css/fonts"), key=lambda x: x.filename):
    print(f"  {e.filename:<50} {e.st_size:>10} bytes")

sftp.close()
client.close()

print("\n=== LOCAL fonts/ FILES ===")
local_fonts = os.path.join(LOCAL_ROOT, "fonts")
if os.path.exists(local_fonts):
    for f in sorted(os.listdir(local_fonts)):
        size = os.path.getsize(os.path.join(local_fonts, f))
        print(f"  {f:<50} {size:>10} bytes")
else:
    print("  (no local fonts/ dir)")

print("\n=== LOCAL css/fonts/ FILES ===")
local_css_fonts = os.path.join(LOCAL_ROOT, "css", "fonts")
if os.path.exists(local_css_fonts):
    for f in sorted(os.listdir(local_css_fonts)):
        size = os.path.getsize(os.path.join(local_css_fonts, f))
        print(f"  {f:<50} {size:>10} bytes")
else:
    print("  (no local css/fonts/ dir)")

print("\n=== LOCAL img/menu/ FILES ===")
local_menu = os.path.join(LOCAL_ROOT, "img", "menu")
if os.path.exists(local_menu):
    for f in sorted(os.listdir(local_menu)):
        size = os.path.getsize(os.path.join(local_menu, f))
        print(f"  {f:<50} {size:>10} bytes")
else:
    print("  (no local img/menu/ dir)")

print("\n=== LOCAL img/background/ FILES ===")
local_bg = os.path.join(LOCAL_ROOT, "img", "background")
if os.path.exists(local_bg):
    for f in sorted(os.listdir(local_bg)):
        print(f"  {f}")
else:
    print("  (no local img/background/ dir)")
