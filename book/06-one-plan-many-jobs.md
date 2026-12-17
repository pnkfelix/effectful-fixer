# 6. One Plan, Many Jobs

> The usual suspects.
>
> ```scheme keep
> (define crew (listof symbol) (list 'driver 'fixer 'lookout))
> (define cuts (listof int) (list 200 200 100))
> (define stash (ref int @vault) (new 0))
> (define till (ref int @till) (new 20))
> ```

```text
crew : (listof symbol acyclic) ! pure
cuts : (listof int acyclic) ! pure
stash : (ref int @vault) ! (alloc @vault)
till : (ref int @till) ! (alloc @till)
```

A crew, their cuts, a cell in the vault and a cell in the till.

> Who is first in the crew? What is the first cut?

`(car crew)` and `(car cuts)`.

> Write a procedure `first` that answers both.

For the crew it would be a `(-> ((listof symbol)) symbol)`. For the cuts, a `(-> ((listof int)) int)`. The body is `(lambda (xs) (car xs))` both times.

> Two types, one body. Must we write it twice?
>
> ```scheme keep
> (define first (poly ((t type)) (-> ((listof t)) t))
>   (lambda (xs) (car xs)))
> ```

```text
first : (poly ((t type)) (subr pure ((listof t acyclic)) t)) ! pure
```

No. `(poly ((t type)) …)` says: for any type at all, call it `t`, here is a procedure from lists of `t` to `t`.

> What is `(first crew)`? And `(first cuts)`?
>
> ```scheme
> (first crew)
> (first cuts)
> ```

```text
driver : symbol ! (read (globals crew first))
200 : int ! (read (globals cuts first))
```

The `driver`, a `symbol`; and `200`, an `int`.

> Who chose `t`?

Whoever called. Given a `(listof symbol acyclic)`, `t` can only be `symbol`. FX-26 worked it out from what it was handed.

> Can we choose `t` ourselves?
>
> ```scheme
> (proj first int)
> ((proj first int) cuts)
> ```

```text
#<native-closure 2 fields 0 bytes> : (subr pure ((listof int acyclic)) int) ! (read (globals first))
200 : int ! (read (globals cuts first))
```

With `proj`. `(proj first int)` is `first` with `t` settled as `int`: an ordinary `(subr pure ((listof int acyclic)) int)`.

> And if we settle it wrongly?
>
> ```scheme
> ((proj first symbol) cuts)
> ```

```text
fixpt: argument 1 is a (listof int acyclic), where a (listof symbol acyclic) is expected
```

Then it is an ordinary mistake, found in the ordinary place.

> Inside `first`, what may the body do with a `t`?

Pass it along. That is all. The body knows nothing about `t`: it cannot add one to it, or compare it with `'fixer`. One body must do for every type there is.

> Count any list.
>
> ```scheme keep
> (define count (poly ((t type)) (-> ((listof t)) int))
>   (letrec ((go (-> ((listof t)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ 1 (go (cdr xs)))))))
>     go))
> ```

```text
count : (poly ((t type)) (subr pure ((listof t acyclic)) int)) ! pure
```

The same `count` as in chapter 3, with `t` where `symbol` was. And still pure: the list is still `acyclic`, whatever is in it.

> ```scheme
> (count crew)
> (count cuts)
> (count (list crew crew))
> ```

```text
3 : int ! (read (globals count crew))
3 : int ! (read (globals count cuts))
2 : int ! (read (globals count crew))
```

Three symbols, three `int`s, two lists of symbols.

> Here is a procedure that takes a procedure.
>
> ```scheme keep
> (define twice (poly ((t type)) (-> ((-> (t) t) t) t))
>   (lambda (f x) (f (f x))))
> ```

```text
twice : (poly ((t type)) (subr pure ((subr pure (t) t) t) t)) ! pure
```

It takes an `f` from `t` to `t`, and an `x` that is a `t`, and does `f` to `x` twice.

> What is `(twice (lambda ((n int)) (* n 2)) 100)`?
>
> ```scheme
> (twice (lambda ((n int)) (* n 2)) 100)
> (twice (lambda ((xs (listof symbol))) (cdr xs)) crew)
> ```

```text
400 : int ! (read (globals twice))
(lookout) : (listof symbol acyclic) ! (read (globals crew twice))
```

