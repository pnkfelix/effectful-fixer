#!/usr/bin/env python3
"""Run every FX-26 example in the book and compare what `fixpt eval` prints.

    tools/check.py [--fix] [book/NN-*.md ...]

A fenced block whose info string is `scheme` is run. One whose info string
is `scheme keep` is run too, and then stays defined for the rest of its
chapter. `scheme no-run` is not run. A `text` block that follows a block
that was run is what running it printed; `--fix` rewrites it.

FIXPT names the `fixpt` binary (default: `fixpt` on the PATH).
"""
import os, re, subprocess, sys, tempfile, glob

FIXPT = os.environ.get("FIXPT", "fixpt")
LOC = re.compile(r"^(fixpt: )\S+?\.fx:\d+:\d+: ")


def run(program):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "example.fx")
        with open(path, "w") as f:
            f.write(program)
        p = subprocess.run([FIXPT, "eval", "example.fx"], cwd=d, capture_output=True, text=True, timeout=300)
    lines = [LOC.sub(r"\1", l.rstrip()) for l in (p.stdout + p.stderr).split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def unquote(line):
    """A line of the file without its blockquote marker, and the marker."""
    m = re.match(r"^(> ?)", line)
    return (line[m.end():], m.group(1)) if m else (line, "")


def blocks(lines):
    """Each fenced block: (info, first line, last line, text lines, marker)."""
    out, i = [], 0
    while i < len(lines):
        body, mark = unquote(lines[i])
        m = re.match(r"^```(.*)$", body)
        if m:
            j, text = i + 1, []
            while j < len(lines) and unquote(lines[j])[0].strip() != "```":
                text.append(unquote(lines[j])[0])
                j += 1
            out.append((m.group(1).strip(), i, j, text, mark))
            i = j
        i += 1
    return out


def matches(expected, actual):
    if len(expected) != len(actual):
        return False
    for e, a in zip(expected, actual):
        pattern = ".*".join(re.escape(part) for part in e.split("…"))
        if not re.fullmatch(pattern, a):
            return False
    return True


def check(path, fix):
    lines = open(path).read().split("\n")
    bs = blocks(lines)
    prelude, prelude_out, failures, edits = "", 0, 0, []
    for n, (info, start, end, text, mark) in enumerate(bs):
        words = info.split()
        if not words or words[0] != "scheme" or "no-run" in words:
            continue
        program = prelude + "\n".join(text) + "\n"
        actual = run(program)[prelude_out:]
        if "keep" in words:
            prelude, prelude_out = program, prelude_out + len(actual)
        nxt = bs[n + 1] if n + 1 < len(bs) else None
        if nxt and nxt[0] == "text":
            if not matches(nxt[3], actual):
                if fix:
                    edits.append((nxt[1], nxt[2], [nxt[4] + l if l else nxt[4].rstrip() for l in actual]))
                else:
                    failures += 1
                    print(f"{path}:{start + 1}: prints\n  " + "\n  ".join(actual) + "\nwhere the book says\n  " + "\n  ".join(nxt[3]))
        elif any(l.startswith("fixpt:") or l.startswith("!") for l in actual):
            failures += 1
            print(f"{path}:{start + 1}: fails, and the book shows no output:\n  " + "\n  ".join(actual))
    for first, last, new in reversed(edits):
        lines[first + 1:last] = new
    if edits:
        open(path, "w").write("\n".join(lines))
        print(f"{path}: rewrote {len(edits)} output block(s)")
    return failures


def main():
    args = sys.argv[1:]
    fix = "--fix" in args
    paths = [a for a in args if a != "--fix"] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "book", "[0-9]*.md")))
    failures = sum(check(p, fix) for p in paths)
    print("ok" if not failures else f"{failures} example(s) differ")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
