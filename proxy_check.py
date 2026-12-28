#!/usr/bin/env python3
# Instabox (ya kisi bhi VPS) par chalane ke liye diagnostic.
# Isko bot ke folder me rakho aur:  python3 proxy_check.py
# Ye original files ko kuch nahi karta - sirf report print karta hai.

import os
import sys
import socket
import time

print("=" * 60)
print("INSTABOX DIAGNOSTIC")
print("=" * 60)
print("python :", sys.version.split()[0])
print("cwd    :", os.getcwd())
print("file   :", os.path.abspath(__file__))

# 1) kahin Instabox ne proxy env set to nahi kiya
print("\n[1] proxy environment variables")
found_env = False
for k in ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY",
          "HTTPS_PROXY", "ALL_PROXY", "no_proxy", "NO_PROXY"):
    v = os.environ.get(k)
    if v:
        found_env = True
        print(f"    {k} = {v}")
if not found_env:
    print("    (koi proxy env nahi - theek hai)")

# 2) dependencies
print("\n[2] modules")
for m in ("requests", "urllib3", "Crypto", "socks"):
    try:
        __import__(m)
        print(f"    OK   {m}")
    except Exception as e:
        print(f"    FAIL {m}: {e}")

# 3) proxies.txt mila ya nahi
print("\n[3] proxies.txt")
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proxies.txt")
if os.path.exists(p):
    with open(p, encoding="utf-8", errors="ignore") as f:
        items = [ln.strip() for ln in f
                 if ln.strip() and not ln.strip().startswith("#")]
    print(f"    mila: {p}")
    print(f"    count: {len(items)}")
    print(f"    first: {items[0] if items else '-'}")
else:
    items = []
    print(f"    MISSING: {p}")

# 4) seedha internet (bina proxy)
print("\n[4] direct internet (no proxy)")


def probe(url, proxies=None, timeout=12):
    t0 = time.time()
    try:
        import requests
        r = requests.get(url, proxies=proxies, timeout=timeout,
                         verify=False)
        return f"HTTP {r.status_code}  ({time.time() - t0:.1f}s)"
    except Exception as e:
        return f"{type(e).__name__}: {str(e)[:160]}  ({time.time() - t0:.1f}s)"


for u in ("http://www.gstatic.com/generate_204",
          "https://www.google.com/generate_204"):
    print(f"    {u}\n      -> {probe(u, proxies={})}")

# 5) proxy pool test (pehle 8 proxies)
print("\n[5] proxies.txt test (first 8)")
if items:
    for px in items[:8]:
        print(f"    {px.split('@')[-1]:24s} -> "
              f"{probe('http://www.gstatic.com/generate_204', proxies={'http': px, 'https': px})}")
else:
    print("    (koi proxy nahi)")

# 6) game host seedha
print("\n[6] game host (no proxy)")
print(f"    https://100067.connect.garena.com/oauth/guest/token/grant\n"
      f"      -> {probe('https://100067.connect.garena.com/oauth/guest/token/grant', proxies={})}")

# 7) DNS + port
print("\n[7] dns/port")
try:
    print("    resolve 100067.connect.garena.com ->",
          socket.gethostbyname("100067.connect.garena.com"))
except Exception as e:
    print("    dns FAIL:", e)
try:
    s = socket.create_connection(("65.111.26.27", 3129), timeout=6)
    s.close()
    print("    proxy ip:3129 reachable (TCP ok)")
except Exception as e:
    print("    proxy ip:3129 FAIL:", e)

print("\n" + "=" * 60)
print("Output ko copy karke bhej do.")
print("=" * 60)
