# Done

Finished items, moved here whole from `TODO.md`, newest first.

## 2026-12-17

- **Type and effect before the value.** The book shows an expression as
  `: type ! effect` and then its value on the next line. Chapter 1's
  first frames and the First Law were rewritten to that order;
  `tools/check.py` rewrites Fixpt's one-line output until Fixpt prints
  it. The request to Fixpt is its
  `docs/requests/eval-type-and-effect-first.md`.
- **`let` around a `lambda`, in chapter 1.** `fixed-share` shows the read
  of a global moving out of the procedure's type and into the effect of
  defining it.
- **HTML is the source.** The chapters are hand-written HTML pages, and
  the checker reads them. The Markdown chapters and the script that
  built a page from them are gone.
- **A first draft.** A preface, ten chapters and twelve laws, with
  invented examples (a crew, a vault, a take), every one of them run.