`400`. And twice the `cdr` of the crew is `(lookout)`.

> Now let us double the number and, on the way, leave it in the stash.
>
> ```scheme
> (twice (lambda ((n int)) (begin (set stash n) (* n 2))) 100)
> ```

```text
fixpt: argument 1 is a (subr (maxeff (write @vault) (read (globals stash))) (int) int), where a (subr pure (int) int) is expected
```

Refused. `twice` asked for an `f` that is pure when called. This one writes the vault.

> Whose fault is that?

Ours, when we wrote `twice`. We said `(-> (t) t)`, which says more than we meant. `twice` does not *care* what `f` does. It only cares that `f` is done twice.

> Can we say "whatever `f` does"?
>
> ```scheme keep
> (define twice (poly ((t type) (e effect)) (subr e ((subr e (t) t) t) t))
>   (lambda (f x) (f (f x))))
> ```

```text
; `twice` redefined
twice : (poly ((t type) (e effect)) (subr e ((subr e (t) t) t) t)) ! pure
```

For any type `t` and any *effect* `e`: given an `f` that takes `e` when called, `twice` takes `e` when called.

> ```scheme
> (twice (lambda ((n int)) (* n 2)) 100)
> (twice (lambda ((n int)) (begin (set stash n) (* n 2))) 100)
> ```

```text
400 : int ! (read (globals twice))
400 : int ! (maxeff (write @vault) (read (globals stash twice)))
```

`400` both times. Look at what each took.

> The first took only its look at `twice`. The second took `(write @vault)` as well.

One `twice`. With a pure guest it is pure. With a guest that writes the vault, it writes the vault. It is exactly as well behaved as what it is given.

> What kind of thing is `e`?

An effect. `t` stands for a type and `e` for an effect, and the word after each says which: `type`, `effect`. Those words are called *kinds*.

> A procedure for the crew: do `f` to every member of a list, and make a list of the answers.
>
> ```scheme keep
> (define each (poly ((a type) (b type) (e effect))
>                (subr e ((subr e (a) b) (listof a)) (listof b)))
>   (letrec ((go (subr e ((subr e (a) b) (listof a)) (listof b))
>              (lambda (f xs)
>                (if (null? xs)
>                    nil
>                    (cons (f (car xs)) (go f (cdr xs)))))))
>     go))
> ```

```text
each : (poly ((a type) (b type) (e effect)) (subr e ((subr e (a) b) (listof a acyclic)) (listof b acyclic))) ! pure
```

Two types this time, because `f` may turn an `a` into something else, a `b`.

> ```scheme
> (each (lambda ((n int)) (quotient n 2)) cuts)
> (each (lambda ((who symbol)) (eq? who 'fixer)) crew)
> ```

```text
(100 100 50) : (listof int acyclic) ! (read (globals cuts each))
(#f #t #f) : (listof bool acyclic) ! (read (globals crew each))
```

Half of each cut; and, for each member, whether they are the fixer.

> Is `each` pure?

Ask rather: was the guest pure? Both of those were, so both calls were.

> ```scheme
> (each (lambda ((n int)) (begin (set stash (+ (get stash) n)) (get stash))) cuts)
> ```

```text
(200 400 500) : (listof int acyclic) ! (maxeff (read @vault) (write @vault) (read (globals cuts each stash)))
```

A running total, kept in the stash, and the call says so: it reads and writes `@vault`.

> Does `each` end?

`(cdr xs)`. It ends if `f` does, every time `f` is called. And if `f` may spin, then `e` has `spin` in it, and so does the call.

> Now the cells. Add one to the stash.
>
> ```scheme no-run
> (define bump-stash! (subr (maxeff (read @vault) (write @vault)) ((ref int @vault)) unit)
>   (lambda (c) (set c (+ 1 (get c)))))
> ```

That will do for any cell at `@vault`. It will not take the till.

> Why not?

The till is a `(ref int @till)`. A region is part of a cell's type, and `@till` is not `@vault`.

> But the body does not care where the cell is.

Then let the caller choose that, too.

> ```scheme keep
> (define bump! (poly ((r region))
>                 (subr (maxeff (read r) (write r)) ((ref int r)) unit))
>   (lambda (c) (set c (+ 1 (get c)))))
> ```

