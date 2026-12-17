# 7. The Take

> The fixer has a name and a cut. How do we keep the two together?
>
> ```scheme
> (product (name 'vera) (cut 200))
> ```

```text
#<product of 2> : (productof (#:name symbol) (#:cut int)) ! pure
```

In a *product*: several things side by side, each under a label.

> Its value is not much to look at.

Its type is. `(productof (#:name symbol) (#:cut int))`: under `name` a `symbol`, under `cut` an `int`. (FX-26 prints a label with `#:` in front, so that it is not mistaken for anything else.)

> How do we get the cut back out?
>
> ```scheme
> (extract (product (name 'vera) (cut 200)) cut)
> ```

```text
200 : int ! pure
```

With `extract`, and the label.

> And her alias?
>
> ```scheme
> (extract (product (name 'vera) (cut 200)) alias)
> ```

```text
fixpt: a (productof (#:name symbol) (#:cut int)) has no `alias`
```

She has none, and FX-26 knew that before running anything.

> That type will be tiresome to write out every time.
>
> ```scheme keep
> (define-type member (productof (name symbol) (cut int)))
> (define crew (listof member)
>   (list (product (name 'vera) (cut 200))
>         (product (name 'ozzie) (cut 200))
>         (product (name 'kim) (cut 100))))
> ```

```text
crew : (listof member acyclic) ! pure
```

`define-type` gives a type a name. From now on `member` means that product, and FX-26 will print `member` wherever it sees one.

> What does making a product take?

Nothing. And a product never changes: there is no `set` for it. Like an `acyclic` list, it is built once and that is that.

> What does the whole crew cost?
>
> ```scheme
> (define payroll (-> ((listof member)) int)
>   (letrec ((go (-> ((listof member)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ (extract (car xs) cut) (go (cdr xs)))))))
>     go))
> (payroll crew)
> ```

```text
payroll : (subr pure ((listof member acyclic)) int) ! pure
500 : int ! (read (globals crew payroll))
```

`500`. The same shape as ever: `null?`, something with the `car`, again on the `cdr`.

> Now the take itself. Some of it is cash, an amount. Some of it is gems, each of a kind. Is a piece of loot an `int` or a `symbol`?

It is one *or* the other, and we must be able to tell which.

> ```scheme
> (sum #:cash 500)
> (sum #:gem 'ruby)
> ```

```text
#<sum cash> : (sumof (#:cash int)) ! pure
#<sum gem> : (sumof (#:gem symbol)) ! pure
```

A *sum*: one thing, wearing a tag that says which kind of thing it is.

> A product is this *and* that. A sum is this *or* that.

Just so.

> Name the type of loot.
>
> ```scheme keep
> (define-type loot
>   (sumof (#:cash int)
>          (#:gem symbol)
>          (#:art (productof (title string) (price int)))))
> ```

A piece of loot is cash, with an `int`; or a gem, with a `symbol`; or a work of art, with a title and a price.

> `(sum #:cash 500)` was a `(sumof (#:cash int))`. Is that a `loot`?
>
> ```scheme
> (the loot (sum #:cash 500))
> ```

```text
#<sum cash> : loot ! pure
```

Yes. Something that is certainly cash will do wherever cash-or-gem-or-art is expected. Knowing more never hurts.

> What is a piece of loot worth?
>
> ```scheme keep
> (define worth (-> (loot) int)
>   (lambda (l)
>     (tagcase l
>       (#:cash n n)
>       (#:gem kind (if (eq? kind 'diamond) 5000 1000))
>       (#:art a (extract a price)))))
> ```

```text
worth : (subr pure (loot) int) ! pure
```

`tagcase` looks at the tag and takes the arm that matches. Each arm gives a name to what was under the tag: `n` is an `int`, `kind` is a `symbol`, `a` is the product.

> ```scheme
> (worth (sum #:cash 500))
> (worth (sum #:gem 'ruby))
> (worth (sum #:art (product (title "Nighthawks") (price 90000))))
> ```

```text
500 : int ! (read (globals worth))
1000 : int ! (read (globals worth))
90000 : int ! (read (globals worth))
```

Five hundred, a thousand, and a great deal.

> What if we forget the art?
>
> ```scheme
> (define worth (-> (loot) int)
>   (lambda (l)
>     (tagcase l
>       (#:cash n n)
>       (#:gem kind 1000))))
> ```

```text
fixpt: this `tagcase` has no arm for art
```

"This `tagcase` has no arm for art." We are not allowed to forget.

> And if, next month, loot may also be bonds?

Then we add `(#:bond …)` to `loot`, and FX-26 will walk us to every `tagcase` in the program that has not heard.

> What if we only care about one tag?
>
> ```scheme
> (define cash? (-> (loot) bool)
>   (lambda (l)
>     (tagcase l
>       (#:cash n #t)
>       (else other #f))))
> (cash? (sum #:gem 'ruby))
> ```

```text
cash? : (subr pure (loot) bool) ! pure
#f : bool ! (read (globals cash?))
```

An `else` arm takes all the rest. It is a way of forgetting on purpose.

> What is `(worth (sum #:bond 5))`?
>
> ```scheme
> (worth (sum #:bond 5))
> ```

```text
fixpt: argument 1 is a (sumof (#:bond int)), where a loot is expected
```

Nothing. A bond is not loot, yet.

### The Ninth Law

*Say every shape a thing may have.
Then every shape must be answered, and no other can arrive.*

> The gems come packed. A crate is a gem, or it is empty, or it is a box of two crates.
>
> ```scheme keep
> (define-datatype crate
>   (gem symbol)
>   (empty)
>   (box crate crate))
> ```

```text
gem : (subr pure (symbol) crate) ! pure
empty : (subr pure () crate) ! pure
box : (subr pure (crate crate) crate) ! pure
```

