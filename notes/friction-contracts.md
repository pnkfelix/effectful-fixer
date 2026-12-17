# Friction log: contracts ("The Fine Print")

What got in the way while writing chapter 11, for the Fixpt team. Each
was seen, not supposed: Fixpt at `1ecf96b`, 2026-12-17, z3 4.x on the
path. Not yet a request; the ones worth asking for go to Fixpt's
`docs/requests/` when the owner has read this.

In the programs below `owed` is

```
(define owed (-> ((x : int)) int (ensures r (<= 0 r)))
  (lambda (x) (if (< x 0) (- 0 x) x)))
```

and "the wrong `owed`" has `x` for `(- 0 x)`.

## Probably bugs

1. **`fixpt test` refuses a `define*` whose contract calls a procedure.**
   `eval` and `verify` take it.

   ```
   (define near? (-> ((a : int) (b : int)) bool)
     (lambda (a b) (if (<= a (+ b 1)) (<= b (+ a 1)) #f)))
   (define* half (-> ((n : int)) int (ensures r (near? (+ r r) n)))
     (lambda (n) (quotient n 2)))
   ```

   `fixpt test`: "`define*` defines a procedure: a `lambda`". With
   `define` it is tested. The chapter uses `define` there for this
   reason only.

2. **A `lambda` passed where a contract is expected takes the contract
   on, and only `verify` looks.**

   ```
   (define hire
     (-> ((f : (-> ((x : int)) int (requires (< 0 x)) (ensures r (<= 0 r))))) int)
     (lambda (f) (f 7)))
   (hire (lambda (x) (- 0 x)))
   ```

   `eval` gives `-7`. `test` reports `owed` and nothing else: it neither
   tests `hire` nor the `lambda`. `verify` says "`lambda@329`: not
   verified". But a *named* procedure of type `(-> (int) int)` in the
   same place is refused by the type checker ("it requires more, or
   ensures less, than is expected, as far as the prover can tell"). So
   the same body is a type error with a name and accepted without one.
   Left out of the chapter.

## A proof that says more than it knows

3. **A caller is "verified" on the word of a callee that is not.** With
   the wrong `owed`, `share` requiring `(< 0 n)`, and
   `(share take (+ 1 (owed debt)))` in `cut`: "`cut`: verified (7
   obligations proved)", and `(cut 100 -1)` divides by zero. That is
   modular proof doing what it does, and the chapter shows it as that.
   But asked for `cut` alone, the report ends "1 of 1 words verified",
   with nothing to say that it rests on `owed`. Even the whole program
   says "`program`: verified" of a top-level call that fails. A report
   could say "verified, given `owed`" until `owed` is.

## Names

4. **`verify FILE NAME` knows only a direct `lambda`.** A procedure made
   by `(define wait T (letrec ((go …)) go))` is "`go@172`", and one made
   by `(define cut T (let ((share share)) (lambda …)))` is
   "`lambda@298`"; `verify FILE wait` says "`wait`: no word of that
   name / 0 of 0 words verified" (and exits as if nothing were wrong?
   not checked). The number is a place in the file, so the name changes
   when anything above it does. The `let` that brings a global in is the
   pattern chapter 1 teaches.
5. **Parameter names come and go.** A false `ensures` is reported "with
   x = -1, the result is -1". One not proved is "(slot 0) = 2", "v1 =
   0". `test` of the `let`-made `cut` above says "for %p0 = 1, %p1 = -2"
   though its type names `take` and `debt`.
6. **"word"** ("1 of 1 words verified") is the compiler's term, and the
   reader of a contract has not met it.
7. **"taken"** ("100 inputs, 52 taken") needs a sentence: the inputs
   that kept the `requires`.

## What the fine print cannot say

8. **Nothing about state.** `(ensures r (= (get stash) n))` on a
   procedure that writes `stash`: "`stash` names no parameter or result
   here". And a procedure that reads a cell cannot be called in a
   contract ("is called in a specification, so must be `pure`"), which
   is right for a proposition that must mean one thing, but leaves no
   way at all to say what a `set` did. No before and after, no
   invariant of a cell. This is where rep invariants, abstraction
   functions and history variables would have to start, and the chapter
   ends by saying so.
9. **Nothing about the parts of a pair.** `(ensures r (fair? (car r)
   (cdr r)))` with `r` a `(pairof int int @heap)`: "`r` is not an
   `int`". The message does not say what may be written there. (A list
   may be handed whole to a logic function, as Fixpt's own `sorted?`
   tests do.)

## The tools

10. **`fixpt test` takes no names**, where `verify` does; it tests every
    procedure with a contract in the file. A chapter that builds up a
    program gets a longer report each frame.
11. **Without z3 the reports are much poorer**: "not proved: the
    ensures: (implies (and #t (< (slot 0) 0)) (<= 0 (slot 0)))" where
    with it: "false: with x = -1, the result is -1". The book shows the
    reports with z3 found, so its checker now needs z3 (`pip install
    z3-solver` puts one on the path).
12. **`eval` checks no contract, even one it could.** `(share 100 0)`
    against `(requires (< 0 n))` runs to "division by zero". A mode that
    checks `requires` and `ensures` as it runs (as `assert` is checked)
    would make the first frames of the chapter less strange; as it is
    the book has to say "carried, and nobody has read it yet".

## Abstraction functions (tried after the chapter)

The programs are in Fixpt's
`docs/requests/abstraction-functions-and-math-types.md`.

13. **`fixpt test` fails on a contract over a generative type**:
    "check: `up` is declared a (subr pure (int) tally): a tally is
    expected here, and this is a int", of a program `eval` and `verify`
    take.
14. **An abstraction function can be stated, and clients can use it,
    but its implementation cannot be proved**, and a right and a wrong
    implementation get the same "not proved" report.
15. **A logic function that unseals must bring `down` in by `let`**;
    written directly it reads a global and is not `pure`.
16. **Inside a `module`** the same contract is "`r` is not an `int`".

## Seen and liked

- "not proved … but run, it holds for n = 2: the proof lacks a fact the
  run has": three outcomes kept apart, in the report itself. The chapter
  uses it as is.
- A `spin` procedure that never returns verifies any `ensures`, and its
  type says `spin`. Partial correctness from the contract, the return
  from the effect: the chapter's fourteenth law.
- A call in a contract must be `pure`, and that one word rules out both
  the cell and the loop.
