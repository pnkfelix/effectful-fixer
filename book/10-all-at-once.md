# 10. All at Once

> The night of the job.
>
> ```scheme keep
> (define stash (ref int @vault) (new 500))
> (define till (ref int @till) (new 20))
> (define cuts (listof int) (list 200 200 100))
> (define total (-> ((listof int)) int)
>   (letrec ((add (-> ((listof int)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ (car xs) (add (cdr xs)))))))
>     add))
> ```

```text
stash : (ref int @vault) ! (alloc @vault)
till : (ref int @till) ! (alloc @till)
cuts : (listof int acyclic) ! pure
total : (subr pure ((listof int acyclic)) int) ! pure
```

Five hundred in the vault, twenty in the till, three cuts, and a pure way to add.

> Kim adds up the cuts. Ozzie adds up the expenses. Must Ozzie wait for Kim?
>
> ```scheme
> (par ((a (total cuts))
>       (b (total (list 30 12 8))))
>   (- a b))
> ```

```text
450 : int ! (read (globals cuts total))
```

No. `par` is like `let`: it gives the names `a` and `b` to two answers, and then does its body. But the two answers may be worked out *at the same time*.

> How can we be sure the answer is the same as if they had taken turns?

What does each one take?

> Each calls `total`, which is pure when called.

Then neither can see anything the other does. Side by side, one after the other, either one first: nobody could ever tell. That has been the meaning of `pure` since the first page.

> Kim and Ozzie both read the stash.
>
> ```scheme
> (par ((a (get stash))
>       (b (get stash)))
>   (+ a b))
> ```

```text
1000 : int ! (maxeff (read @vault) (read (globals stash)))
```

Two looks at one cell. Looking does not disturb.

> Kim empties the stash while Ozzie reads it.
>
> ```scheme
> (par ((a (begin (set stash 0) 1))
>       (b (get stash)))
>   (+ a b))
> ```

```text
fixpt: `par`'s branches interfere: one has (write @vault) and another (read @vault), so the answer could depend on which runs first
```

Refused.

> "The answer could depend on which runs first."

If Ozzie looks first, `b` is `500`. If Kim writes first, `b` is `0`. A program that gives `501` on some nights and `1` on others is not a plan.

> Who told FX-26 that the two would collide?

Nobody examined what the branches *do*. It read their effects: one has `(write @vault)`, another `(read @vault)`. That was enough.

> Both write?
>
> ```scheme
> (par ((a (begin (set stash 0) 1))
>       (b (begin (set stash 9) 2)))
>   (+ a b))
> ```

```text
fixpt: `par`'s branches interfere: one has (write @vault) and another (write @vault), so the answer could depend on which runs first
```

Worse. Whoever goes last decides what is left in the vault.

> Kim empties the stash while Ozzie empties the till.
>
> ```scheme
> (par ((a (begin (set stash 0) 1))
>       (b (begin (set till 0) 2)))
>   (+ a b))
> ```

```text
3 : int ! (maxeff (write @vault) (write @till) (read (globals stash till)))
```

Accepted. Two writes, and they cannot meet: one is at `@vault` and one at `@till`.

> So this is what regions were for.

All along. In chapter 4 we said: put cells in two regions when we want the types to keep them apart. This is who needed them kept apart.

### The Twelfth Law

*Two jobs may be done at once
when neither writes what the other reads or writes.*

> Here is `bump!`, for a cell anywhere.
>
> ```scheme keep
> (define bump! (poly ((r region))
>                 (subr (maxeff (read r) (write r)) ((ref int r)) int))
>   (lambda (c) (begin (set c (+ 1 (get c))) (get c))))
> ```

```text
bump! : (poly ((r region)) (subr (maxeff (read r) (write r)) ((ref int r)) int)) ! pure
```

It adds one, and says what is there now.

> ```scheme
> (par ((a (bump! stash))
>       (b (bump! till)))
>   (+ a b))
> ```

```text
522 : int ! (maxeff (read @vault) (read @till) (write @vault) (write @till) (read (globals bump! stash till)))
```

`501` and `21`. One at `@vault`, one at `@till`.

> Then here is a procedure to bump any two cells at once.
>
> ```scheme
> (define both!
>   (poly ((r region) (s region))
>     (subr (maxeff (read r) (write r) (read s) (write s))
>           ((ref int r) (ref int s))
>           int))
>   (lambda (c d)
>     (par ((a (bump! c))
>           (b (bump! d)))
>       (+ a b))))
> ```

```text
fixpt: `par`'s branches interfere: one has (read r) and another (write s), so the answer could depend on which runs first
```

Refused! But one cell is at `r` and the other at `s`.

> Who chooses `r` and `s`?

The caller. The Eighth Law.

> And may the caller choose the same region for both?

Nothing stops them. Somebody may call `(both! stash stash)`. Then `r` and `s` are both `@vault`, the two branches are bumping one cell, and the answer depends on who goes first.

> So two different *names* for regions are not two different regions.

Not when somebody else gets to say what the names stand for. `@vault` and `@till` are different because they are the regions themselves. `r` and `s` are only blanks.

> Is there any way to have two regions that are certainly apart, without naming them for the whole program?
>
> ```scheme
> (define* split (-> () int)
>   (lambda ()
>     (letregion r
>       (letregion s
>         (let ((c (the (ref int r) (new 0)))
>               (d (the (ref int s) (new 0))))
>           (par ((a (bump! c))
>                 (b (bump! d)))
>             (+ a b)))))))
> (split)
> ```

