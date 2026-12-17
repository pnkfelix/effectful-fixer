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
- **The author's read of the first draft.** Nothing past chapter 1 has
  been read by him yet. His notes decide the next items here.
- **GitHub Pages.** To be turned on by the owner: Settings → Pages →
  deploy from a branch, `main`, `/ (root)`. Then put the address in the
  README.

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
- The chapters call an effect "what it took" in places. An effect is what
  the expression *may* do, said before it runs; chapter 1 now says so,
  and the later chapters could be read once more with that in mind.
