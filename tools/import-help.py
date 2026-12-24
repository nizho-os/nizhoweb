#!/usr/bin/env python3
"""Copy the user-facing parts of Nizho's docs into help pages on this site.

    python3 tools/import-help.py ../nizho

The engineering documents stay in nizho-os/nizho under docs/. This script takes the sections of
four of them that are written for people using Nizho and writes docs/<page>.html here, in the
style of docs/index.html. Run it by hand after those documents change; the site itself still
has no build step. Needs the Python "markdown" package.
"""
import html
import re
import subprocess
import sys
from pathlib import Path

import markdown

SITE = Path(__file__).resolve().parent.parent
REPO = "https://github.com/nizho-os/nizho/blob/main"

# page, source file, title, one-line description, sections to keep (by their "## " heading; None
# keeps the whole document). The text before the first "## " is always kept.
PAGES = [
    ("guide", "GUIDE.md", "User guide",
     "How to use Nizho, from the USB stick to everyday use, and what to do when something goes wrong.", None),
    ("shortcuts", "SHORTCUTS.md", "Keyboard shortcuts",
     "Nizho's keyboard shortcuts, and which ones were pressed in a test.", None),
    ("recovery", "RECOVERY.md", "Going back to the previous version",
     "What Nizho keeps when it updates, what going back changes, and what to do when an update goes wrong.",
     ["What Nizho keeps", "What going back changes", "What is covered and what is not", "What to do"]),
    ("hardware", "HARDWARE.md", "Hardware",
     "Which computers Nizho has run on, what was not tested, and how to send a hardware report.", None),
    ("accessibility", "ACCESSIBILITY.md", "Accessibility",
     "What Nizho's desktop provides for accessibility, and what nobody has tested yet.",
     ["What Plasma, Qt and GTK already provide", "What is not tested"]),
]
# Subsections left out of a kept section (engineering detail).
DROP_SUBSECTIONS = {"Packages worth deciding on"}


def sections(md, keep):
    head, *rest = re.split(r"(?m)^## ", md)
    parts = [head]
    for block in rest:
        title = block.split("\n", 1)[0].strip()
        if keep is None or title in keep:
            sub_head, *subs = re.split(r"(?m)^### ", block)
            kept = [sub_head] + ["### " + s for s in subs if s.split("\n", 1)[0].strip() not in DROP_SUBSECTIONS]
            parts.append("## " + "".join(kept))
    return "".join(parts)


def fix_links(md):
    # Links to other docs point at the full documents in the main repository.
    def repl(m):
        text, target = m.group(1), m.group(2)
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            return m.group(0)
        path = target if "/" in target.split("#")[0] else "docs/" + target
        return f"[{text}]({REPO}/{path.lstrip('./')})"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", repl, md)


def pictures(body):
    """Screenshots of this site: use the local file, with its dark copy when the page is dark."""
    def repl(m):
        alt, name = m.group(1), m.group(2)
        one = lambda look, cls: f'<img class="{cls}" src="../img/{name}-{look}.png" alt="{alt}" width="1440" loading="lazy">'
        return one("light", "shot-l") + one("dark", "shot-d")
    # Documents that have their own page here.
    for doc, own in (("SHORTCUTS", "shortcuts"), ("RECOVERY", "recovery")):
        body = body.replace(f'href="{REPO}/docs/{doc}.md"', f'href="{own}.html"')
    return re.sub(r'<img alt="([^"]*)" src="https://nizho-os\.github\.io/nizhoweb/img/([a-z-]+)-light\.png" />', repl, body)


