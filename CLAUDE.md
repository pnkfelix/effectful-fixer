# Working on this book

*The Effectful Fixer* teaches FX-26 (defined by Fixpt,
`pnkfelix/fixpt`) in questions and answers, in the manner of *The Little
Lisper*. `README.md` says what is in the repository and how a chapter is
marked up. This file is what to keep to when changing it.

## The rule that matters

**Every example was run, and the book says so.** Nothing goes in an
`<pre class="out">` that Fixpt did not print (see the one exception
below).

- Build Fixpt and run `FIXPT=path/to/fixpt tools/check.py` before every
  commit. It must print `ok`.
- `drafts/` holds chapters set aside. They are not in the book and are
  checked only when named. The contracts draft needs z3 on the path
  (`pip install z3-solver`).
- Never write output by hand or from memory of the language. Write the
  program, run `tools/check.py --fix`, then read what came out and write
  the prose to it. FX-26 is still being designed, and it surprises.
- When a claim in the prose is not shown by an example ("this would be
  refused"), try it before writing it.
- When `--fix` changes a block, reread the frames around it: the prose
  says what the block shows.
- The exception: the book shows `: type ! effect` and then the value,
  ahead of Fixpt, and `tools/check.py` rewrites Fixpt's lines to that.
  `TODO.md` says when that comes out.

## How it is written

- A question on the left, an answer on the right; short. One new thing
  to a frame. The reader should be able to answer most questions before
  looking.
- A law only when the frames before it have earned it. A law is named
  for what it is about ("The Law of `spin`") and says what that thing
  means; a commandment is numbered ("The First Commandment") and is
  advice on how to write. That is the Little books' own usage; a law is
  never numbered. There are twelve laws and two commandments;
  `book/12-the-laws.html` repeats each word for word, so change both.
- The examples are the book's own: a crew, a vault, a take. Nothing is
  taken from *The Little Lisper* or its successors but the manner, and
  nothing from Heist.
- The HTML is the source and is edited by hand. There is no build step,
  and none is to be added without asking.
- Plain words. No term before the example that needs it.
- The words are the FX-91 report's. A type is a *description*; so is an
  effect, a region, a type constructor. A *kind* says which sort of
  description one is (`type`, `effect`, `region`). So "kind" is never
  used loosely ("what kind of thing"): say "sort".
- A label is always written as a keyword: `(product (#:name 'vera))`,
  `(productof (#:name symbol))`, `(extract p #:name)`, `(sum #:cash 5)`.
  Fixpt still takes a bare `name` in some of these; the book does not
  show it, since it reads as a variable.
- An effect is a limit on what may be done, said before anything runs:
  an expression "may" read, a procedure "does no more than" its effect.
  Never that it "takes" or "costs" an effect, and never wording that
  says the effect will happen.

## How the work is tracked

- `TODO.md` holds what is to be done. A finished item is moved whole to
  `DONE.md`, not ticked and left.
- Something Fixpt should do differently is not worked around quietly: it
  is written up as a file in Fixpt's `docs/requests/`, in the form of the
  ones there, for the owner to take to that team.
- The owner has said, for now, to commit straight to `main`. Ask again in
  a new session rather than assume it.
