# 4. A Cell in the Vault

> What is this?
>
> ```scheme keep
> (define stash (ref int @vault) (new 0))
> ```

```text
stash : (ref int @vault) ! (alloc @vault)
```

A *cell*. `(new 0)` makes a box with `0` in it, and `stash` is our name for the box.

> Read the type.

`(ref int @vault)`: a reference to a cell that holds an `int`, and the cell is at `@vault`.

> What is `@vault`?

A *region*. A region is a name for where cells are. The `@` says "this is a region, and this is its name".

> Did we have to build a vault first?

No. We said `@vault`, and there it was. A region is a name the checker keeps track of, not a room with walls.

> Defining `take` in chapter 1 was pure. Defining `stash` was not.

`(alloc @vault)`. Something was *made*, at `@vault`, that was not there before. That is worth saying: make it twice and there are two.

> What is in the stash?
>
> ```scheme
> (get stash)
> ```

```text
0 : int ! (maxeff (read @vault) (read (globals stash)))
```

`0`. `get` looks inside a cell.

> It took two looks.

Two different kinds. `(read (globals stash))` is the look at the name, to find out *which* cell. `(read @vault)` is the look inside the cell.

> Now put the take in.
>
> ```scheme keep
> (set stash 500)
> ```

```text
#u : unit ! (maxeff (write @vault) (read (globals stash)))
```

Done.

> What did we get?

`#u`. Nothing worth getting.

> And what did it take?

`(write @vault)`. Something at `@vault` is not what it was.

> So this is why anyone wants `#u`.

Yes. With `set`, the effect is the whole point, and the value is a receipt.

> What is in the stash now?
>
> ```scheme
> (get stash)
> ```

```text
500 : int ! (maxeff (read @vault) (read (globals stash)))
```

`500`.

> We asked `(get stash)` twice and got two different answers.

We did. Nothing in chapters 1 to 3 could do that. It is exactly what a `read` warns of: the answer depends on when we look, because somebody may `write`.

> Can the stash hold the crowbar?
>
> ```scheme
> (set stash 'crowbar)
> ```

```text
fixpt: a int is expected here, and this is a symbol
```

No. What is in a cell may change. The *type* of what is in it never does.

> Let us write a procedure to make a deposit.
>
> ```scheme
> (define* deposit! (-> (int) unit)
>   (lambda (n) (set stash (+ (get stash) n))))
> ```

```text
fixpt: `deposit!` is declared a (subr (read @globals) (int) unit): a (subr (read @globals) (int) unit) is expected here, and this is a (subr (maxeff (read @vault) (write @vault) (read (globals stash))) (int) unit)
  beyond what is expected, it has (maxeff (read @vault) (write @vault))
```

Refused. The star found the look at `stash`, but it finds only looks at globals. The rest we must say.

> What is the rest?

"Beyond what is expected, it has `(maxeff (read @vault) (write @vault))`." FX-26 has told us the answer.

> Then we say it.
>
> ```scheme keep
> (define* deposit! (subr (maxeff (read @vault) (write @vault)) (int) unit)
>   (lambda (n) (set stash (+ (get stash) n))))
> (define* balance (subr (read @vault) () int)
>   (lambda () (get stash)))
> ```

```text
deposit! : (subr (maxeff (read @vault) (write @vault) (read (globals stash))) (int) unit) ! pure
balance : (subr (maxeff (read @vault) (read (globals stash))) () int) ! pure
```

Two procedures. One reads and writes the vault. The other only reads it.

> Were the definitions themselves effects on the vault?

No. Both are pure. Remember the Second Law: the reading and writing wait in the types.

> What is `(balance)`?
>
> ```scheme
> (balance)
> ```

```text
500 : int ! (maxeff (read @vault) (read (globals balance stash)))
```

`500`. Now the `(read @vault)` is paid.

> How do we do one thing and then another?
>
> ```scheme
> (begin (deposit! 100) (deposit! 100) (balance))
> ```

```text
700 : int ! (maxeff (read @vault) (write @vault) (read (globals balance deposit! stash)))
```

With `begin`. It does each in order and gives the value of the last. Its effect is everything any of them took.

> Does the order matter?

Now it does. Had we asked for the balance first and made the deposits after, we would have been told `500`.

> When did the order *not* matter?

Whenever nothing wrote. Two reads may be done in either order, or at once. That will be the whole of chapter 10.

> A second cell, somewhere else.
>
> ```scheme keep
> (define till (ref int @till) (new 20))
> ```

```text
till : (ref int @till) ! (alloc @till)
```

A cell at `@till`.

> What does this take?
>
> ```scheme
> (set till (+ (get till) 5))
> ```

```text
#u : unit ! (maxeff (read @till) (write @till) (read (globals till)))
```

It reads and writes `@till`. It says nothing about `@vault`, because it did nothing there.

> If we call `(balance)`, then do that to the till, then call `(balance)` again, can the two balances differ?

No. `balance` reads `@vault` and nothing else. The till business wrote `@till` and nothing else. Different regions never get in each other's way.

> And we know that without reading the code of `balance`.

We know it from the types alone. That is what the regions are for.

> May two cells be at the same region?
>
> ```scheme
> (define decoy (ref int @vault) (new 0))
> (set decoy 1)
> ```