def page(slug, src, title, desc, keep, nizho, css, commit):
    md = (nizho / "docs" / src).read_text(encoding="utf-8")
    md = re.sub(r"\A# .*\n", "", md)  # the page sets its own heading
    body = markdown.markdown(fix_links(sections(md, keep)), extensions=["tables", "fenced_code", "toc"], output_format="html")
    body = body.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    toc = "\n".join(
        f'          <li><a href="{p}.html"{" aria-current=\"page\"" if p == slug else ""}>{html.escape(t)}</a></li>'
        for p, _, t, _, _ in PAGES)
    body = pictures(body)
    # The list at the top is for narrow windows; wide ones show it beside the text.
    body = re.sub(r"<p>Contents:</p>\n(<ol>.*?</ol>)", r'<div class="contents"><p>Contents:</p>\n\1</div>', body, count=1, flags=re.S)
    here = "\n".join(f'          <li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body))
    on = "" if here.count("<li>") < 2 else f"""  <aside class="toc on"><div class="stay">
    <nav aria-label="On this page">
      <div class="group">
        <h2>On this page</h2>
        <ul>
{here}
        </ul>
      </div>
    </nav>
  </div></aside>
"""
    which = "" if keep is None else " (the parts written for people using Nizho)"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#111317" media="(prefers-color-scheme: dark)">
<title>{html.escape(title)} · Nizho help</title>
<link rel="icon" href="../img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="../favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="../img/apple-touch-icon.png">
<link rel="canonical" href="https://nizho-os.github.io/nizhoweb/docs/{slug}.html">
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)} · Nizho help">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://nizho-os.github.io/nizhoweb/docs/{slug}.html">
<meta property="og:site_name" content="Nizho OS">
<meta property="og:image" content="https://nizho-os.github.io/nizhoweb/img/desktop-light.png">
<meta property="og:image:width" content="1440">
<meta property="og:image:height" content="900">
<meta property="og:image:alt" content="The Nizho desktop in its light look: a slim top bar, the Nizho Dock at the bottom, and the emerald ribbon wallpaper.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)} · Nizho help">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="https://nizho-os.github.io/nizhoweb/img/desktop-light.png">
<meta name="twitter:image:alt" content="The Nizho desktop in its light look: a slim top bar, the Nizho Dock at the bottom, and the emerald ribbon wallpaper.">
<!-- Made by tools/import-help.py from docs/{src} in nizho-os/nizho. Edit that file, not this one. -->
<style>
{css}
.md {{ max-width: 76ch; overflow-wrap: break-word; }}
.md > p, .md > ul, .md > ol, .md > pre, .md > .tw, .md > .contents, .contents > ol {{ margin-top: 16px; }}
.md h2 {{ margin-top: 56px; padding-top: 32px; border-top: 1px solid var(--line); }}
.md h3 {{ margin-top: 32px; }}
.md ul, .md ol {{ padding-left: 22px; }} .md li + li {{ margin-top: 6px; }}
.md pre {{ background: var(--bg-2); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; font-size: 14px; overflow-x: auto; }}
.md .tw {{ overflow-x: auto; }}
.md img {{ max-width: 100%; height: auto; border: 1px solid var(--line); border-radius: 12px; display: block; }}
.md .shot-d {{ display: none; }}
:root[data-theme="dark"] .md .shot-l {{ display: none; }} :root[data-theme="dark"] .md .shot-d {{ display: block; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .md .shot-l {{ display: none; }} :root:not([data-theme="light"]) .md .shot-d {{ display: block; }} }}
.md p > em:only-child {{ display: block; margin-top: -8px; font-size: 14px; font-style: normal; color: var(--ink-2); }}
.md code {{ overflow-wrap: anywhere; }} .md pre code {{ overflow-wrap: normal; }}
@media (max-width: 700px) {{ .md th, .md td {{ overflow-wrap: break-word; }} }}
.md table {{ border-collapse: collapse; font-size: 15px; width: 100%; }}
.md th {{ text-align: left; font: 600 14px var(--sans); color: var(--ink-2); padding: 10px 12px 10px 0; border-bottom: 1px solid var(--line); }}
.md td {{ vertical-align: top; padding: 12px 12px 12px 0; border-bottom: 1px solid var(--line); }}
/* A table with six columns may be wider than the text, up to the page lists on both sides. */
@media (min-width: 1800px) {{
  .md .tw:has(th:nth-child(6)) {{ --w: calc(min(100vw - 16px, 2240px) - 756px); width: var(--w); margin-left: calc((100% - var(--w)) / 2); }}
  .tw:has(th:nth-child(6)) table {{ table-layout: fixed; }}
  .tw th:nth-child(1):nth-last-child(6) {{ width: 15%; }} .tw th:nth-child(2):nth-last-child(5) {{ width: 13%; }} .tw th:nth-child(3):nth-last-child(4) {{ width: 106px; }}
  .tw th:nth-child(6) {{ width: 100px; }}
}}
@media (min-width: 2100px) {{ .md .tw:has(th:nth-child(6)) {{ --w: calc(min(100vw - 16px, 2240px) - 876px); }} }}
.md td:first-child {{ font-weight: 600; }}
.src {{ margin-top: 18px; font-size: 15px; color: var(--ink-2); max-width: 64ch; }}
aside.toc a[aria-current="page"] {{ color: var(--ink); background: var(--bg-2); font-weight: 600; }}
@media (min-width: 1280px) {{ .md, .src {{ max-width: none; }} }}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site">
  <div class="wrap">
    <a class="brand" href="../" aria-label="Nizho home">
      <picture class="mk-l"><source type="image/webp" srcset="../img/nizho-mark.webp"><img src="../img/nizho-mark.png" alt="" width="360" height="291"></picture><picture class="mk-d"><source type="image/webp" srcset="../img/nizho-mark-on-dark.webp"><img src="../img/nizho-mark-on-dark.png" alt="" width="360" height="291"></picture>
      <span>Nizho</span>
    </a>
    <span class="where">Help</span>
    <nav class="main" aria-label="Site">
      <a href="./">Documentation</a>
      <a href="../#honest">What we can show</a>
      <a href="https://github.com/nizho-os/nizho" rel="noopener">Source code</a>
      <button class="theme" type="button" id="theme" aria-label="Switch between light and dark">Dark</button>
    </nav>
  </div>