```text
split : (subr (read (globals bump!)) () int) ! pure
2 : int ! (read (globals bump! split))
```

Two `letregion`s. Each makes a region nobody has ever heard of, so they cannot be the same one, and the checker is content.

> And `split` is pure, but for its look at `bump!`.

Two cells, two workers writing at once, and from outside nobody could tell that anything was written at all.

> Private regions, masked effects, parallel branches. Everything in one procedure.

Chapter 5, chapter 6 and this one, shaking hands.

> What about a guest? Run any procedure twice, at once.
>
> ```scheme
> (define two-at-once (poly ((e effect)) (subr e ((subr e () int)) int))
>   (lambda (f)
>     (par ((a (f))
>           (b (f)))
>       (+ a b))))
> ```

```text
fixpt: `par`'s branches interfere: one has e and another e, so the answer could depend on which runs first
```

Refused: "one has `e` and another `e`".

> But `e` might be `pure`.

And it might be `(write @vault)`. One body must do for every effect there is. If we want only well-behaved guests, we must ask for them: `(subr pure () int)`.

> Do the whole crew ever read the same thing at once?
>
> ```scheme
> (define roster
>   (letfreeze r
>     (let ((xs (the (listof symbol r) (list 'ozzie 'kim 'vera))))
>       (begin (set-car! xs 'mole) xs))))
> (par ((a (car roster))
>       (b (car (cdr roster))))
>   (cons a (cons b nil)))
> ```

```text
roster : (listof symbol const) ! pure
(mole kim) : (pairof symbol (pairof symbol (listof symbol acyclic) acyclic) acyclic) ! (read (globals roster))
```

All the time, and if the thing is frozen it does not even appear in the effect.

> Build, freeze, and then trust.

And then share. What nobody can write, everybody may read, at once, without asking.

> Can one worker *tell* another something?

Not through an ordinary cell: one would write what the other reads. But there is a cell made for the purpose.

> ```scheme keep
> (define signal (icell symbol @deal) (make-icell))
> ```

```text
signal : (icell symbol @deal) ! (alloc @deal)
```

An *I-cell*. It starts empty. It may be filled exactly once. After that it never changes.

> ```scheme
> (par ((heard (icell-get signal))
>       (said (begin (icell-put! signal 'go) 'done)))
>   (cons heard (cons said nil)))
> ```

```text
(go done) : (pairof symbol (pairof symbol (listof symbol acyclic) acyclic) acyclic) ! (maxeff (await @deal) (init @deal) (read (globals signal)))
```

One branch asks what is in the cell. The other fills it. The asker gets `go`.

> But what if the asker runs first, and the cell is still empty?

Then the asker *waits*. `icell-get` does not look and leave; it stays until there is something to see.

> So it does not matter who goes first.

If the filler is first, the asker finds `go`. If the asker is first, it waits, and then finds `go`. Either way, `go`.

> Read the effects.

`(await @deal)` for the one who waits, and `(init @deal)` for the one who fills. They are not `read` and `write`, because they do not collide as `read` and `write` do. `par` lets them pass.

> What if nobody ever fills it?
>
> ```scheme
> (define nobody (icell symbol @deal) (make-icell))
> (icell-get nobody)
> ```

```text
nobody : (icell symbol @deal) ! (alloc @deal)
 : symbol ! (maxeff (await @deal) (read (globals nobody)))
! evaluation failed: an i-cell read before it was written, and no task is left to write it: a deadlock
```

Then there is no answer, and FX-26 can tell: nobody is left who could fill it. A *deadlock*. The run fails, as `second` failed in chapter 2.

> And if two fill it?

The second one fails. Exactly once means exactly once.

> May a branch leave by a door?
>
> ```scheme
> (define hasty (-> () int)
>   (lambda ()
>     (cwcc (lambda (k)
>             (par ((a (k 1))
>                   (b 2))
>               (+ a b))))))
> ```

```text
fixpt: a `par` branch must end where it began, and this one has (goto @r.hasty.1)
```

"A `par` branch must end where it began." If one worker ran out through a door in the middle of a job done at once, what would become of the others?

> Two workers shouting?
>
> ```scheme
> (par ((a (begin (display "left") 1))
>       (b (begin (display "right") 2)))
>   (+ a b))
> ```

```text
fixpt: `par`'s branches interfere: one has (io stdout) and another (io stdout), so the answer could depend on which runs first
```

Refused. Printing is an effect too, `(io stdout)`, and two things printed at once come out in some order. Which?

> So every effect in the book has had a reason.

Every one of them is there because somebody acts on it. `read` and `write` say what may not be done at once, or early, or twice. `alloc` says what is new. `spin` says who must be waited for. `goto` and `comefrom` say who may not come back, and who may come back unasked. And `pure` says: do as you like with this; nobody will ever know.

> That is the end of the book. Is it the end of FX-26?

Not nearly. There are *processes*, which share nothing and send each other messages. There are *modules*, which are values, with types of their own, and files that are modules. There are *specifications*, which say what a procedure requires and ensures, and a checker that tests them and a prover that proves them. There are places where memory lives and dies, and code that writes code.

> Where are they?

In `docs/fx26.md`, in the Fixpt repository, which goes on for some time.

> And what should we do first?

Go back to chapter 3 and take the `spin` out of `halvings`. It can be done.

> How?

That would be telling.