`define-datatype` is a sum of products, written short. It also makes a procedure for each tag, to build one: `gem`, `empty` and `box`.

> A crate has crates in it. The type mentions itself.

It does. A type may be recursive, just as a procedure may.

> ```scheme keep
> (define shipment crate
>   (box (gem 'ruby)
>        (box (empty)
>             (box (gem 'opal) (gem 'ruby)))))
> ```

```text
shipment : crate ! (read (globals box empty gem))
```

Crates in crates in crates.

> How many gems?
>
> ```scheme
> (define gems (-> (crate) int)
>   (letrec ((go (-> (crate) int)
>              (lambda (c)
>                (tagcase c
>                  (gem (kind) 1)
>                  (empty () 0)
>                  (box (left right) (+ (go left) (go right)))))))
>     go))
> (gems shipment)
> ```

```text
gems : (subr pure (crate) int) ! pure
3 : int ! (read (globals gems shipment))
```

Three. For a datatype, an arm names each thing under the tag, in order, inside parentheses.

> `go` calls itself twice. No `spin`?

No `spin`. `left` and `right` are parts of `c`, taken out by `tagcase`. A sum cannot be changed after it is made, so it cannot contain itself, so its parts run out.

> The Fourth Law said: show what gets smaller.

And taking something apart by its tags shows it.

> The procedure follows the type.

Look how closely. Three tags, three arms. Where the type says `crate` inside `crate`, the procedure calls itself. A recursive procedure is very often the shadow of a recursive type.

> Must a thing always wear a tag to be one of several kinds?
>
> ```scheme keep
> (define price (-> ((oneof int symbol)) int)
>   (lambda (x)
>     (if (int? x) x 1000)))
> ```

```text
price : (subr pure ((oneof int symbol)) int) ! pure
```

Not when the kinds can be told apart by looking. An `int` never looks like a `symbol`. `(oneof int symbol)` is one or the other, with no tag.

> ```scheme
> (price 500)
> (price 'ruby)
> ```

```text
500 : int ! (read (globals price))
1000 : int ! (read (globals price))
```

An `int` is worth itself. A `symbol` is a gem.

> Inside `price`, `x` is an `(oneof int symbol)`. But the `if` gives back `x` as if it were an `int`.

In that branch it *is* an `int`. We asked `(int? x)` and the answer was yes. FX-26 was listening.

> And without asking?
>
> ```scheme
> (define price (-> ((oneof int symbol)) int)
>   (lambda (x) (+ x 0)))
> ```

```text
fixpt: argument 1 is a (oneof int symbol), where a int is expected
```

Then it is still one or the other, and `+` wants an `int`.

> In chapter 1 we could not write an `if` with a symbol one way and a number the other.
>
> ```scheme
> (the (oneof int symbol) (if (< 2 3) 'early 9))
> (the (listof (oneof int symbol)) (list 500 'ruby 20))
> ```

```text
early : (oneof int symbol) ! pure
(500 ruby 20) : (listof (oneof int symbol) acyclic) ! pure
```

Now we can, by saying that either is expected.

> What is Kim's cut? What is the mole's?
>
> ```scheme keep
> (define cut-of (-> (symbol (listof member)) (oneof false int))
>   (letrec ((go (-> (symbol (listof member)) (oneof false int))
>              (lambda (who xs)
>                (cond ((null? xs) #f)
>                      ((eq? who (extract (car xs) name)) (extract (car xs) cut))
>                      (else (go who (cdr xs)))))))
>     go))
> ```

```text
cut-of : (subr pure (symbol (listof member acyclic)) (oneof false int)) ! pure
```

`false` is the type of `#f` and of nothing else. So `(oneof false int)` is "an `int`, or no answer".

> ```scheme
> (cut-of 'kim crew)
> (cut-of 'mole crew)
> ```

```text
100 : (oneof false int) ! (read (globals crew cut-of))
#f : (oneof false int) ! (read (globals crew cut-of))
```

`100`, and no answer.

> In chapter 2, `second` of a short list checked and then failed. This is different.

Very. Here the type itself says there may be no answer, and nobody may use the answer as a number until they have asked.

> ```scheme
> (+ 50 (cut-of 'kim crew))
> ```

```text
fixpt: argument 2 is a (oneof false int), where a int is expected
```

Refused.

> ```scheme
> (let ((c (cut-of 'kim crew)))
>   (if (int? c) (+ 50 c) 0))
> ```

```text
150 : int ! (read (globals crew cut-of))
```

Asked, and answered.

> One last shape. A plan is a step, or it is a list of plans.
>
> ```scheme keep
> (define-type plan (oneof symbol (listof plan)))
> (define job plan
>   (list 'case-the-bank
>         (list 'cut-power 'crack-safe)
>         (list (list 'grab))
>         'drive))
> ```

```text
job : plan ! pure
```

No tags and no `define-datatype`: a symbol, or a list, and a list of what? Of plans.

> How many steps?
>
> ```scheme
> (define steps (-> (plan) int)
>   (letrec ((go (-> (plan) int)
>              (lambda (p)
>                (if (symbol? p)
>                    1
>                    (if (null? p)
>                        0
>                        (+ (go (car p)) (go (cdr p))))))))
>     go))
> (steps job)
> ```

```text
steps : (subr pure (plan) int) ! pure
5 : int ! (read (globals job steps))
```

Five.

> `(go (cdr p))`? But `go` takes a plan, and `(cdr p)` is a list of plans.

A list of plans *is* a plan. Read the type again.

> And no `spin`.

The lists in a plan are `acyclic`. `car` and `cdr` are parts. It ends.

> Everything in this chapter was built once and never changed. Everything in chapter 4 changed. Is there anything in between?

There is ice. Things that change for a while, and then never again.