```text
bump! : (poly ((r region)) (subr (maxeff (read r) (write r)) ((ref int r)) unit)) ! pure
```

For any *region* `r`: given a cell at `r`, it reads and writes `r`. A third kind.

> ```scheme
> (bump! stash)
> (bump! till)
> ```

```text
#u : unit ! (maxeff (read @vault) (write @vault) (read (globals bump! stash)))
#u : unit ! (maxeff (read @till) (write @till) (read (globals bump! till)))
```

The first call reads and writes `@vault`. The second, `@till`. Each says exactly where it went.

> What are `get` and `new`, really?
>
> ```scheme
> get
> new
> ```

```text
#<native-closure 2 fields 0 bytes> : (poly ((r region)) (poly ((t type)) (subr (read r) ((ref t r)) t))) ! pure
#<native-closure 2 fields 0 bytes> : (poly ((r region)) (poly ((t type)) (subr (alloc r) (t) (ref t r)))) ! pure
```

They were `poly` all along. `get` is: for any region `r` and any type `t`, a procedure that reads `r`, takes a `(ref t r)` and gives a `t`. There is nothing special about them. They are procedures with types, like ours.

> In chapter 4, every meter was at `@m`, and the types could not tell `tick` from `tock`.
>
> ```scheme keep
> (define make-meter
>   (poly ((r region))
>     (subr (alloc r) () (subr (maxeff (read r) (write r)) () int)))
>   (lambda ()
>     (let ((c (the (ref int r) (new 0))))
>       (lambda () (begin (set c (+ 1 (get c))) (get c))))))
> ```

```text
make-meter : (poly ((r region)) (subr (alloc r) () (subr (maxeff (read r) (write r)) () int))) ! pure
```

The name `r` may be used in the body, as we use it here to say where the new cell goes.

> ```scheme keep
> (define tick ((proj make-meter @north)))
> (define tock ((proj make-meter @south)))
> ```

```text
tick : (subr (maxeff (read @north) (write @north)) () int) ! (maxeff (alloc @north) (read (globals make-meter)))
tock : (subr (maxeff (read @south) (write @south)) () int) ! (maxeff (alloc @south) (read (globals make-meter)))
```

There is no cell to hand `make-meter` for it to work out `r` from, so we settle `r` with `proj`.

> Read the types of `tick` and `tock`.

`tick` reads and writes `@north`. `tock` reads and writes `@south`.

> Can calling `tock` change what `tick` will say?

No, and now the types alone say so.

### The Eighth Law

*When the body does not care, let the caller choose:
a type, a region, or an effect.*

> One more, and it is a good one. A procedure to boil a list down to a single thing.
>
> ```scheme keep
> (define fold (poly ((a type) (b type) (e effect))
>                (subr e ((subr e (a b) b) b (listof a)) b))
>   (letrec ((go (subr e ((subr e (a b) b) b (listof a)) b)
>              (lambda (f sofar xs)
>                (if (null? xs)
>                    sofar
>                    (go f (f (car xs) sofar) (cdr xs))))))
>     go))
> ```

```text
fold : (poly ((a type) (b type) (e effect)) (subr e ((subr e (a b) b) b (listof a acyclic)) b)) ! pure
```

`f` takes a member and the answer so far, and gives the next answer so far.

> What is `(fold + 0 cuts)`?
>
> ```scheme
> (fold + 0 cuts)
> ```

```text
500 : int ! (read (globals cuts fold))
```

`500`. It is `total`.

> And this?
>
> ```scheme
> (fold (lambda ((who symbol) (n int)) (+ 1 n)) 0 crew)
> ```

```text
3 : int ! (read (globals crew fold))
```

`3`. It is `count`.

> And this?
>
> ```scheme
> (fold (lambda ((who symbol) (rest (listof symbol))) (cons who rest)) nil crew)
> ```

```text
(lookout fixer driver) : (listof symbol acyclic) ! (read (globals crew fold))
```

The crew, turned around. It is `reverse`.

> Three chapters of procedures, and they were all one procedure.

With one type that says, for all of them at once: I end when my list does, and I do what my guest does, and nothing else.

> Lists of symbols. Lists of numbers. Is a heist nothing but lists?

No. There is the take, and the take comes in all shapes. Next.
