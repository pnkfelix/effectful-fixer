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
