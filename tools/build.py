#!/usr/bin/env python3
"""Make book.html from book/*.md: one page, questions left, answers right.

    tools/build.py

The chapters are written in a small part of Markdown: `#` headings, `###`
for a law, paragraphs, fenced code, `code`, *emphasis*. A blockquote is a
question; what follows it, up to the next blockquote, is its answer.
"""
import glob, html, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def inline(text):
    out, parts = [], re.split(r"(`[^`]*`)", text)
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append("<code>" + html.escape(part[1:-1]) + "</code>")
        else:
            part = html.escape(part)
            part = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", part)
            part = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", part)
            part = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', part)
            out.append(part)
    return "".join(out)


def render(lines):
    """Paragraphs and fenced blocks, as HTML."""
    out, para, i = [], [], 0

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)).replace("  ", " ") + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        m = re.match(r"^```(.*)$", line)
        if m:
            flush()
            kind = "out" if m.group(1).strip() == "text" else "code"
            body, i = [], i + 1
            while i < len(lines) and lines[i].strip() != "```":
                body.append(lines[i])
                i += 1
            rows = "".join("<span>" + (html.escape(l) or " ") + "</span>" for l in body)
            out.append(f'<pre class="{kind}">{rows}</pre>')
        elif not line.strip():
            flush()
        elif line.startswith("- "):
            flush()
            out.append("<p class=\"item\">" + inline(line[2:]) + "</p>")
        else:
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def chapter(path):
    lines = open(path).read().split("\n")
    out, i, n = [], 0, len(lines)
    slug = os.path.basename(path)[:-3]

    def take(pred):
        nonlocal i
        got, fenced = [], False
        while i < n:
            body = lines[i][2:] if lines[i].startswith("> ") else lines[i][1:] if lines[i].startswith(">") else lines[i]
            if body.startswith("```"):
                fenced = not fenced
            elif not fenced and not pred(lines[i]):
                break
            got.append(lines[i])
            i += 1
        return got

    while i < n:
        line = lines[i]
        if line.startswith("# "):
            out.append(f'<h2 id="{slug}">{inline(line[2:])}</h2>')
            i += 1
        elif line.startswith("### "):
            title = line[4:]
            i += 1
            body = take(lambda l: not l.startswith(">") and not l.startswith("#"))
            out.append(f'<aside class="law"><h3>{inline(title)}</h3>{render(body)}</aside>')
        elif line.startswith(">"):
            q = take(lambda l: l.startswith(">"))
            q = [l[2:] if l.startswith("> ") else l[1:] for l in q]
            a = take(lambda l: not l.startswith(">") and not l.startswith("#"))
            out.append(f'<div class="frame"><div class="q">{render(q)}</div><div class="a">{render(a)}</div></div>')
        elif line.strip():
            body = take(lambda l: not l.startswith(">") and not l.startswith("#"))
            out.append(f'<div class="prose">{render(body)}</div>')
        else:
            i += 1
    return slug, lines[0][2:] if lines and lines[0].startswith("# ") else slug, "\n".join(out)


CSS = """
:root { --paper:#fbf8f1; --ink:#22201c; --rule:#cfc6b4; --soft:#6d6558; --code:#f1ebdd; --out:#e9efe6; --law:#7a2e1f; }
@media (prefers-color-scheme: dark) {
  :root { --paper:#1b1a17; --ink:#e8e2d5; --rule:#47423a; --soft:#a69d8d; --code:#26241f; --out:#1f2721; --law:#e0917c; }
}
* { box-sizing: border-box; }
body { margin:0; background:var(--paper); color:var(--ink); font:17px/1.5 Georgia, "Iowan Old Style", "Palatino Linotype", serif; }
main { max-width: 1080px; margin: 0 auto; padding: 2rem 1.25rem 6rem; }
header.title { text-align:center; padding: 5rem 0 3rem; }
header.title h1 { font-size: 3rem; margin:0; letter-spacing:.02em; font-weight:normal; }
header.title p { color:var(--soft); font-style:italic; margin:.75rem 0 0; }
nav ol { columns: 2; max-width: 40rem; margin: 0 auto 3rem; padding-left: 1.5rem; }
nav li { list-style: none; margin:.15rem 0; }
a { color: inherit; }
h2 { font-size: 1.9rem; font-weight: normal; text-align:center; margin: 5rem 0 2rem; padding-top: 2rem; border-top: 3px double var(--rule); }
.frame { display:grid; grid-template-columns: 1fr 1fr; border-top: 1px solid var(--rule); }
.frame > div { padding: .7rem 1rem; min-width:0; }
.frame .q { border-right: 1px solid var(--rule); }
.frame p, .prose p { margin: 0 0 .6rem; }
.frame p:last-child { margin-bottom:0; }
.prose { max-width: 42rem; margin: 0 auto 1rem; }
p.item { padding-left: 1.2rem; text-indent: -1.2rem; }
code, pre { font: .82em/1.45 ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
code { background: var(--code); padding: .05em .25em; border-radius: 3px; }
pre { margin: .4rem 0 .6rem; padding: .55rem .7rem; border-radius: 4px; background: var(--code); overflow-x:auto; }
pre span { display:block; white-space: pre; }
pre.out { background: var(--out); border-left: 3px solid var(--rule); }
pre.out span { white-space: pre-wrap; overflow-wrap:anywhere; padding-left: 2ch; text-indent: -2ch; }
aside.law { margin: 2.2rem auto; max-width: 34rem; border: 3px double var(--law); padding: 1rem 1.5rem 1.1rem; text-align:center; }
aside.law h3 { margin:0 0 .5rem; font-weight: normal; font-variant: small-caps; letter-spacing:.08em; color: var(--law); font-size:1.15rem; }
aside.law p { margin:0; }
@media (max-width: 720px) {
  .frame { grid-template-columns: 1fr; }
  .frame .q { border-right: 0; }
  .frame .a { padding-left: 2rem; }
  nav ol { columns: 1; }
}
"""


def main():
    paths = sorted(glob.glob(os.path.join(ROOT, "book", "*.md")))
    chapters = [chapter(p) for p in paths]
    toc = "\n".join(f'<li><a href="#{slug}">{html.escape(title)}</a></li>' for slug, title, _ in chapters)
    body = "\n".join(text for _, _, text in chapters)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Effectful Fixer</title>
<style>{CSS}</style></head>
<body><main>
<header class="title"><h1>The Effectful Fixer</h1><p>FX-26 in questions and answers</p></header>
<nav><ol>
{toc}
</ol></nav>
{body}
</main></body></html>
"""
    out = os.path.join(ROOT, "book.html")
    open(out, "w").write(page)
    print(f"wrote {os.path.relpath(out)}: {len(chapters)} parts, {len(page) // 1024} KiB")


if __name__ == "__main__":
    main()
