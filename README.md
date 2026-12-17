# The Effectful Fixer

A book about [FX-26](https://github.com/pnkfelix/fixpt), in questions and
answers.

FX-26 is a language whose types say what code *does*: what it reads and
writes, whether it may run for ever, whether it may leave without
returning, what may be done at the same time as what. This book teaches
that one idea from nothing, a question at a time, in the manner of *The
Little Lisper* and its successors: a question on the left, an answer on
the right, and a law when one has been earned. The examples are its own,
and concern a crew, a vault and a take.

## Reading it

The book is HTML, written by hand: open [`index.html`](index.html) in a
browser. Each chapter is a page in [`book/`](book/), with the question on
the left and the answer on the right, and `book/book.css` is how they
look. There is nothing to build.

| Page | Covers |
| - | - |
| [Before You Begin](book/00-before-you-begin.html) | how to read the book |
| [1. What You Get, and What It May Do](book/01-what-you-get.html) | values, types and effects; `define`, `lambda`, latent effects, `define*` |
| [2. The Crew Is a List](book/02-the-crew-is-a-list.html) | `cons`, `car`, `cdr`, `nil`; `listof` and `pairof`; what a type does not promise |
| [3. Again, and Again, and Will It Ever End?](book/03-again-and-again.html) | recursion; `spin`; `letrec`; what the termination check sees |
| [4. A Cell in the Vault](book/04-a-cell-in-the-vault.html) | `ref`, `new`, `get`, `set`; regions; `alloc`, `read`, `write` |
| [5. What Happens in the Region](book/05-what-happens-in-the-region.html) | masking; `letregion` |
| [6. One Plan, Many Jobs](book/06-one-plan-many-jobs.html) | `poly` over types, effects and regions; `proj`; descriptions and kinds; `dlambda` |
| [7. The Take](book/07-the-take.html) | products, sums, `tagcase`, `define-datatype`, `oneof`, `allof`, recursive types, self-application and the Y combinator |
| [8. On Ice](book/08-on-ice.html) | lists that can be written; cycles; `letfreeze`, `const`, `acyclic` |
| [9. The Getaway](book/09-the-getaway.html) | `cwcc`; `goto` and `comefrom`; escape tags and `prompt` |
| [10. All at Once](book/10-all-at-once.html) | `par` and interference; I-cells |
| [11. The Front](book/11-the-front.html) | `module`, `with`, `moduleof`; a type hidden (`abs`) and where it may go; `select`; a type made new (`define-generative`); hidden and new as two things |
| [The Laws and Commandments](book/12-the-laws.html) | all twelve laws and two commandments |

## What is in this repository

| File | What it is |
| - | - |
| `index.html` | the contents page |
| `book/NN-*.html` | the chapters, one page each, written by hand |
| `book/book.css` | how they look |
| `book/book.js` | fits programs and output to the column: re-indents an S-expression too long for its line, and breaks `: type ! effect` before the `!`. The pages read the same without it |
| `tools/check.py` | runs every example and compares what Fixpt prints |
| `drafts/` | chapters set aside, not part of the book and not checked unless named: `tools/check.py drafts/the-fine-print.html` |
| `docs/requests/` | what the book would like from another project, kept here for the owner to carry over |
| `notes/` | friction logs: what got in the way in Fixpt while a chapter was written; `notes/macros-model/` holds the programs behind the macros log |
| `TODO.md` | what is still to be done |
| `DONE.md` | what was done, moved out of `TODO.md` |
| `CLAUDE.md` | guidance for an LLM working on the book |

## Writing it

A chapter is a run of frames, and now and then a law:

```html
<section class="frame">
  <div class="q">
    <p>What is in the stash?</p>
    <pre class="fx">(get stash)</pre>
  </div>
  <div class="a">
    <pre class="out">: int ! (maxeff (read @vault) (read (globals stash)))
0</pre>
    <p><code>0</code>. <code>get</code> looks inside a cell.</p>
  </div>
</section>

<aside class="law">
  <h2>The Sixth Law</h2>
  <p>A cell lives at a region. …</p>
</aside>
```

## Every example was run

A `<pre class="fx">` in a chapter is a program, and the `<pre
class="out">` after it is what `fixpt eval` printed for it, refusals
included. `tools/check.py` runs them all again and compares:

```
$ FIXPT=path/to/fixpt/target/release/fixpt tools/check.py
ok
```

- `<pre class="fx" data-keep>` stays defined for the rest of its chapter;
  each chapter starts afresh.
- `<pre class="fx" data-no-run>` is shown and not run.
- `<pre class="fx" data-fresh>` forgets what its chapter has kept.
- `<pre class="fx" data-cmd="test">` and `data-cmd="verify NAME…"` give
  the program (what is kept, and the block, which may be empty) to
  `fixpt test` or `fixpt verify`; the output block is all it printed.
  `fixpt verify` uses z3 when it finds one, and the draft in `drafts/` shows what it
  says with z3 (`pip install z3-solver`).
- An error's place in its file (`job.fx:3:14:`) is left out of the book.
- The book shows an expression as `: type ! effect` and then its value
  on the next line. Fixpt at `1ecf96b` prints `value : type ! effect` on
  one line; it has been asked to change
  (`docs/requests/eval-type-and-effect-first.md` in Fixpt), and until
  it does `tools/check.py` rewrites its lines before comparing. The
  checker looks at what Fixpt prints for `5` to decide, so it needs no
  change when Fixpt does.
- `tools/check.py --fix` rewrites the `out` blocks from what Fixpt prints
  now. Read the difference before keeping it: the prose around a block
  says what the block shows.

The output in the book is from Fixpt at commit `1ecf96b` (2026-12-16).
FX-26 is still being designed, and its messages and types change; when
they do, `tools/check.py` says where the book has fallen behind.

## What is not in it

Processes and messages, modules, specifications and `fixpt verify`,
places (`letrena`, `letreap`), bloblets and arrays, delimited
continuations beyond an escape, staging and macros. Fixpt's
[`docs/fx26.md`](https://github.com/pnkfelix/fixpt/blob/main/docs/fx26.md)
has them all.