```text
decoy : (ref int @vault) ! (alloc @vault)
#u : unit ! (maxeff (write @vault) (read (globals decoy)))
```

As many as we like. The effect `(write @vault)` says *some* cell at `@vault` was written. It does not say which.

> So a region is a crowd of cells that we agree not to tell apart.

Just so. Put cells in one region when the difference does not matter. Put them in two when we want the types to keep them apart.

> What if we do not say where a new cell goes?
>
> ```scheme
> (new 0)
> ```

```text
#<box 0> : (ref int @r.1) ! (alloc @r.1)
```

FX-26 makes up a region for it, here `@r.1`, shared with nothing. To choose, say `(the (ref int @vault) (new 0))`, or give the definition a type as we did for `stash`.

### The Sixth Law

*A cell lives at a region.
To make one is `alloc`, to look inside is `read`, to change it is `write`;
and every effect names the region, never the cell.*

> Can a cell hold something bigger than a number?
>
> ```scheme
> (define roster (ref (listof symbol) @vault) (new (list 'fixer)))
> (set roster (cons 'driver (get roster)))
> (get roster)
> ```

```text
roster : (ref (listof symbol acyclic) @vault) ! (alloc @vault)
#u : unit ! (maxeff (read @vault) (write @vault) (read (globals roster)))
(driver fixer) : (listof symbol acyclic) ! (maxeff (read @vault) (read (globals roster)))
```

It can hold anything with a type. Notice what changed: the cell. The old list `(fixer)` is still an `acyclic` list, exactly as it was, and now it is the rest of a new one.

> Can a procedure make a cell and hand it back?
>
> ```scheme
> (define fresh-cell (subr (alloc @vault) () (ref int @vault))
>   (lambda () (new 0)))
> (fresh-cell)
> ```

```text
fresh-cell : (subr (alloc @vault) () (ref int @vault)) ! pure
#<box 0> : (ref int @vault) ! (maxeff (alloc @vault) (read (globals fresh-cell)))
```

Yes, and its type must say `(alloc @vault)`. Each call makes another.

> Can a procedure make a cell and keep it to itself?
>
> ```scheme keep
> (define make-meter
>   (subr (alloc @m) () (subr (maxeff (read @m) (write @m)) () int))
>   (lambda ()
>     (let ((c (the (ref int @m) (new 0))))
>       (lambda () (begin (set c (+ 1 (get c))) (get c))))))
> ```

```text
make-meter : (subr (alloc @m) () (subr (maxeff (read @m) (write @m)) () int)) ! pure
```

`let` gives the name `c` to a new cell, for as long as the body lasts. And the body is a `lambda`, which goes on holding `c` after `make-meter` has returned.

> That is a long type.

Read it in two parts. Calling `make-meter` takes `(alloc @m)`, and gives back a procedure. Calling *that* procedure reads and writes `@m`, and gives an `int`.

> A latent effect inside a latent effect.

A plan that hands out plans.

> ```scheme keep
> (define tick (make-meter))
> ```

```text
tick : (subr (maxeff (read @m) (write @m)) () int) ! (maxeff (alloc @m) (read (globals make-meter)))
```

Now, at last, the `(alloc @m)` is paid. `tick` is a procedure with a cell of its own behind it.

> What is `(tick)`? And `(tick)`?
>
> ```scheme keep
> (tick)
> (tick)
> ```

```text
1 : int ! (maxeff (read @m) (write @m) (read (globals tick)))
2 : int ! (maxeff (read @m) (write @m) (read (globals tick)))
```

`1`, and then `2`. The same call, twice, and two answers. The type of `tick` said that might happen: it writes.

> Does a second meter share the first one's cell?
>
> ```scheme
> (define tock (make-meter))
> (tock)
> (tick)
> ```

```text
tock : (subr (maxeff (read @m) (write @m)) () int) ! (maxeff (alloc @m) (read (globals make-meter)))
1 : int ! (maxeff (read @m) (write @m) (read (globals tock)))
3 : int ! (maxeff (read @m) (write @m) (read (globals tick)))
```

No. `tock` starts from `1`, and `tick`, called twice already, says `3`. Two cells.

> But both are at `@m`. Do the types know they are apart?

They do not. As far as the types can tell, `tock` might disturb `tick`. That is the price of putting both in one region, and chapter 6 will show how to let whoever calls `make-meter` choose a region for each.

> One last cell. Can it hold a procedure?
>
> ```scheme
> (define hook (ref (subr (read @vault) () int) @vault)
>   (new (lambda () 0)))
> ```

```text
fixpt: a procedure kept in `@vault` reads `@vault`, so it could reach itself: it must say `spin`, and it is a (subr (read @vault) () int)
```

Refused, and for a reason we have met before in other clothes.

> "A procedure kept in `@vault` reads `@vault`, so it could reach itself."

A procedure kept in a cell, that may look in that same cell, may find itself there and call what it finds. It is the global `count` of chapter 3 all over again: a loop with no `letrec` in sight, tied by a `set`.

> And what must such a procedure say?

`spin`. The Fourth Law has no exceptions.

> Everything in this chapter had an effect, and every effect showed. Is there no privacy at all?

There is. It is the best trick in the book, and it is next.
