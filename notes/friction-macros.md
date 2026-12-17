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

## Round 4: scope as a type, today

18. **The size-indexed term checks scope.** With entry 17's `term`, a
    `(term 0)` under a `#:lam` is refused: "a (term 1) is expected
    here, and this is a (term 0)". A walk that calls itself at `(+ n
    1)` is accepted (a `letrec` at a `poly` type, `proj`ed).
19. **But the walk must say `spin`** (not so: see entry 29). "it may not end: nothing smaller,
    or related, is passed by the call of `go` in `go`". The termination
    check does not see that what `unfold` gives is part of what it was
    given. Every walk of a generative recursive type pays this, and the
    book has taught that `spin` is to be earned out.
20. **A count is not enough for a variable.** Nothing was found for "a
    number less than `n`" as a type, so the size-indexed term has no
    variables. Dropped for the next.
21. **Index the term by the type of its variables instead** (Bird and
    Paterson's nested datatype; mine to try, not from Fixpt's docs):

    ```
    (define-type (more (v type)) (sumof (#:here unit) (#:there v)))
    (define-generative (term (v type))
      (sumof (#:var v)
             (#:lit int)
             (#:lam (term (more v)))
             (#:app (pairof (term v) (term v) acyclic)))
      #:seal fold #:unseal unfold)
    (define-type none (sumof))
    ```

    Accepted. `(sumof)` is a type with no values, so `(term none)` is a
    closed term. The identity and the constant function are `(term
    none)`s. A variable that points past its binders: "a none is
    expected here, and this is a (sumof (#:here unit))". A free `5` as
    a variable: "a none is expected here, and this is a int". An open
    term over names is a `(term symbol)`. Here the scope is a type, and
    an unbound variable is a type error in the checker the book has
    used since chapter 1.
22. **`let1` as a procedure, its signature as its type.**

    ```
    (define* let1
      (poly ((v type))
        (subr (alloc acyclic) ((term v) (term (more v))) (term v)))
      (plambda ((v type))
        (lambda (init body)
          (fold (sum #:app (cons (fold (sum #:lam body)) init))))))
    ```

    Accepted. `(bind x in body)` is `body : (term (more v))`. The wrong
    template, `init` under the `#:lam` and `body` outside it: "a (term
    (sumof (#:here unit) (#:there v))) is expected here, and this is a
    (term v)". That is entry 1's check, made by the type checker, once,
    at the definition, with no second language. And `poly ((v type))`
    is the hygiene: the body is checked for every `v`, so it can name
    no variable it was not handed.
23. **Renaming and weakening can be written**: `rename`, a map over the
    variables that goes under a `#:lam` at `(more a)` and `(more b)`,
    and `weaken : (term v)` to `(term (more v))` from it. A template
    that puts an operand under a binder of its own must `weaken` it, or
    it does not check: capture is a type error. Both say `spin`, by
    entry 19, and `(alloc acyclic)`.
24. **None of this is connected to `define-syntax`.** A real macro's
    operands are `datum`s (entry 12). There is no way from a use's
    syntax to a `(term v)` and back, so entry 22 is a model of a macro
    and not one.

What this model does not have, and a real one needs: types and effects
of the object terms (a `(term v)` is untyped; `(expr T E)` wants a term
indexed by its type too, which is a GADT, and Fixpt's lemmas may or may
not reach); binders that carry names for the reader; many binders at
once and `letrec` (a rib, `(more v)` generalised to a product of
names); definitions.

## Round 5: does it generalize? Three tests

Asked by the author: "how confident are you that this generalizes?"
The three places it was most likely to break. The programs are in
`notes/macros-model/` (`FIXPT=… python3 r.py h.py`, and `i.py`). `more`
is generative from here on, which keeps the messages short.

25. **`let*`, a telescope of any length: works.** A `(tele v w)` is a
    list of clauses that starts in scope `v` and ends in scope `w`: each
    clause holds an init in the scope so far and the rest in one more.
    `my-let*` takes a `(tele v w)` and a body `(term w)` and gives a
    `(term v)`, walking the clauses at `(more v)`. `(let* ((x 5) (y x))
    y)` is built and expands to a `(term none)`. A first init that
    names `x`, and a body one scope short, are refused by the checker.
    FX-26 has no GADTs, so the end of the telescope cannot say "here
    `w` is `v`"; it holds the coercion instead, a `(subr pure ((term
    w)) (term v))`, which the constructor `end` fills with the
    identity. That is honest only while nothing else may build an
    `#:end`: it wants the seal kept in a module.
26. **A parallel `let` of any number of clauses: works.** A `(rib o v
    w)` is the same with every init in the outer scope `o`. `(let ((x
    5) (y 5)) y)` expands to a `(term none)`; `(let ((x 5) (y x)) y)`
    is refused: "argument 2 is a (rib none …), where a (rib (more none)
    …) is expected". So the number of binders need not be in a size:
    the clause list carries its own scope from end to end. (Fixpt's
    `(bind (x ...) in body)` and `export*`, as types.)
27. **A term that knows its own type: works for building.** `(code v
    t)` is a `(term v)` made new, `t` a phantom, with constructors `lit
    : (code v int)`, `if-code : (code v bool) (code v t) (code v t)` to
    `(code v t)`, `app`, and `lam`, which hands its body-builder the
    bound variable as a `(code (more v) a)`, so a variable's type comes
    from its binder. `(if-code (lit 0) …)`: "a (code none bool) is
    expected here, and this is a (code none int)". And `my-or` as a
    procedure of type `(code v bool) (code v bool)` to `(code v bool)`,
    used with a number: the same message, at the use, about the
    operand. That is entry 7 answered: the error is the user's, in the
    user's terms.
28. **What 27 cannot do.** It is sound by abstraction, not by the
    checker: inside the constructors the term is untyped and `trust`
    is believed. A procedure that takes a `(code v t)` *apart* learns
    nothing of `t` from the tag it finds; that is the GADT refinement
    Fixpt's `docs/research/gadts.md` proposes and has not built. For a
    macro this matters less than it sounds: a template builds, and
    passes operands through whole. Not tried: an effect beside the
    type, `(code v t e)`; I expect it goes the same way.

Confidence after these (mine): scope, for binding forms of fixed or
repeated shape, generalizes, on the checker as it is. Types of object
terms generalize for macros that build and do not inspect. Still
untested: `letrec` (the rib in scope of its own inits; it should be `o`
= `w`), definitions, an operand dropped or placed twice (entries 8 to
10: the model checks a dropped operand, since it is a value with a
type, and says nothing yet of twice), macros that compare names.

## Round 6: the `spin` was mine

The author: "the more you can get rid of that `spin`, the better."

29. **No walk in the model needs `spin`.** Entry 19 was wrong about the
    cause. Fixpt's document says "size-change sees the conversions as
    the identity", and it does. What it did not follow was how the
    model kept an application's two parts: a frozen pair, `(pairof
    (term v) (term v) acyclic)`, taken apart with `car` and `cdr` of the
    `tagcase` arm's value. Kept as `(tupleof (term v) (term v))` with
    the arm naming the fields, `(#:app (f a) …)`, or as a `productof`
    with `extract`, the same walk is `pure`. With that one change
    `lams`, `rename`, `weaken`, `my-let*`, `nest`, `apply-all` and
    `my-let` all check with no `spin` and no `(alloc acyclic)`: every
    macro in the model is a `pure` procedure that the checker has shown
    ends. The programs in `notes/macros-model/` are the `pure` ones.
30. **So expansion in the model always ends, and the type says so.**
    Fixpt's own transformers may `spin` (entry 14) and are stopped by a
    limit. A macro that is a `pure` procedure over terms needs no limit.
31. **A smaller thing for Fixpt, found on the way.** A regular
    generative tree with `(#:node (pairof tree tree acyclic))`, walked
    by `(go (car p))` and `(go (cdr p))` of the arm's value `p`, is
    refused as `pure`: "nothing smaller, or related, is passed by the
    call of `go` in `go`". The same with `tupleof` or `productof` is
    accepted. The document lists "the `car` or `cdr` of a pair at an
    `acyclic` region" among the parts; it seems not to hold for a pair
    that is itself a part reached through an unseal. Fixpt's own
    `docs/research/examples/gadts/nest-polyrec.fx` says `spin` on a
    walk that may not need it.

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
- Round 4 says more than was hoped: the embedding of *scope* needs
  nothing new. A generative type indexed by the type of its variables,
  `poly` over that type, and the ordinary checker give what `bind`
  gives. What FX-27 would have to add is the bridge (entry 24): a
  transformer written against such a type, and the reader's syntax
  turned into it and back. Round 5 then gave the object term its own type, for building;
  round 6 took the `spin` away.
