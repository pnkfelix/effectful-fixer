# 5. What Happens in the Region

> Do we remember `total`, from chapter 3?
>
> ```scheme no-run
> (define total (-> ((listof int)) int)
>   (letrec ((add (-> ((listof int)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ (car xs) (add (cdr xs)))))))
>     add))
> ```

It adds up a list of cuts, and it is pure.

> The safecracker does not add like that. She keeps a running count on a scrap of paper, and goes down the list crossing things off.

Then she needs a cell for the count. There is one in the vault.

> ```scheme keep
> (define scrap (ref int @vault) (new 0))
> (define* total! (subr (maxeff (read @vault) (write @vault)) ((listof int)) int)
>   (lambda (xs)
>     (letrec ((each (subr (maxeff (read @vault) (write @vault)) ((listof int)) unit)
>                (lambda (ys)
>                  (if (null? ys)
>                      #u
>                      (begin (set scrap (+ (get scrap) (car ys)))
>                             (each (cdr ys)))))))
>       (begin (each xs) (get scrap)))))
> ```

```text
scrap : (ref int @vault) ! (alloc @vault)
total! : (subr (maxeff (read @vault) (write @vault) (read (globals scrap))) ((listof int acyclic)) int) ! pure
```

`each` goes down the list, adding each cut to the scrap. Then `total!` reads the scrap.

> Why does `each` end?

`(cdr xs)`, of an `acyclic` list. What it does to the scrap on the way has nothing to do with whether it ends.

> What is `(total! (list 200 200 100))`?
>
> ```scheme
> (total! (list 200 200 100))
> ```

```text
500 : int ! (maxeff (read @vault) (write @vault) (read (globals scrap total!)))
```

`500`.

> And again?
>
> ```scheme
> (total! (list 200 200 100))
> (total! (list 200 200 100))
> ```

```text
500 : int ! (maxeff (read @vault) (write @vault) (read (globals scrap total!)))
1000 : int ! (maxeff (read @vault) (write @vault) (read (globals scrap total!)))
```

`500`, and then `1000`. Nobody wiped the scrap.

> A bug!

A bug that the type was pointing at all along. `total!` says it writes the vault. A procedure that writes somewhere that outlasts it can leave something behind.

> Then let her take a fresh scrap each time.
>
> ```scheme keep
> (define total (subr (maxeff (alloc @vault) (read @vault) (write @vault))
>                     ((listof int)) int)
>   (lambda (xs)
>     (let ((scrap (the (ref int @vault) (new 0))))
>       (letrec ((each (subr (maxeff (read @vault) (write @vault))
>                            ((listof int)) unit)
>                  (lambda (ys)
>                    (if (null? ys)
>                        #u
>                        (begin (set scrap (+ (get scrap) (car ys)))
>                               (each (cdr ys)))))))
>         (begin (each xs) (get scrap))))))
> ```

```text
total : (subr (maxeff (read @vault) (write @vault) (alloc @vault)) ((listof int acyclic)) int) ! pure
```

Now the cell is made inside, anew for every call. No star is needed: there is no global in it.

> ```scheme
> (total (list 200 200 100))
> (total (list 200 200 100))
> ```

```text
500 : int ! (maxeff (read @vault) (write @vault) (alloc @vault) (read (globals total)))
500 : int ! (maxeff (read @vault) (write @vault) (alloc @vault) (read (globals total)))
```

`500` and `500`.

> This `total` makes a cell at `@vault`, reads it and writes it. So that is its effect.

That is what we wrote, and FX-26 accepted it. A type may always promise *less* than the truth allows: say more effects than there are.

> What if we had been bold, and written the arrow?
>
> ```scheme keep
> (define total (-> ((listof int)) int)
>   (lambda (xs)
>     (let ((scrap (the (ref int @vault) (new 0))))
>       (letrec ((each (subr (maxeff (read @vault) (write @vault))
>                            ((listof int)) unit)
>                  (lambda (ys)
>                    (if (null? ys)
>                        #u
>                        (begin (set scrap (+ (get scrap) (car ys)))
>                               (each (cdr ys)))))))
>         (begin (each xs) (get scrap))))))
> ```

```text
; `total` redefined: every use sees the new one
total : (subr pure ((listof int acyclic)) int) ! pure
```

It is accepted!

> But it is not pure. It writes!

Who can tell?

> Whoever looks in the vault.

For what? The scrap has no name outside `total`. It is made after the call starts. It is not in the answer, which is an `int`. When the call is over, nobody anywhere holds it.

> So no look that anybody could ever take would come out differently.

And so it is nobody's business. The effect is *masked*.

> How does FX-26 decide that?

It asks two questions about the body of the `lambda`. Does anything it uses from outside have a type that mentions `@vault`? And does what it gives back?

> It uses `xs`, a `(listof int acyclic)`, and gives back an `int`.

Neither mentions `@vault`. So whatever was done at `@vault` was done to cells that came and went inside.

> But the stash is at `@vault` too.

And `total` cannot reach it without naming `stash`, or being handed it. If it did either, something it uses would have a type that mentions `@vault`.

> Let us see that.
>
> ```scheme
> (define* padded (-> ((listof int)) int)
>   (lambda (xs)
>     (let ((n (the (ref int @vault) (new (total xs)))))
>       (begin (set n (+ (get n) (get scrap)))
>              (get n)))))
> ```

