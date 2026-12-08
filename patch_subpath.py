#!/usr/bin/env python3
"""Patch a RisuAI dist build so it can be hosted under the /bf-chat/ subpath
(GitHub Pages project site) instead of the domain root.

RisuAI hardcodes a number of root-absolute paths (service worker, tokenizer
files, placeholder images, logos). This script rewrites those literals in
text assets to include the /bf-chat prefix, fixes the PWA manifest, and
adjusts the service worker's internal path routing.

Best-effort: core chat works without the service worker; the SW patches keep
its image-cache/share features working under the subpath.
"""
import json
import re
import sys
from pathlib import Path

PREFIX = "/bf-chat"
DIST = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")

# Quoted root-absolute path prefixes used by RisuAI at runtime.
PATH_PREFIXES = ["sw/", "token/", "lua/", "icon/", "assets/", "functions/"]
# Quoted root-absolute single files used by RisuAI at runtime.
PATH_FILES = [
    "sw.js",
    "manifest.json",
    "none.webp",
    "bg.webp",
    "favicon.png",
    "logo2.png",
    "logo_16.png",
    "logo_32.png",
    "logo_192.png",
    "logo_256.png",
    "logo_512.png",
    "logo_typo_small.avif",
    "logo_typo_trans.png",
    "logo_typo_trans_bg.png",
    "birthday.png",
    "santa.png",
    "ss2.webp",
    "ss3.webp",
    "ss4.webp",
    "sun.webp",
]

TEXT_EXTS = {".js", ".mjs", ".html", ".css", ".txt"}


def patch_text(text: str) -> str:
    for p in PATH_PREFIXES:
        # quoted "/prefix..." not already preceded by the base prefix
        text = re.sub(r'(["\'`])/(?!bf-chat/)' + re.escape(p), r"\1" + PREFIX + "/" + p, text)
    for f in PATH_FILES:
        text = re.sub(r'(["\'`])/(?!bf-chat/)' + re.escape(f) + r'(?=["\'`])', r"\1" + PREFIX + "/" + f, text)
    # bootstrap.ts registers the SW as register("/sw.js", {scope: "/"});
    # the path literal is rewritten above but the scope is not a file path,
    # and scope "/" is illegal under the /bf-chat/ subpath (registration
    # throws and the app hangs on "Checking Service Worker..."). Rewrite
    # the scope of that one registration call to the subpath.
    text = re.sub(
        r'(serviceWorker\.register\(\s*["\'`]' + re.escape(PREFIX) + r'/sw\.js["\'`]\s*,\s*\{\s*scope:\s*["\'`])/(["\'`])',
        r"\1" + PREFIX + r"/\2",
        text,
    )
    return text


def patch_index_html(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r'((?:href|src)=")/(?!bf-chat/)', r"\1" + PREFIX + "/", text)
    text = patch_text(text)
    path.write_text(text, encoding="utf-8")


def patch_sw(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    # Strip the /bf-chat segment before the fetch handler's segment-based
    # routing so path[1] === 'sw' checks keep working under the subpath.
    # (Only the handler uses `const path = ...`; registerCache uses `let`.)
    text = text.replace(
        "const path = url.pathname.split('/')",
        "const path = url.pathname.split('/').filter((seg, i) => !(i === 1 && seg === 'bf-chat'))",
    )
    # registerCache rewrites the 'register' path segment to 'img' by fixed
    # index (path[2]); under the subpath that index shifts by one, so locate
    # the segment by name instead. The rebuilt pathname keeps the prefix,
    # which keeps cache keys consistent with checkCache/img lookups.
    text = text.replace("path[2] = 'img'", "path[path.indexOf('register')] = 'img'")
    # checkCache: make the /sw/check detection and rewrite prefix-aware.
    text = text.replace('url.pathname.startsWith("/sw/check")', 'url.pathname.includes("/sw/check")')
    text = text.replace(
        'url.pathname = "/sw/img" + url.pathname.slice(9);',
        'url.pathname = url.pathname.replace("/sw/check", "/sw/img");',
    )
    # Cache keys / redirects that must stay inside the subpath.
    for name in ("character", "preset", "module"):
        text = text.replace(f"`/sw/share/{name}`", f"`{PREFIX}/sw/share/{name}`")
        text = text.replace(f'"/#share_{name}"', f'"{PREFIX}/#share_{name}"')
    text = text.replace('Response.redirect("/", 303)', f'Response.redirect("{PREFIX}/", 303)')
    path.write_text(text, encoding="utf-8")


def patch_manifest(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    data["start_url"] = PREFIX + "/"
    data["scope"] = PREFIX + "/"
    if "share_target" in data:
        data["share_target"]["action"] = PREFIX + "/receive-files/"
    for handler in data.get("file_handlers", []):
        handler["action"] = PREFIX + "/"
    path.write_text(json.dumps(data, indent=4), encoding="utf-8")


def main() -> None:
    count = 0
    for file in DIST.rglob("*"):
        if not file.is_file():
            continue
        if file.name == "sw.js":
            patch_sw(file)
            count += 1
        elif file.name == "manifest.json":
            patch_manifest(file)
            count += 1
        elif file.name == "index.html":
            patch_index_html(file)
            count += 1
        elif file.suffix in TEXT_EXTS:
            raw = file.read_bytes()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
            new = patch_text(text)
            if new != text:
                file.write_text(new, encoding="utf-8")
                count += 1
    print(f"patched {count} files under {DIST}")


if __name__ == "__main__":
    main()