</header>
<div class="layout{"" if on else " two"}">
  <aside class="toc pages"><div class="stay">
    <nav aria-label="Help pages">
      <div class="group">
        <h2>Help</h2>
        <ul>
{toc}
        </ul>
      </div>
      <div class="group">
        <h2>About Nizho</h2>
        <ul>
          <li><a href="./#what-is-nizho">What is Nizho?</a></li>
          <li><a href="./#prove">What we prove, and what we don’t</a></li>
          <li><a href="./#how-it-works">How Nizho works</a></li>
          <li><a href="./#status">Project status</a></li>
          <li><a href="./#faq">Questions</a></li>
        </ul>
      </div>
    </nav>
  </div></aside>
  <main id="main">
    <h1>{html.escape(title)}</h1>
    <p class="src">Taken from <a href="{REPO}/docs/{src}">docs/{src}</a>{which} at commit
      <code>{commit}</code>. The full document is the reference.</p>
    <div class="md">
{body}
    </div>
  </main>
{on}</div>
<footer class="site">
  <div class="wrap">
    <a href="../">Home</a>
    <a href="./">Documentation</a>
    <a href="https://github.com/nizho-os/nizho" rel="noopener">Source code</a>
    <a href="https://github.com/nizho-os/nizho/issues" rel="noopener">Report a problem</a>
    <a href="https://github.com/nizho-os/nizho/security/policy" rel="noopener">Security</a>
    <a href="https://github.com/nizho-os/nizho/blob/main/LICENSE" rel="noopener">Licence: GPL-3.0</a>
    <span class="end">Developer Preview documentation. Not affiliated with Fedora or the KDE project.</span>
  </div>
</footer>
<script>
(function () {{
  var root = document.documentElement, btn = document.getElementById('theme');
  function current() {{ var t = root.getAttribute('data-theme'); return t || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); }}
  function label() {{
    btn.textContent = current() === 'dark' ? 'Light' : 'Dark';
    var bg = current() === 'dark' ? '#111317' : '#ffffff';
    [].forEach.call(document.querySelectorAll('meta[name="theme-color"]'), function (m) {{ m.removeAttribute('media'); m.setAttribute('content', bg); }});
  }}
  try {{ var saved = localStorage.getItem('nizho-theme'); if (saved) root.setAttribute('data-theme', saved); }} catch (e) {{}}
  label();
  btn.addEventListener('click', function () {{
    var next = current() === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try {{ localStorage.setItem('nizho-theme', next); }} catch (e) {{}}
    label();
  }});
  // Mark the section being read. The list works without this.
  var links = [].slice.call(document.querySelectorAll('aside.on a')), heads = links.map(function (a) {{ return document.getElementById(a.getAttribute('href').slice(1)); }});
  function mark() {{
    var n = 0;
    heads.forEach(function (h, i) {{ if (h && h.getBoundingClientRect().top < 140) n = i; }});
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) n = links.length - 1;
    links.forEach(function (a, i) {{ if (i === n) {{ if (!a.hasAttribute('aria-current')) {{ a.setAttribute('aria-current', 'true'); var box = a.closest('.stay'); box.scrollTop = Math.max(0, a.offsetTop - box.clientHeight / 2); }} }} else a.removeAttribute('aria-current'); }});
  }}
  if (links.length) {{ addEventListener('scroll', mark, {{ passive: true }}); mark(); }}
}})();
</script>
</body>
</html>
"""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    nizho = Path(sys.argv[1]).resolve()
    index = (SITE / "docs" / "index.html").read_text(encoding="utf-8")
    css = re.search(r"<style>\n(.*?)</style>", index, re.S).group(1).rstrip()
    commit = subprocess.run(["git", "-C", str(nizho), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    for slug, src, title, desc, keep in PAGES:
        out = SITE / "docs" / f"{slug}.html"
        out.write_text(page(slug, src, title, desc, keep, nizho, css, commit), encoding="utf-8")
        print(f"wrote {out.relative_to(SITE)}")


if __name__ == "__main__":
    main()
