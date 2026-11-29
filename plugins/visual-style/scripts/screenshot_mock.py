# /// script
# requires-python = ">=3.9"
# dependencies = ["playwright"]
# ///
"""Screenshot a mock UI HTML file.

Usage:
  uv run screenshot_mock.py mock.html [--out mock.png] [--selector .screen] [--scale 2]

Captures the element matching --selector (default `.screen`, the fixed mock canvas);
if there is none, the full page. Writes the PNG next to the HTML unless --out is given,
then prints its path and pixel size, plus a warning for any text that overflows its box.

Browser: Playwright's Chromium if installed (`uvx playwright install chromium`),
else the local Google Chrome.
"""
import argparse
import sys
from pathlib import Path

# Elements whose content is wider/taller than their box (clipped or spilling text).
OVERFLOW_JS = r"""
(sel) => {
  const root = document.querySelector(sel) || document.body;
  const out = [];
  for (const el of root.querySelectorAll('*')) {
    const s = getComputedStyle(el);
    if (s.display === 'inline' || el.closest('svg')) continue;
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!hasText) continue;
    if (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1) {
      if (s.textOverflow === 'ellipsis') continue;
      out.push(`${el.tagName.toLowerCase()}.${[...el.classList].join('.')}: "${el.textContent.trim().slice(0, 40)}"`);
    }
  }
  return out;
}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", help="local HTML file")
    ap.add_argument("--out", help="PNG path (default: <html>.png)")
    ap.add_argument("--selector", default=".screen")
    ap.add_argument("--scale", type=float, default=2, help="device scale factor (default 2)")
    a = ap.parse_args()

    src = Path(a.html).resolve()
    if not src.is_file():
        sys.exit(f"not found: {src}")
    out = Path(a.out).resolve() if a.out else src.with_suffix(".png")

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = None
        for kwargs in ({}, {"channel": "chrome"}):
            try:
                browser = pw.chromium.launch(**kwargs)
                break
            except Exception:
                continue
        if browser is None:
            sys.exit("no browser: run `uvx playwright install chromium` or install Google Chrome")
        page = browser.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=a.scale)
        page.goto(src.as_uri())
        page.wait_for_load_state("networkidle")
        page.evaluate("document.fonts.ready")
        el = page.query_selector(a.selector)
        if el:
            el.screenshot(path=str(out))
        else:
            page.screenshot(path=str(out), full_page=True)
        box = el.bounding_box() if el else None
        overflow = page.evaluate(OVERFLOW_JS, a.selector)
        browser.close()

    size = f"{round(box['width'] * a.scale)}x{round(box['height'] * a.scale)}" if box else "full page"
    print(f"{out} ({size})")
    for o in overflow:
        print(f"overflow: {o}")


if __name__ == "__main__":
    main()
