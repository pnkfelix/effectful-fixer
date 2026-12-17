# Done

Finished items, moved here whole from `TODO.md`, newest first.

## 2026-12-17

- **"The Fine Print", chapter 11: contracts.** `ensures` and `requires`
  carried in a type and not read by running; `fixpt test` and `fixpt
  verify` as the two readers; whose job each clause is (the thirteenth
  law); a procedure standing in for another, refused by the type checker
  when it requires more; a proof that leans on a callee whose contract
  is false; a procedure that never returns and so ensures anything, and
  why the type's `spin` is what saves it (the fourteenth law); a
  procedure called in a contract, which must be `pure`; proved, false
  and not proved; that a contract cannot speak of a cell; `assert` in a
  harness. The laws page is now 12. `tools/check.py` runs a frame with
  `data-cmd="test"` or `data-cmd="verify NAME…"`, and `data-fresh`
  starts a chapter's definitions over. What got in the way is in
  `notes/friction-contracts.md`.
- **Description functions.** Chapter 6 ends with `dlambda` and the arrow
  kinds: an effect family `rw`, a type function `change`, kind errors,
  the short form `(define-type (pile (a type)) …)`, a procedure
  polymorphic in a type constructor (`with-it`, which needs `proj`), and
  why a description cannot go round for ever (`loop`, `(fix id)`). Fixpt
  infers a description function only against a generative type, never a
  transparent one, so `proj` is needed; that bridge to modules is still
  to be used when modules are written.
- **Self-reference and `allof`.** Chapter 3 says why a loop through a
  global is serious, with a knot tied by redefinition. Chapter 7 has
  `allof` (the fence's `skim`, the vault door's `flip`, `bump`), what it
  cannot say (that the old door is gone), omega, the Y combinator, and
  `(x x)` pure under `allof`.
- **The page fits itself.** In two columns a program stands level with
  its type and effect, and a program of several forms is rows, each
  level with what was said of it. `book/book.js` re-indents any
  S-expression too long for its column and breaks `: type ! effect`
  before the `!`. Questions that only repeated their program are gone.
- **The checker paired lines with the wrong forms**, after one of
  Fixpt's `; … redefined` remarks and after a `define-type` (which
  prints nothing), so some blocks in chapters 1, 3, 5, 6 and 7 showed a
  definition as an expression or the reverse. Fixed in `tools/check.py`
  and the blocks regenerated.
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
