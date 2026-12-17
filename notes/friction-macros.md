# Friction log: macros

The macros chapter is an investigation (see `TODO.md`): tiny macros, one
at a time, and this log beside them, to find what the author means by
"the current macro API in FX26 still feels clunky to me. I don't know
what bothers me about it". Each entry was seen, against Fixpt `cb71905`,
2026-12-17. Opinions are marked as mine. Not yet a request to Fixpt.

## Round 1: what a signature is, by what it catches

`let1` is

```
(define-syntax let1
  (macro (_ (x @ bvar e @ expr) body @ expr) expr
    (bind x in body))
  (syntax-rules ((_ (y v) b) (let ((y v)) b))))
```

1. **A signature catches a wrong definition once, before any use.** The
   template `(let ((y b)) v)`: "`b` is placed in no scope of the
   pattern's binders, but its signature says it is in the scope of
   `y`". A signature with no `bind` over the right template: "`b` is
   placed in the scope of `y`, but its signature says it is in no scope
   of the pattern's binders". A template that binds nothing where the
   signature says `bind`: refused the same way. This is the thing to
   teach: checked once, like a procedure's body against its type.
2. **It catches a misshapen use in the user's words.** `(let1 5 …)`:
   "`5` is not a list as this part must be". `(let1 (5 5) …)`: "`5` is
   not a name that may be bound". A third operand: "`(7)` is more than
   this part may have".
3. **Scope errors in a use are the user's too.** `(let1 (n n) (* n 2))`:
   "unbound variable `n`", at the use.
4. **The shape is written twice, by position.** `(_ (x @ bvar e @ expr)
   body @ expr)` and then `(_ (y v) b)`; the two sets of names are
   unrelated, and the errors speak in the pattern's (`y`, `b`) about
   what the signature said of `x`, `body`. When they disagree in shape
   the message is "`(b)` is more than this part may have", which does
   not say that the pattern and the signature differ.
5. **Every one of these is a read error**, so the file stops there and
   says nothing of the rest.
6. **A macro's signature cannot be asked for.** `let1` alone is "unbound
   variable `let1`". A signature left out is inferred, and there is no
   way found to see what was inferred. Every other definition in the
   book prints `name : type ! effect`; `define-syntax` prints nothing.

## Round 2: what a signature does not say

7. **An `expr` has no type.** The signature says an operand is an
   expression and where its names are bound. Not what type it must
   have, nor what effect it may have. So a type error in a use is
   reported inside the template:

   ```
   (define-syntax my-or (syntax-rules ((_ a b) (let ((t a)) (if t t b)))))
   (let ((t 5)) (my-or #f t))
   ```

   "t.fx:1:58: the branches are a bool and a int / in the expansion of
   `my-or` at t.fx:2:14". The reader is shown the macro's insides. A
   procedure `(-> (bool bool) bool)` would have said "argument 2 is a
   int, where a bool is expected". (Mine: this is the centre of it. The
   signature is a type for syntax that knows about scope and nothing
   about the types and effects the whole rest of the language is
   about.)
8. **An operand that is dropped is never checked.** With `(first-of a
   b)` expanding to `a`: `(first-of 1 (+ 'a 1))` is `1`, and `(first-of
   1 nobody)` is `1`. An ill-typed expression and an unbound name,
   accepted, because nothing looked. So "a use that fits the signature
   is fine" is not true of types.
9. **Effects pass through unsaid.** `(dbl e)` as `(+ e e)` on an
   operand that bumps a cell bumps it twice; the use's effect is right
   (it is the expansion's), but nothing in `dbl` says its operand runs
   twice.
10. **Except that a written signature does count uses.** With `(macro
    (_ e @ expr) expr)` written, the same template is refused: "`e` is
    placed twice, and an expression in it may do something each time it
    runs: its signature says `(many …)` if it may". Left out, the
    signature is inferred and nothing is said. (Mine: this is a linear
    discipline on syntax, already in the language, and the one place a
    signature does speak of effects. It is the lead for the lollipop
    question in `TODO.md`: the default for an `expr` is "used once".)
11. **Whether an operand runs now, later or never is not said.** `(later
    e)` as `(lambda () e)` moves the operand's effect into a latent
    one, correctly, in the expansion's type. The signature says `expr`
    for it as for any other.

## Round 3: procedural macros

12. **An AST is a `datum`.** A transformer is `(subr (maxeff (read
    @globals) spin) (datum (subr pure (symbol) symbol) (subr spin
    (symbol symbol) bool)) datum)`. `datum` in, `datum` out. A
    transformer that returns `5`, or `(1 2 3)`, is accepted; the second
    fails at its use with "not a subroutine: int" and no word of the
    macro. So the type system the author wanted for "really interesting
    and strong statements about AST's" is not what a transformer is
    written against.
13. **A procedural macro's contract is tested at each use, not proved
    once.** With `let1`'s signature on a transformer that makes `(begin
    v b)`: `(let1 (n 5) (* 2 2))` is accepted, and only `(let1 (n 5) (*
    n 2))` is refused, "its expansion places `n` where its contract
    does not put it in `n`'s scope". Fixpt runs the transformer again on
    the use renamed and compares. So the lie is found by the first use
    that happens to show it. (Mine: this is `fixpt test` against `fixpt
    verify`, for scope. `syntax-rules` has the proof; a transformer has
    the test.)
14. **A transformer may `spin`**, and may read phase 1's globals, and
    nothing else: no cell written or read. So expansion is
    deterministic, and may not end; a limit catches the second.

## The sizes test: can FX-26 say "a term with n names in scope"?

The guess in `TODO.md`: names and scopes are the key, and the smallest
test is syntax with no names, indexed by how many variables are in
scope.

15. **A size is a kind.** `(define-type vec (dlambda ((n size)) (nlist
    int n)))` works, and `vec` unapplied is "a description function, of
    kind (=> (size) type)".
16. **`define-datatype` refuses the indexed term.** With `(lam (term (+
    n 1)))`: "`term` expands without end: a type family may mention
    itself only with the same descriptions".
17. **`define-generative` accepts it.**

    ```
    (define-generative (term (n size))
      (sumof (#:lit int)
             (#:lam (term (+ n 1)))
             (#:app (pairof (term n) (term n) acyclic)))
      #:seal fold #:unseal unfold)
    ```

    `fold : (poly ((n size)) (subr pure ((sumof … (#:lam (term (+ n 1)))
    …)) (term n)))`. A type that is new may mention itself at another
    size; one that is only an abbreviation may not. (The same holds at
    another type: `(nest (pairof a a acyclic))`.) This is chapter 11's
    "what does being new buy", a third time.

Not yet tried: building such a term and walking it (it needs a
procedure that calls itself at another size); a variable, which must be
a number less than `n`, and for which nothing obvious exists; whether a
size could be replaced by a list of names (`(nlist symbol n)`), which
would be scope itself and not its count.

## Where this points (mine, to be tested)

- What bothers may be that there are two type systems side by side.
  One, for values, has types, effects, regions, sizes, kinds, and a
  checker the whole book trusts. The other, for syntax, has `expr`,
  `bvar`, `bind`, `export`, `many`, `letrec-shape` and `union`: its own
  recursion, its own unions, its own binding form, its own linearity.
  Entries 4, 6, 7, 8 and 12 are all that seam.
- An embedding would make a signature a description of some kind
  `syntax`, a `syntax-rules` macro a procedure whose type the
  definition is checked against, and `(expr T E)` a syntax type that
  carries the type and effect of what it holds. Entry 17 says the
  scope index is within reach of the types that exist.
- Entry 10 says the usage count is already there, in the wrong system.
