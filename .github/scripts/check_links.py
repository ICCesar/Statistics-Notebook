"""Fail if any page in the publish folder links to a local file that is not there.

usage: python3 check_links.py <publish_dir>
Checks href/src in every .html file (navbar included, scripts and styles skipped).
External links, in-page anchors and data: URIs are not checked."""
import os
import re
import sys
from urllib.parse import unquote, urldefrag

root = os.path.abspath(sys.argv[1])
attr = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
skip = ("#", "http:", "https:", "mailto:", "data:", "javascript:", "//", "tel:")
broken = []
pages = 0

for d, _, files in os.walk(root):
    for name in files:
        if not name.lower().endswith(".html"):
            continue
        pages += 1
        path = os.path.join(d, name)
        txt = open(path, encoding="utf-8", errors="replace").read()
        txt = re.sub(r"<script\b.*?</script>", "", txt, flags=re.S | re.I)
        txt = re.sub(r"<style\b.*?</style>", "", txt, flags=re.S | re.I)
        for m in attr.finditer(txt):
            u = m.group(1).strip()
            if not u or u.startswith(skip):
                continue
            t = unquote(urldefrag(u)[0])
            if not t:
                continue
            base = root if t.startswith("/") else os.path.dirname(path)
            target = os.path.normpath(os.path.join(base, t.lstrip("/")))
            if not (target.startswith(root) and os.path.isfile(target)):
                broken.append(f"{os.path.relpath(path, root)} -> {u}")

print(f"Checked {pages} pages.")
in_actions = os.environ.get("GITHUB_ACTIONS") == "true"
for b in sorted(set(broken)):
    print("BROKEN", b)
    if in_actions:
        # Shown as an annotation on the run, readable without the full log.
        print(f"::error title=Broken link::{b}")
sys.exit(1 if broken else 0)
