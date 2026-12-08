#!/usr/bin/env python3
"""Source-level patches applied to the RisuAI checkout (./app) before the
Vite build, for hosting under the /bf-chat/ subpath:

1. The service worker registration in src/ts/bootstrap.ts uses
   scope: "/" — illegal under a subpath; registration throws and the app
   hangs on the loading screen. Scope it to /bf-chat/.
2. registerSw() is made fail-soft: if registration or the /sw/init
   handshake fails (older Safari, stale cache, SW not yet controlling),
   the app must keep booting without the service worker instead of
   throwing an error dialog or reload-looping forever. Core chat does
   not need the SW (it only powers image cache / share targets).

Fails loudly if the expected upstream code is not found, so a silent
no-op patch can never ship.
"""
from pathlib import Path

BOOTSTRAP = Path("app/src/ts/bootstrap.ts")

OLD_REGISTER = '''async function registerSw() {
    await navigator.serviceWorker.register("/sw.js", {
        scope: "/"
    });
    await sleep(100);
    const da = await fetch('/sw/init');
    if (!(da.status >= 200 && da.status < 300)) {
        location.reload();
    }
}'''

NEW_REGISTER = '''async function registerSw() {
    try {
        await navigator.serviceWorker.register("/sw.js", {
            scope: "/bf-chat/"
        });
        await sleep(100);
        const da = await fetch('/bf-chat/sw/init');
        if (!(da.status >= 200 && da.status < 300)) {
            setUsingSw(false);
        }
    } catch (error) {
        console.error('Service worker unavailable, continuing without it:', error);
        setUsingSw(false);
    }
}'''


def main() -> None:
    text = BOOTSTRAP.read_text(encoding="utf-8")
    if OLD_REGISTER not in text:
        raise SystemExit("patch_source: expected registerSw() code not found in bootstrap.ts")
    text = text.replace(OLD_REGISTER, NEW_REGISTER)
    BOOTSTRAP.write_text(text, encoding="utf-8")
    print("patch_source: bootstrap.ts patched (SW scope + fail-soft registerSw)")


if __name__ == "__main__":
    main()