```text
fixpt: `padded` is declared a (subr (read @globals) ((listof int acyclic)) int): a (subr (read @globals) ((listof int acyclic)) int) is expected here, and this is a (subr (maxeff (read @vault) (write @vault) (alloc @vault) (read (globals scrap total))) ((listof int acyclic)) int)
  beyond what is expected, it has (maxeff (read @vault) (write @vault) (alloc @vault))
```

Refused. It uses `scrap`, the global, a `(ref int @vault)`. The vault is in view, so nothing done there is hidden, not even the making of the private cell `n`.

> All or nothing?

For one region, yes. The types do not tell the cells of a region apart, remember. Once one cell of `@vault` is in view, any effect there might be on it.

> What about a cell that gets *out*?
>
> ```scheme
> (define fresh-cell (-> () (ref int @vault))
>   (lambda () (new 0)))
> ```

```text
fixpt: `fresh-cell` is declared a (subr pure () (ref int @vault)): a (subr pure () (ref int @vault)) is expected here, and this is a (subr (alloc @vault) () (ref int @vault))
  beyond what is expected, it has (alloc @vault)
```

Refused. The answer's type mentions `@vault`. Whoever calls gets a cell they can look into, so they can tell it was made.

> And the meter of chapter 4, with a cell behind a procedure?

Its answer is a `(subr (maxeff (read @m) (write @m)) () int)`. The region is right there, inside the latent effect. Nothing is masked, and nothing should be: `tick` really does give a new answer every time.

### The Seventh Law

*What is done at a region that nothing outside can name
is nobody's business outside.*

> It is a little odd that the safecracker's scrap is "in the vault" at all.

It is. We borrowed the name `@vault` for something that has nothing to do with the vault, and trusted FX-26 to see that it did not matter.

> Can a region be private from the start?
>
> ```scheme keep
> (define total (-> ((listof int)) int)
>   (lambda (xs)
>     (letregion r
>       (let ((scrap (the (ref int r) (new 0))))
>         (letrec ((each (subr (maxeff (read r) (write r)) ((listof int)) unit)
>                    (lambda (ys)
>                      (if (null? ys)
>                          #u
>                          (begin (set scrap (+ (get scrap) (car ys)))
>                                 (each (cdr ys)))))))
>           (begin (each xs) (get scrap)))))))
> ```

```text
; `total` redefined: every use sees the new one
total : (subr pure ((listof int acyclic)) int) ! pure
```

`(letregion r body)` makes a region nobody has ever heard of, calls it `r` for as long as the body lasts, and then it is gone. (It has no `@`: it is not a name for the whole program, only for here.)

> How is that better than borrowing `@vault`?

It is a promise we can lean on. Nothing outside could *possibly* be at `r`. So everything done at `r` is masked, always.

> And if we try to carry a cell out?
>
> ```scheme
> (letregion r
>   (the (ref int r) (new 0)))
> ```

```text
fixpt: the value of `letregion r` would outlive its region: its type is (ref int r)
```

"The value of `letregion r` would outlive its region." We may bring out an `int`, or a list of symbols. Not anything whose type has `r` in it.

> Not even hidden in a procedure?
>
> ```scheme
> (letregion r
>   (let ((c (the (ref int r) (new 0))))
>     (lambda () (begin (set c (+ 1 (get c))) (get c)))))
> ```

```text
fixpt: the value of `letregion r` would outlive its region: its type is (subr (maxeff (read r) (write r)) () int)
```

Not even so. The procedure's latent effect says `r`, and the type gives it away.

> So `letregion` is a room that is swept when we leave.

And a guard at the door who reads types.

> What is `(total (list 200 200 100))` now?
>
> ```scheme
> (total (list 200 200 100))
> total
> ```

```text
500 : int ! (read (globals total))
#<native-closure 2 fields 0 bytes> : (subr pure ((listof int acyclic)) int) ! (read (globals total))
```

`500`, and `total` is a `(subr pure ((listof int acyclic)) int)`.

> That is exactly the type of chapter 3's `total`, the one with no cell in it.

Exactly. Whoever calls `total` cannot tell which one they have. They can call it early, or twice, or not at all, and reason about it as about `(* 6 7)`.

> So we may use cells on the inside and still be pure on the outside.

That is the trick. Changing things is not a sin in FX-26. It is only something that must either show or be truly out of sight.

> Does masking hide everything?
>
> ```scheme
> (define halvings (-> (int) int)
>   (lambda (n)
>     (letregion r
>       (let ((k (the (ref int r) (new 0))))
>         (letrec ((go (subr (maxeff (read r) (write r) spin) (int) int)
>                    (lambda (m)
>                      (if (<= m 1)
>                          (get k)
>                          (begin (set k (+ 1 (get k)))
>                                 (go (quotient m 2)))))))
>           (go n))))))
> ```

```text
fixpt: `halvings` is declared a (subr pure (int) int): a (subr pure (int) int) is expected here, and this is a (subr spin (int) int)
  beyond what is expected, it has spin
```

No. The reads and writes at `r` are gone. The `spin` is not.

> Why not?

`spin` happens at no region. There is no room to sweep. Whoever calls this may wait for ever, and no amount of privacy changes that.

> And looks at globals?

Never masked either. Anybody may redefine a global.

> So what can be masked?

`alloc`, `read` and `write`, at a region; and a few more that we have not met, all of them at regions too.

> This `total` adds `int`s. The next job wants to add other things, in other regions, with other effects. Must we write it all again?

Once more, with feeling. Or once, for all. Next chapter.
