#!/usr/bin/env python3
"""Run every FX-26 example in the book and compare what `fixpt eval` prints.

    tools/check.py [--fix] [book/NN-*.html ...]

In a chapter, `<pre class="fx">` is a program, and it is run. With
`data-keep` it then stays defined for the rest of its chapter; with
`data-no-run` it is shown and not run. The `<pre class="out">` that
follows a program that was run is what running it printed; `--fix`
rewrites it. `data-fresh` forgets what the chapter has kept so far.

With `data-cmd="test"` or `data-cmd="verify NAME…"` the program (what is
kept, and this) is given to `fixpt test` or `fixpt verify` instead, and
the output block is all that printed. `fixpt verify` asks z3 where it
finds one, and the book's reports are those it gives with z3 found.

FIXPT names the `fixpt` binary (default: `fixpt` on the PATH).

The book shows an expression's type and effect first and its value on the
next line, which Fixpt has been asked to print (its docs/requests/
eval-type-and-effect-first.md). A Fixpt that still prints `value : T ! E`
on one line has its lines rewritten here before they are compared.
"""
import glob, html, os, re, subprocess, sys, tempfile

FIXPT = os.environ.get("FIXPT", "fixpt")
LOC = re.compile(r"^(fixpt: )\S+?\.fx:\d+:\d+: ")
AT = re.compile(r"\bat \S+?\.fx:\d+:\d+, ")
CMD = re.compile(r'data-cmd="([^"]*)"')
PRE = re.compile(r'<pre class="(fx|out)"([^>]*)>(.*?)</pre>', re.S)


def forms(program):
    """The head of each top-level form, and how many lines it reports."""
    out, i, n = [], 0, len(program)
    while i < n:
        c = program[i]
        if c.isspace() or c in "'`,":
            i += 1
        elif c == ";":
            i = program.find("\n", i) % (n + 1)
        else:
            start, depth = i, 0
            while i < n:
                c = program[i]
                if c == ";":
                    i = program.find("\n", i) % (n + 1)
                    continue
                if c == '"':
                    i += 1
                    while i < n and program[i] != '"':
                        i += 2 if program[i] == "\\" else 1
                elif c in "([":
                    depth += 1
                elif c in ")]":
                    depth -= 1
                elif c.isspace() and depth == 0:
                    break
                i += 1
                if depth == 0 and c in ')]"':
                    break
            text = program[start:i]
            head = re.match(r"\((\S+)", text)
            head = head.group(1) if head else ""
            if head == "define-datatype":
                out.append(len(re.findall(r"\(", re.sub(r"\([^()]*\)", "()", text[1:]))))
            elif head == "define-generative":
                out.append(len(re.findall(r"#:(?:un)?seal\b", text)))  # its conversions
            elif head == "define-type":
                out.append(0)  # says nothing
            elif head.startswith("define"):
                out.append(1)
            else:
                out.append(None)  # an expression
    return out


def type_first(program, lines):
    """`value : T ! E` as `: T ! E` and then the value, for each expression."""
    todo, out = [n for n in forms(program) if n != 0], []
    for line in lines:
        if line.startswith(("fixpt:", "! ", ";", "  ")) or not todo:
            out.append(line)
        elif todo[0] is not None:
            todo[0] -= 1
            if not todo[0]:
                todo.pop(0)
            out.append(line)
        else:
            todo.pop(0)
            value, _, found = line.rpartition(" : ")
            out.append(": " + found)
            if value:
                out.append(value)
    return out


OLD = None


def run(program):
    global OLD
    if OLD is None:
        OLD = False
        OLD = not run("5\n")[0].startswith(": ")
    lines = run1(program)
    return type_first(program, lines) if OLD else lines


def run1(program, cmd="eval"):
    """What `fixpt CMD example.fx ARG…` prints, without its places."""
    cmd, *names = cmd.split()
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "example.fx"), "w") as f:
            f.write(program)
        p = subprocess.run([FIXPT, cmd, "example.fx"] + names, cwd=d, capture_output=True, text=True, timeout=300)
    lines = [AT.sub("at ", LOC.sub(r"\1", l.rstrip())) for l in (p.stdout + p.stderr).split("\n")]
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
        if "data-fresh" in m.group(2):
            prelude, prelude_out = "", 0
        program = prelude + html.unescape(m.group(3)) + "\n"
        cmd = CMD.search(m.group(2))
        if not cmd or "data-keep" in m.group(2):
            lines = run(program)
            # An error found before anything ran comes with none of the
            # earlier forms' lines before it.
            early = [k for k, l in enumerate(lines[:prelude_out]) if l.startswith("fixpt:")]
            actual = lines[early[0]:] if early else lines[prelude_out:]
            if "data-keep" in m.group(2):
                prelude, prelude_out = program, prelude_out + len(actual)
        if cmd:
            actual = run1(program, cmd.group(1))  # all of it, as printed
        nxt = pres[n + 1] if n + 1 < len(pres) else None
        if nxt and nxt.group(1) == "out":
            expected = html.unescape(nxt.group(3)).split("\n")
            if not matches(expected, actual):
                if fix:
                    edits.append((nxt.start(3), nxt.end(3), html.escape("\n".join(actual), quote=False)))
                else:
                    failures += 1
                    print(f"{path}:{line_of(m)}: prints\n  " + "\n  ".join(actual) + "\nwhere the book says\n  " + "\n  ".join(expected))
        elif not cmd and any(l.startswith("fixpt:") or l.startswith("!") for l in actual):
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
