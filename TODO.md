# To do

What is still to be done to the book. When an item is finished, move it
whole to `DONE.md`; nothing finished stays here.

## Waiting on someone

- **Fixpt: print type and effect before the value.** Asked for in
  Fixpt's `docs/requests/eval-type-and-effect-first.md`. The book already
  shows `: type ! effect` and then the value. When Fixpt prints that,
  run `tools/check.py`, then take the rewriting (`forms`, `type_first`,
  `OLD`) out of it, and the "for now" notes out of the preface and the
  README. If Fixpt chooses the three-line form instead, rerun
  `tools/check.py --fix` and revise chapter 1's first frames to match.
- **GitHub Pages.** To be turned on by the owner: Settings → Pages →
  deploy from a branch, `main`, `/ (root)`. Then put the address in the
  README.

## From the author's read (2026-12-17)

- **What the book is for**, in his words: "the exploration of the various
  type system ideas and, potentially, how they combine together." He
  finds that handled well so far, "especially when it comes to using the
  spin effect as a way to explain why various constraints are in place."
  So: keep `spin` as the thread, and prefer a frame where two ideas meet
  over a frame that adds a feature.
- He read to the end but only skimmed chapter 10 (`par`), though
  concurrency is what motivated FX-87. It may not be earning its place.

## Coverage: ideas in FX-26 the book does not touch

From a pass over Fixpt's `docs/fx26.md` (its headings, and every form it
names that no program in the book uses), 2026-12-17, at the author's
asking. Not a line-by-line reading of that document. Ordered by how much
each is a type-system idea, which is what the book is for.

- **What a test proves** (Typed Racket's latent propositions): a result
  type `(bool (then P …) (else Q …))`. Not sugar: it is how every
  narrowing works (the checkers read each test's facts from its type,
  none by name). It carries shape facts (`int?`), size facts (`<`, `<=`,
  which the termination check's counting uses) and length facts. A
  narrowed *path* (`(car x)`) lasts only until an effect that may write
  what it reads: types and effects meeting. The book uses `int?`,
  `symbol?`, `null?` in chapter 7 without saying any of this. A user's
  own `lambda` cannot yet be given such a type.
- **Sizes**: `(nlist T n)`, size variables, naturals, `confirm-length`,
  `narrayof`. The book has `nat` and nothing else.
- **`anyof`**, unions whose members may overlap, beside `oneof`.
- **Higher kinds**: `(=> (type) type)`, `dlambda`, type abbreviations and
  datatypes with parameters. Chapter 6 stops at `type`, `effect`,
  `region`.
- **Bounded effect variables**: `(e effect (within E))`.
- **Generative types** (`define-generative`): abstract, generative and
  parametric as three separate things; and **lemmas**, `proves`, proofs
  of subtyping as erased coercions.
- **Specifications**: `assert`, `assume`, `ensures`, `fixpt verify`.
- **Regions beyond chapter 5**: places, `letrena`, `letreap`, the order
  of lifetimes, frozen data's covariance in it, distinct regions.
- **Control beyond chapter 9**: prompt tags at a region, one-shot and
  composable continuations, mark keys.
- **Processes**: `spawn`, `send`, `receive`, transmissible types, `race`,
  `attempt`, monitors; the `io` effects; effect families.
- **Modules**: `moduleof`, abstract components, sealing, dependent module
  types.
- **Conventions and variadic procedures** (`vlambda`, `define-convention`).
- **Staging and macros.**
- Data with less type theory in it: fixed-width integers, floats,
  bloblets, strings and bytes at a region, arrays, mappings.

## Open questions

- **What to add.** Left out so far: modules; processes and messages;
  specifications and `fixpt verify`; places and memory (`letrena`,
  `letreap`). Which of them the book takes on is the author's call.
- **Fixpt in the page.** Run the examples in the reader's browser, from a
  WASM build of Fixpt served with the book (asm.js by `wasm2js` as a
  fallback where WASM is turned off). Not started, and not known to be
  possible as Fixpt stands: its heap reserves far more address space than
  WASM has, and its machines emit arm64 and x86-64. It would begin as a
  request to Fixpt.

## Small things

- Chapter 7 has grown long: products, sums, datatypes, `oneof`, `allof`,
  recursive types, omega and Y. It may want to be two chapters; that
  renumbers the pages after it.
- Say in the README which Fixpt commit the output is from, each time it
  is regenerated (now `1ecf96b`).
