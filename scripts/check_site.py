"""Check the built site in a real browser: accessibility and whether every page fits a phone screen.

Run after `python scripts/build.py`. Needs Playwright (`pip install playwright` and
`python -m playwright install chromium`) and axe-core (`npm install --no-save axe-core@4`).

- Runs axe-core's WCAG 2.2 AA checks on each page, in light and dark mode, and fails on any
  "serious" or "critical" problem
- Scrolls each page at 320px and 390px wide and fails if anything makes it wider than the screen
- Fails on any script error

Usage: python scripts/check_site.py [--browser chromium|firefox|webkit] [--quick | --no-axe] [--axe path/to/axe.min.js]

--quick runs axe once per page file rather than once per page and view (index.html?layer=... and the
like are skipped for axe, but still checked at phone widths). Axe's results rarely differ between
browser engines, so the workflow uses --quick for Firefox.

--no-axe skips axe and checks only phone widths and script errors. The workflow uses it for WebKit,
where axe took most of 12 minutes even with --quick; Chromium and Firefox run axe on every page.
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
         "where-to-look.html", "where-to-look.html?measure=TP09&landlord=L4240", "where-to-look.html?measure=TP01",
         "patterns.html", "pressure.html", "assess.html", "assess.html?mode=product", "data.html", "information.html", "accessibility.html"]
# Wait until the page has rendered: fonts loaded and two animation frames drawn. Faster and steadier
# than a fixed pause, which slow engines (WebKit) sometimes overran and fast ones didn't need.
SETTLED = "document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))"
# Only collect violations: building the list of passes for every element is a third of axe's time.
AXE = "tags => axe.run(document, {runOnly: {type: 'tag', values: tags}, resultTypes: ['violations']})"
# The widest the page gets: at the top, as first drawn; with every section drawn, including those
# drawn only when scrolled to (content-visibility: auto); and scrolled to the bottom, where the
# "Sections" button appears. Scrolling a screen at a time did the same but took minutes in WebKit
# on GitHub's machines, which redrew the page at every step.
WIDEST = """async () => {
  const frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const width = () => document.documentElement.scrollWidth;
  let widest = width();
  const all = document.createElement('style');
  all.textContent = '* { content-visibility: visible !important; }';
  document.head.append(all);
  await frame();
  widest = Math.max(widest, width());
  window.scrollTo(0, document.documentElement.scrollHeight);
  await frame();
  widest = Math.max(widest, width());
  all.remove();
  return widest;
}"""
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
    ap.add_argument("--quick", action="store_true",
                    help="run axe once per page file, skipping the extra views of the same page")
    ap.add_argument("--no-axe", action="store_true",
                    help="skip axe: check only phone widths and script errors")
    args = ap.parse_args()
    axe = "" if args.no_axe else Path(args.axe).read_text(encoding="utf-8")
    pages = [p for p in PAGES if (SITE / p.split("?")[0]).exists()]
    axe_pages = pages
    if args.quick:
        seen = set()
        axe_pages = [p for p in pages if not (p.split("?")[0] in seen or seen.add(p.split("?")[0]))]
    if args.no_axe:
        axe_pages = []
    srv, base = serve()
    problems = []
    with sync_playwright() as pw:
        browser = getattr(pw, args.browser).launch()
        for scheme in ("light", "dark"):
            ctx = browser.new_context(viewport={"width": 1300, "height": 900}, color_scheme=scheme)
            page = ctx.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            for p in axe_pages:
                errors.clear()
                page.goto(base + p)
                page.evaluate(SETTLED)
                page.add_script_tag(content=axe)
                res = page.evaluate(AXE, TAGS)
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
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            for p in pages:
                errors.clear()
                page.goto(base + p)
                page.evaluate(SETTLED)
                widest = page.evaluate(WIDEST)
                if widest > width + 2:
                    problems.append(f"{p} at {width}px: the page is {widest}px wide, so it scrolls sideways on a phone")
                problems += [f"{p} at {width}px: script error: {e}" for e in errors]
            ctx.close()
        browser.close()
    srv.shutdown()
    if problems:
        print(f"{len(problems)} problem(s) found:")
        for m in problems:
            print("  -", m)
        return 1
    print(f"Site checks passed in {args.browser}: "
          f"{f'{len(axe_pages)} pages checked with axe in light and dark, ' if axe_pages else 'axe skipped, '}"
          f"{len(pages)} checked at 390px and 320px wide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
