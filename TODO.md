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

## Chapters to write

### "The Fine Print": contracts and specifications

A new chapter after `par` and before the laws (the laws page becomes
12, and the pagers, `index.html` and the README's table follow). The
author: contracts and specifications are "near and dear to my heart".

What was tried, against Fixpt `1ecf96b`, 2026-12-17, with one small file
run three ways (no SMT solver in the container):

```
(define bad (-> ((x : int)) int (ensures r (<= 0 r)))
  (lambda (x) (if (< x 0) x (- 0 x))))
(define good (-> ((x : int)) int (ensures r (<= 0 r)))
  (lambda (x) (if (< x 0) (- 0 x) x)))
(define share (-> ((loot : int) (n : int)) int (requires (< 0 n)))
  (lambda (loot n) (quotient loot n)))
(good -5)
(bad 5)
(share 500 0)
```

- **A type can carry a contract.** `(ensures r (<= 0 r))` and
  `(requires (< 0 n))` check, and Fixpt prints them back in the type.
- **`fixpt eval` carries the contract and does not enforce it.** `(bad 5)`
  gave `-5`; `(share 500 0)` failed only with "division by zero".
- **`fixpt test` finds counterexamples by running.** "bad: 2 inputs, 2
  taken; a counterexample: its ensures does not hold, for x = 1: the
  result is -1"; "good: 100 inputs, 100 taken; no counterexample"; and
  "(share 500 0): a counterexample: the requires of share does not hold".
- **`fixpt verify` proves.** "`good`: verified (8 obligations proved)";
  "`bad`: not verified", naming the two branches; the top-level
  `(share 500 0)` not proved, "the callee's requires". Without z3 (or
  `FIXPT_SMT`) what the built-in prover cannot settle is "not proved",
  neither proved nor shown false; the chapter must say which it shows.

The thread to pull: a proposition may call a procedure only if it is
`pure`, and `pure` asks that it end. So the specification language
rests on chapters 1 and 3: a procedure that may look, write or spin
cannot stand as a function in a contract. This is the strongest answer
to "why work so hard for `pure` without `spin`".

The order of the chapter:

1. A promise the type cannot yet make: the wrong absolute value, `int`
   to `int`, accepted.
2. `ensures` and `requires`; `eval` carries them and does not check.
3. `fixpt test`: a counterexample found by running.
4. `fixpt verify`: a proof, and a proof that fails.
5. `assert` and `assume` inside a body (a *harness*: a procedure of
   `unit` result that asserts what it tests).
6. Procedures inside propositions (*logic functions*, e.g. `sorted?`),
   and why they must be pure and end. Fixpt's doc has `insert` keeping a
   list sorted, and a "not inductive" report worth showing.
7. (Tabled with predicate types, below: what a test proves.)

Needed first: `tools/check.py` runs only `fixpt eval`. A frame must be
able to say it is run with `test`, or `verify NAME …` (say
`<pre class="fx" data-cmd="verify good">`), its output compared whole,
and the type-first rewriting left off for it.

### Description functions: `dlambda` and the kind `(=> (k …) k)`

Before modules (the author, 2026-12-17: "maybe that's more important
than modules ... or maybe do dlambda first"). It finishes what chapter 6
began: a type is a description, an effect is one, and so is a function
from descriptions to descriptions; its kind is `(=> (type) type)` and
the like. It needs nothing from modules, and modules need it. Either
the end of chapter 6 or a short chapter of its own straight after.

Tried against Fixpt `1ecf96b`, all accepted:

```
(define-type rw (dlambda ((r region)) (maxeff (read r) (write r))))
(define bump! (poly ((r region)) (subr (rw r) ((ref int r)) unit))
  (lambda (c) (set c (+ 1 (get c)))))
(define-type pair-of (dlambda ((a type)) (productof (#:left a) (#:right a))))
(define twins (pair-of symbol) (product (#:left 'ada) (#:right 'bea)))
(define-type (box-of (a type)) (productof (#:it a)))
(define first-of (poly ((f (=> (type) type)) (a type)) (-> ((-> ((f a)) a) (f a)) a))
  (lambda (open x) (open x)))
((proj first-of (dlambda ((a type)) (listof a)) symbol)
 (lambda ((xs (listof symbol))) (car xs)) (list 'ada 'bea))
```

- `bump!` prints with `(rw r)` worked out: `(subr (maxeff (read r)
  (write r)) …)`. An *effect family*: a function from a region to an
  effect. `twins` prints as the product: a `dlambda` applied reduces.
- `first-of` keeps `(f a)` in its type, and `proj` must be given `f`:
  Fixpt infers a function only against a generative type, never a
  transparent one (its doc's "Inferred first-order only").
- `(pair-of pure)` is refused: "`pure` is not a type". Kinds are checked.
- `listof` itself is `(=> (type region) type)`, by the doc.
- The doc says a type that recurs through applications alone is refused
  (`(define-type (fix (f (=> (type) type))) (f (fix f)))`); defined
  alone it printed nothing and no error here, so where it is refused is
  to be found before the book says so. It is the `self` of chapter 7 one
  level up, and worth a frame if it can be shown.
- The bridge to modules is the doc's table, "Abstract, generative,
  parametric: three things, not one": `dlambda` is parametric and hides
  nothing.

### Modules: a type nobody outside can see into

Raised by the author, 2026-12-17 ("macros. And modules. Maybe together
or maybe separately"). Tried against Fixpt `1ecf96b`, from the example
in its `docs/fx26.md`:

```
(define counter
  (module
    (define-generative t int #:seal up-t #:unseal down-t)
    (define zero t (up-t 0))
    (define inc (subr pure (t) t) (lambda (c) (up-t (+ (down-t c) 1))))
    (define value (subr pure (t) int) (lambda (c) (down-t c)))))
(with counter (value (inc zero)))
(with counter (+ zero 1))
```

- `counter : (moduleof (abs t type) (val zero t) (val inc (subr pure (t)
  t)) (val value (subr pure (t) int)))`: a module is a value, and its
  type lists what it gives, `t` as abstract.
- `(with counter (value (inc zero)))` is `1`.
- `(with counter (+ zero 1))` is refused: "argument 1 is a counter..t,
  where a int is expected". Outside, `t` is not `int`.

The ideas, and where they meet what the book has:
- `define-generative`: a new type, with its two conversions kept inside.
  Fixpt's doc keeps abstract, generative and parametric apart as three
  things ("Higher kinds", "Generative types"); the chapter should too.
- `counter..t`, a type named by the module it came from, and the rule
  that nothing may leave `m`'s scope mentioning `m..t`. This is chapter
  5's masking rule again, for a type instead of a region.
- `(abs stack (=> (type) type))`: an abstract type constructor, which
  is where higher kinds earn their place (chapter 6 stops at `type`,
  `effect`, `region`).
- Not tried: `define-effect` in a module, modules as parameters
  (dependent module types), `load-module` and files.

### Macros: a signature is a type for syntax

Separate from modules, and after them. Tried against the same Fixpt:

```
(define-syntax let1
  (macro (_ (x @ bvar e @ expr) body @ expr) expr
    (bind x in body))
  (syntax-rules ((_ (y v) b) (let ((y v)) b))))
(let1 (n 5) (* n 2))
```

- Accepted. A macro has a *signature*: the shape of a use's operands
  (`bvar`, `expr`) and which names are in scope where (`(bind x in
  body)`).
- A template that breaks its signature, `(let ((y b)) v)` for the same
  one, is refused where the macro is defined: "`b` is placed in no scope
  of the pattern's binders, but its signature says it is in the scope of
  `y`". (It is a read error, so nothing else in the file runs: such a
  frame stands alone.)
- A simple macro may leave the signature out, and it is inferred:
  `(define-syntax unless2 (syntax-rules ((_ c a b) (if c b a))))` works.

The author's aim for this chapter, 2026-12-17: a big motive for FX-26
was a type system expressive enough "to make really interesting and
strong statements about AST's as part of macro processing", which he
felt would lend itself to this kind of book. And: "the current macro API
in FX26 still feels clunky to me. I don't know what bothers me about it
... by working through tiny examples, we will tease out the essence and
then be able to use that to give feedback about what needs to change in
the API for FX-27 and beyond."

So this chapter is written differently from the others: as an
investigation, one tiny macro at a time, keeping a *friction log*
beside it (what had to be said twice, what could not be said, what the
message was when it went wrong). The log becomes a file in Fixpt's
`docs/requests/` when it has a shape. Write the log before the prose.

First impressions to test, from three macros only (mine, not his):
- The shape of a use is written twice: once in the signature, `(_ (x @
  bvar e @ expr) body @ expr)`, and again in the `syntax-rules` pattern,
  `(_ (y v) b)`, with other names, matched by position.
- There are several small languages in one definition: the signature
  with `@`, the `bind … in …` clauses, `syntax-rules`, and
  `letrec-shape`/`union` for recursive shapes.
- The language of shapes is not the language of types. The book will
  have taught `oneof`, `define-datatype`, recursive types, `allof` and
  sizes as how to say what data is; a macro's signature says what
  syntax is with a separate vocabulary. If the aim is strong statements
  about ASTs in the type system, this may be the thing that bothers.
- A wrong template is a read error, so the whole file is refused and
  nothing else in it is reported.

The author on these, 2026-12-17: good points, keep them in mind; and
"maybe you will see ways to extend or leverage the type system to make a
more immediate embedding of the macro shape system apparent." So as the
examples are worked, look each time for the type that would say what the
shape says (a datatype for the operands, a description function for a
shape with parameters, something region-like for which names are in
scope where), and log where one fits and where nothing yet does.

His guess, same day: "the treatment of names and scopes are going to be
key to unlocking the whole thing. It might need some more serious
dependent type magic." Why that is likely (mine): `(bind x in body)`
makes the description of one operand depend on another operand, the
binder. FX-26 already indexes a type by something bound earlier in
three ways, each a place to start: a size (`(nlist T n)`), a region
variable, and a module path (`m..t`, and dependent module types). The
smallest test: syntax with no names, an expression indexed by how many
variables are in scope (a size), a binder being one more. If sizes can
index a user's datatype, that is well-scoped syntax today; if not, that
is the first entry in the log.

The idea to pull: the definition is checked once against its signature,
and then every use is trusted, as a procedure's body is checked once
against its type. The book has said that of types, effects and `spin`;
this says it of scope. Not tried: macros that make definitions,
procedural macros, `import-with-syntax`, a module's shape (`modnames`),
which is where macros and modules meet.

### Tabled: what a test proves (predicate types)

`(bool (then P …) (else Q …))`, Typed Racket's latent propositions; see
the first entry under "Coverage" below. Tabled by the author,
2026-12-17: a user's own `lambda` cannot yet be given such a type (only
the standard predicates have one; Fixpt's `TODO.md` §54), so the reader
could not write what the chapter showed. Take it up when Fixpt checks a
`lambda` against one. Fixpt's doc says such a type is an `ensures` too,
so it belongs at the end of "The Fine Print" when it comes.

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

## Leads: what would motivate lollipop arrows and separation logic

Asked by the author, 2026-12-17. Leads from one day with the language,
not a case. Lollipop arrows are not expected in FX before 2027.

For lollipop arrows (a thing used once, or a state given up):

- **The vault door**, in chapter 7. `flip` turns an open door into a
  shut one in the type, but the old open door is still usable, and
  `(walk-in ours)` after `(flip ours)` is accepted. The clearest case,
  and already a frame.
- **I-cells.** One is filled once; filling one twice checks, and fails
  only when run (tried). A write capability that is consumed would make
  it a type error.
- **Continuations.** Fixpt's doc has one-shot continuations, and decides
  when `cwcc` needs no `spin` by a syntactic rule about where the
  continuation is called. "At most once" is what an affine arrow says.
- **Freezing and regions that end.** `letfreeze` and `letregion` change
  what may be done with data only at the edge of a lexical block; a
  token handed over could do it at any point.

For separation logic (disjointness finer than a region):

- **`par` refused on cells that do not overlap.** Tried:

  ```
  (define a (ref int @vault) (new 0))
  (define b (ref int @vault) (new 0))
  (par ((x (set a 1)) (y (set b 2))) (+ (get a) (get b)))
  ```

  "`par`'s branches interfere: one has (write @vault) and another (write
  @vault)". The region is the only unit of apartness, so the programmer
  must split regions to say two cells are apart. The one example to
  carry the argument: three lines, a real refusal, and the programmer
  plainly right.
- **Narrowing lost the same way.** By the doc, a fact about `(car x)`
  lasts until any write to the region it reads through, an unrelated
  cell's included. (Not tried.)
- **Contracts stop at state.** Specifications speak of integers,
  booleans, pure functions and finite lists; nothing can be promised of
  what a cell holds afterwards, or of what was left alone. That is the
  frame rule's work.

Against, or to settle first:

- Regions and effects are already a coarse separation, and masking is a
  small frame rule. Much of what the two would buy is had today at a
  region's grain.
- Linearity must settle with `cwcc`: a continuation resumed twice
  duplicates what it holds. The effects already say who may jump where,
  which may help, but it is a design problem.

For the book: the door frame could point forward; the two-cell `par`
would fit chapter 10, as the place where regions are too coarse.

**And for macro shapes, names and scopes** (the author, same day: "I had
some vague dream that the * separator might unlock scoping rules"). Not
dismissed; three connections to test in the macros investigation, all
reasoning and none tried:

- **Hygiene is a separation.** The names a template brings and the names
  a use brings must not meet. `A * B` read as "A and B hold of disjoint
  sets of names" says that; freshness of a name for a piece of syntax is
  the same statement with one name. The frame rule would then read:
  expanding a macro leaves alone every name it does not mention.
- **Binding is the wand.** "`body`, given one more name that is fresh" is
  what `x -* body` says. `(bind x in body)` may be that.
- **FX-26 already has a coarse version.** Take a name as a region: a
  piece of syntax's free names are an effect on it, a binder is
  `letregion` (the name may not escape, which is masking), and capture
  is two parts interfering, as `par`'s branches do. Whether scope can be
  said with the effect system as it stands is the first thing to try.
- **Lollipop is there already, unnamed.** Fixpt's doc says a macro
  definition is checked for "an expression placed once": a template is
  linear in its expression operands. That is a lollipop from operands to
  an expression, enforced by a special rule.

What the literature has (a search by a delegated agent, 2026-12-17, at
the author's asking; it could read search results and snippets only, no
full texts, so each item is to be checked before it is relied on):

- **Partly established.** On nominal sets the *separated product*
  `X * Y`, pairs with disjoint supports, is a second monoidal closed
  structure; its closure is written with the magic wand, a notation
  taken from BI; and name abstraction is right adjoint to the separated
  product with a name. Andrew Pitts, *Nominal Sets: Names and Symmetry
  in Computer Science* (Cambridge, 2013), and his talk slides "Semantics
  of Local Names", which sketch bunched contexts with fresh-name
  extension. So `*`, the wand and binding are connected, by Pitts.
- **The caveat.** Moerman and Rot, "Separation and Renaming in Nominal
  Sets" (CSL 2020): name abstraction and the wand coincide only under
  strong assumptions; in general they differ. Also Bayeh, Fu and
  Selinger, "The Category of Nominal Sets is Locally Monoidal Closed"
  (arXiv), on the wand there.
- **Not found: a bunched logic over names used for scope**, and nothing
  applying `*` to macro hygiene or well-scoped syntax. The nearest are a
  separation logic over nominal sets for probability (Li, Aytac,
  Johnson-Freyd, Ahmed and Holtzen, LICS 2024; its names are random
  variables, not binders) and hygiene defined by nominal renaming
  without `*` (Adams, 2015, as cited by Racket's scope-sets page). So
  the author's idea has no direct precedent that was found.
- The agent's own inference, not cited: disjoint supports is less than
  hygiene needs, which also has ordered scopes, shadowing and binding
  positions.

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
