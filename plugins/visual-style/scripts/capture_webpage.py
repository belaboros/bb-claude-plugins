# /// script
# requires-python = ">=3.9"
# dependencies = ["playwright"]
# ///
"""Capture a web page's visual style: screenshots plus measured styles as JSON.

Usage:
  uv run capture_webpage.py URL --out DIR            # full capture
  uv run capture_webpage.py FILE_OR_URL --shot-only --out DIR --name sample
                                                     # screenshots only (e.g. of a generated sample)

Writes into DIR:
  <name>-viewport.png, <name>-full.png   screenshots (1440 px wide; 390 px with --mobile too)
  extracted.json                          colors, fonts, type scale, spacing, radii, shadows,
                                          CSS custom properties and per-element samples

Browser: Playwright's Chromium if installed, else the local Google Chrome. If no
browser starts, falls back to fetching the HTML and CSS (static, no screenshots).
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

# Runs inside the page. Collects computed styles from visible elements, weighted by area.
EXTRACT_JS = r"""
() => {
  const vis = el => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0;
  };
  const tally = () => new Map();
  const add = (m, k, w = 1) => { if (k && k !== 'none' && k !== 'normal' && k !== 'auto') m.set(k, (m.get(k) || 0) + w); };
  const top = (m, n = 25) => [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, n).map(([value, weight]) => ({ value, weight: Math.round(weight) }));
  const transparent = c => !c || c === 'transparent' || /rgba\([^)]*,\s*0\)$/.test(c);

  const bg = tally(), text = tally(), border = tally(), fonts = tally(), sizes = tally(),
        weights = tally(), lineHeights = tally(), radii = tally(), shadows = tally(),
        spacing = tally(), letterSpacing = tally();
  const all = [...document.querySelectorAll('body, body *')].filter(vis);
  for (const el of all) {
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const area = Math.min(r.width * r.height, 1440 * 900);
    if (!transparent(s.backgroundColor)) add(bg, s.backgroundColor, area);
    const ownText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (ownText) {
      const len = el.textContent.trim().length;
      add(text, s.color, len);
      add(fonts, s.fontFamily, len);
      add(sizes, s.fontSize, len);
      add(weights, s.fontWeight, len);
      add(lineHeights, s.lineHeight, len);
      add(letterSpacing, s.letterSpacing, len);
    }
    if (parseFloat(s.borderTopWidth) > 0 && !transparent(s.borderTopColor)) add(border, `${s.borderTopWidth} ${s.borderTopStyle} ${s.borderTopColor}`);
    if (s.borderRadius !== '0px') add(radii, s.borderRadius);
    add(shadows, s.boxShadow);
    for (const p of ['paddingTop', 'paddingLeft', 'marginTop', 'marginBottom', 'gap', 'rowGap'])
      if (s[p] && s[p] !== '0px' && s[p] !== 'normal') add(spacing, s[p]);
  }

  // Representative elements, first visible match of each.
  const samples = {};
  const pick = {
    body: 'body', h1: 'h1', h2: 'h2', h3: 'h3', h4: 'h4', p: 'p', a: 'main a, article a, p a, a',
    button: 'button, [role=button], a[class*=btn], a[class*=button]', input: 'input[type=text], input[type=email], input[type=search], input:not([type]), textarea',
    nav: 'nav', header: 'header', footer: 'footer', card: '[class*=card], article', table: 'table', th: 'th', td: 'td',
    code: 'code, pre', badge: '[class*=badge], [class*=tag], [class*=chip]',
  };
  const props = ['color', 'backgroundColor', 'fontFamily', 'fontSize', 'fontWeight', 'lineHeight', 'letterSpacing',
                 'textTransform', 'padding', 'margin', 'border', 'borderRadius', 'boxShadow', 'maxWidth', 'height'];
  for (const [k, sel] of Object.entries(pick)) {
    const el = [...document.querySelectorAll(sel)].find(vis);
    if (!el) continue;
    const s = getComputedStyle(el);
    samples[k] = Object.fromEntries(props.map(p => [p, s[p]]));
    samples[k].text = (el.innerText || '').trim().slice(0, 60);
  }

  // CSS custom properties declared on :root / html (readable stylesheets only).
  const vars = {};
  const rootStyle = getComputedStyle(document.documentElement);
  const walk = rules => {
    for (const rule of rules) {
      if (rule.cssRules && !rule.selectorText) { try { walk(rule.cssRules); } catch (e) {} continue; }
      if (!rule.style || !/(^|,)\s*(:root|html)\b/.test(rule.selectorText || '')) continue;
      for (const name of rule.style) if (name.startsWith('--')) vars[name] = rootStyle.getPropertyValue(name).trim() || rule.style.getPropertyValue(name).trim();
    }
  };
  for (const sheet of document.styleSheets) { try { walk(sheet.cssRules); } catch (e) { /* cross-origin */ } }

  const fontFaces = [...document.fonts].map(f => `${f.family.replace(/"/g, '')} ${f.weight} ${f.style}`);
  const fontLinks = [...document.querySelectorAll('link[href*="fonts.googleapis"], link[href*="typekit"], link[href*="fonts."]')].map(l => l.href);
  const content = document.querySelector('main, [role=main], .container, #content') || document.body;

  return {
    title: document.title,
    colors: { background: top(bg), text: top(text), border: top(border, 10) },
    typography: { families: top(fonts, 8), sizes: top(sizes), weights: top(weights, 8),
                  lineHeights: top(lineHeights, 10), letterSpacing: top(letterSpacing, 6),
                  fontFaces: [...new Set(fontFaces)].slice(0, 30), fontLinks },
    shape: { radii: top(radii, 12), shadows: top(shadows, 8) },
    spacing: top(spacing, 25),
    layout: { contentWidth: Math.round(content.getBoundingClientRect().width), pageHeight: document.documentElement.scrollHeight },
    customProperties: vars,
    samples,
  };
}
"""


def start_browser(pw):
    errors = []
    for kwargs in ({}, {"channel": "chrome"}):
        try:
            return pw.chromium.launch(**kwargs)
        except Exception as e:  # noqa: BLE001 - try the next option
            errors.append(f"{kwargs or 'bundled chromium'}: {str(e).splitlines()[0]}")
    raise RuntimeError("; ".join(errors))


def to_url(target):
    p = Path(target)
    return p.resolve().as_uri() if p.exists() else target


def capture_browser(url, out, name, shot_only, mobile):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = start_browser(pw)
        sizes = [("", 1440, 900)] + ([("-mobile", 390, 844)] if mobile else [])
        data = None
        for suffix, w, h in sizes:
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            page.goto(url, wait_until="load", timeout=45000)
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:  # noqa: BLE001 - busy pages never go idle
                pass
            page.wait_for_timeout(1000)
            page.screenshot(path=str(out / f"{name}{suffix}-viewport.png"))
            page.screenshot(path=str(out / f"{name}{suffix}-full.png"), full_page=True)
            if not shot_only and not suffix:
                data = page.evaluate(EXTRACT_JS)
            page.close()
        browser.close()
        return data


# ---- static fallback -------------------------------------------------------

COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (style-capture)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="replace")


def capture_static(url):
    html = fetch(url)
    css = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S | re.I)
    for href in re.findall(r'<link[^>]+rel=["\']?stylesheet[^>]*>', html, re.I):
        m = re.search(r'href=["\']([^"\']+)', href)
        if m:
            try:
                css.append(fetch(urllib.parse.urljoin(url, m.group(1))))
            except Exception:  # noqa: BLE001 - skip unreachable stylesheets
                pass
    text = "\n".join(css)
    top = lambda c, n=25: [{"value": v, "weight": k} for v, k in c.most_common(n)]  # noqa: E731
    return {
        "mode": "static (no browser): counts are occurrences in CSS, not on-screen area",
        "title": (re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I) or [None, ""])[1].strip(),
        "colors": {"all": top(Counter(c.lower() for c in COLOR_RE.findall(text)), 40)},
        "typography": {
            "families": top(Counter(f.strip() for f in re.findall(r"font-family\s*:\s*([^;}]+)", text)), 10),
            "sizes": top(Counter(re.findall(r"font-size\s*:\s*([^;}]+)", text))),
            "fontLinks": re.findall(r'href=["\']([^"\']*fonts[^"\']*)', html),
        },
        "shape": {"radii": top(Counter(re.findall(r"border-radius\s*:\s*([^;}]+)", text)), 12),
                  "shadows": top(Counter(re.findall(r"box-shadow\s*:\s*([^;}]+)", text)), 8)},
        "customProperties": dict(re.findall(r"(--[\w-]+)\s*:\s*([^;}]+)", text)[:300]),
    }


RGB_RE = re.compile(r"rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:\s*[,/]\s*([\d.]+))?\s*\)")


def add_hex(node):
    """Add a hex form next to every rgb()/rgba() color value, for easier reading."""
    if isinstance(node, dict):
        if isinstance(node.get("value"), str):
            hexes = []
            for r, g, b, alpha in RGB_RE.findall(node["value"]):
                h = f"#{int(r):02X}{int(g):02X}{int(b):02X}"
                hexes.append(h + (f" @{float(alpha):.2g}" if alpha and float(alpha) < 1 else ""))
            if hexes:
                node["hex"] = " ".join(hexes)
        for v in node.values():
            add_hex(v)
    elif isinstance(node, list):
        for v in node:
            add_hex(v)
    return node


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="URL, or a local HTML file with --shot-only")
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="page")
    ap.add_argument("--shot-only", action="store_true")
    ap.add_argument("--mobile", action="store_true", help="also capture a 390 px wide phone view")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    url = to_url(a.target)
    try:
        data = capture_browser(url, out, a.name, a.shot_only, a.mobile)
        mode = "browser"
    except Exception as e:  # noqa: BLE001
        if a.shot_only:
            sys.exit(f"Screenshot failed, no browser available: {e}\nInstall one with: uvx playwright install chromium")
        print(f"Browser capture failed ({e}); falling back to static HTML/CSS.", file=sys.stderr)
        data = capture_static(url)
        mode = "static"
    if data is not None:
        data = add_hex({"url": url, "mode": mode, **data})
        (out / "extracted.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    for p in sorted(out.iterdir()):
        print(p)
    print(f"mode: {mode}")


if __name__ == "__main__":
    main()
