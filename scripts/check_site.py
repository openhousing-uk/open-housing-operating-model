"""Check the built site in a real browser: accessibility and whether every page fits a phone screen.

Run after `python scripts/build.py`. Needs Playwright (`pip install playwright` and
`python -m playwright install chromium`) and axe-core (`npm install --no-save axe-core@4`).

- Runs axe-core's WCAG 2.2 AA checks on each page, in light and dark mode, and fails on any
  "serious" or "critical" problem
- Scrolls each page at 320px and 390px wide and fails if anything makes it wider than the screen
- Fails on any script error

Usage: python scripts/check_site.py [--axe path/to/axe.min.js]
"""
import argparse
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
PAGES = ["index.html", "index.html?layer=tsm:theme", "index.html?layer=regulation:changing",
         "index.html?layer=ai-impact:route&symbols=1", "information.html?flow=damp-and-mould", "ask-ai.html", "tools.html",
         "patterns.html", "pressure.html", "assess.html", "assess.html?mode=product", "data.html", "information.html", "accessibility.html"]
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(SITE))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--axe", default=str(ROOT / "node_modules" / "axe-core" / "axe.min.js"))
    ap.add_argument("--browser", choices=["chromium", "firefox", "webkit"], default="chromium",
                    help="browser engine to test in: chromium (Chrome, Edge), firefox, or webkit (Safari)")
    args = ap.parse_args()
    axe = Path(args.axe).read_text(encoding="utf-8")
    pages = [p for p in PAGES if (SITE / p.split("?")[0]).exists()]
    srv, base = serve()
    problems = []
    with sync_playwright() as pw:
        browser = getattr(pw, args.browser).launch()
        for scheme in ("light", "dark"):
            ctx = browser.new_context(viewport={"width": 1300, "height": 900}, color_scheme=scheme)
            page = ctx.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            for p in pages:
                errors.clear()
                page.goto(base + p)
                page.wait_for_timeout(600)
                page.add_script_tag(content=axe)
                res = page.evaluate("tags => axe.run(document, {runOnly: {type: 'tag', values: tags}})", TAGS)
                for v in res["violations"]:
                    if v["impact"] in ("serious", "critical"):
                        where = ", ".join((n["target"] or ["?"])[0] for n in v["nodes"][:3])
                        problems.append(f"{p} ({scheme}): {v['help']} [{v['id']}], {len(v['nodes'])} element(s), e.g. {where}")
                problems += [f"{p} ({scheme}): script error: {e}" for e in errors]
            ctx.close()
        for width in (320, 390):
            phone = {} if args.browser == "firefox" else {"is_mobile": True}  # Firefox can't emulate a phone, only its width
            ctx = browser.new_context(viewport={"width": width, "height": 800}, has_touch=True, **phone)
            page = ctx.new_page()
            for p in pages:
                page.goto(base + p)
                page.wait_for_timeout(500)
                height = page.evaluate("document.documentElement.scrollHeight")
                widest = 0
                for y in range(0, height, 700):
                    page.evaluate(f"window.scrollTo(0, {y})")
                    page.wait_for_timeout(30)
                    widest = max(widest, page.evaluate("document.documentElement.scrollWidth"))
                if widest > width + 2:
                    problems.append(f"{p} at {width}px: the page is {widest}px wide, so it scrolls sideways on a phone")
            ctx.close()
        browser.close()
    srv.shutdown()
    if problems:
        print(f"{len(problems)} problem(s) found:")
        for m in problems:
            print("  -", m)
        return 1
    print(f"Site checks passed in {args.browser}: {len(pages)} pages, light and dark, at 1300px, 390px and 320px wide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
