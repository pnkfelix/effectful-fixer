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

- [`book.html`](book.html) is the whole book on one page, questions left
  and answers right. Open it in a browser.
- The chapters are Markdown, in [`book/`](book/), and read well enough as
  they are: a quoted paragraph is a question, and what follows is its
  answer.

| | |
| - | - |
| [Before You Begin](book/00-before-you-begin.md) | how to read the book |
| [1. What You Get, and What It Took](book/01-what-you-get.md) | values, types and effects; `define`, `lambda`, latent effects, `define*` |
| [2. The Crew Is a List](book/02-the-crew-is-a-list.md) | `cons`, `car`, `cdr`, `nil`; `listof` and `pairof`; what a type does not promise |
| [3. Again, and Again, and Will It Ever End?](book/03-again-and-again.md) | recursion; `spin`; `letrec`; what the termination check sees |
| [4. A Cell in the Vault](book/04-a-cell-in-the-vault.md) | `ref`, `new`, `get`, `set`; regions; `alloc`, `read`, `write` |
| [5. What Happens in the Region](book/05-what-happens-in-the-region.md) | masking; `letregion` |
| [6. One Plan, Many Jobs](book/06-one-plan-many-jobs.md) | `poly` over types, effects and regions; `proj` |
| [7. The Take](book/07-the-take.md) | products, sums, `tagcase`, `define-datatype`, `oneof`, recursive types |
| [8. On Ice](book/08-on-ice.md) | lists that can be written; cycles; `letfreeze`, `const`, `acyclic` |
| [9. The Getaway](book/09-the-getaway.md) | `cwcc`; `goto` and `comefrom`; escape tags and `prompt` |
| [10. All at Once](book/10-all-at-once.md) | `par` and interference; I-cells |
| [The Laws](book/11-the-laws.md) | all twelve |

## Every example was run

A fenced `scheme` block in a chapter is a program, and the `text` block
after it is what `fixpt eval` printed for it, refusals included.
`tools/check.py` runs them all again and compares:

```
$ FIXPT=path/to/fixpt/target/release/fixpt tools/check.py
ok
```

- A block marked `scheme keep` stays defined for the rest of its chapter;
  each chapter starts afresh.
- `scheme no-run` is shown and not run.
- An error's place in its file (`job.fx:3:14:`) is left out of the book.
- `tools/check.py --fix` rewrites the `text` blocks from what Fixpt
  prints now. Read the difference before keeping it: the prose around a
  block says what the block shows.

The output in the book is from Fixpt at commit `1ecf96b` (2026-12-16).
FX-26 is still being designed, and its messages and types change; when
they do, `tools/check.py` says where the book has fallen behind.

`tools/build.py` makes `book.html` again from the chapters.

## What is not in it

Processes and messages, modules, specifications and `fixpt verify`,
places (`letrena`, `letreap`), bloblets and arrays, delimited
continuations beyond an escape, staging and macros. Fixpt's
[`docs/fx26.md`](https://github.com/pnkfelix/fixpt/blob/main/docs/fx26.md)
has them all.
