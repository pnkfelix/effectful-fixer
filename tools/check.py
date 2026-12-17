#!/usr/bin/env python3
"""Run every FX-26 example in the book and compare what `fixpt eval` prints.

    tools/check.py [--fix] [book/NN-*.html ...]

In a chapter, `<pre class="fx">` is a program, and it is run. With
`data-keep` it then stays defined for the rest of its chapter; with
`data-no-run` it is shown and not run. The `<pre class="out">` that
follows a program that was run is what running it printed; `--fix`
rewrites it.

FIXPT names the `fixpt` binary (default: `fixpt` on the PATH).
"""
import glob, html, os, re, subprocess, sys, tempfile

FIXPT = os.environ.get("FIXPT", "fixpt")
LOC = re.compile(r"^(fixpt: )\S+?\.fx:\d+:\d+: ")
PRE = re.compile(r'<pre class="(fx|out)"([^>]*)>(.*?)</pre>', re.S)


def run(program):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "example.fx"), "w") as f:
            f.write(program)
        p = subprocess.run([FIXPT, "eval", "example.fx"], cwd=d, capture_output=True, text=True, timeout=300)
    lines = [LOC.sub(r"\1", l.rstrip()) for l in (p.stdout + p.stderr).split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def matches(expected, actual):
    """Line for line; `…` in the book stands for anything."""
    if len(expected) != len(actual):
        return False
    return all(re.fullmatch(".*".join(re.escape(part) for part in e.split("…")), a) for e, a in zip(expected, actual))


def check(path, fix):
    source = open(path).read()
    pres = list(PRE.finditer(source))
    prelude, prelude_out, failures, edits = "", 0, 0, []
    line_of = lambda m: source.count("\n", 0, m.start()) + 1
    for n, m in enumerate(pres):
        if m.group(1) != "fx" or "data-no-run" in m.group(2):
            continue
        program = prelude + html.unescape(m.group(3)) + "\n"
        actual = run(program)[prelude_out:]
        if "data-keep" in m.group(2):
            prelude, prelude_out = program, prelude_out + len(actual)
        nxt = pres[n + 1] if n + 1 < len(pres) else None
        if nxt and nxt.group(1) == "out":
            expected = html.unescape(nxt.group(3)).split("\n")
            if not matches(expected, actual):
                if fix:
                    edits.append((nxt.start(3), nxt.end(3), html.escape("\n".join(actual), quote=False)))
                else:
                    failures += 1
                    print(f"{path}:{line_of(m)}: prints\n  " + "\n  ".join(actual) + "\nwhere the book says\n  " + "\n  ".join(expected))
        elif any(l.startswith("fixpt:") or l.startswith("!") for l in actual):
            failures += 1
            print(f"{path}:{line_of(m)}: fails, and the book shows no output:\n  " + "\n  ".join(actual))
    for first, last, new in reversed(edits):
        source = source[:first] + new + source[last:]
    if edits:
        open(path, "w").write(source)
        print(f"{path}: rewrote {len(edits)} output block(s)")
    return failures


def main():
    args = sys.argv[1:]
    fix = "--fix" in args
    book = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "book")
    paths = [a for a in args if a != "--fix"] or sorted(glob.glob(os.path.join(book, "[0-9]*.html")))
    failures = sum(check(p, fix) for p in paths)
    print("ok" if not failures else f"{failures} example(s) differ")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
