# 9. The Getaway

> What is `(+ 1 41)`?

`42`.

> While `41` is being worked out, what is waiting for it?

`(+ 1 …)`, with a hole where the `41` will go. And after that, whoever wanted the sum.

> Does that waiting thing have a name?

It is called the *continuation*: everything that is going to be done with an answer, once there is one.

> Can we get hold of it?
>
> ```scheme
> (+ 1 (cwcc (lambda (k) 41)))
> ```

```text
42 : int ! pure
```

`cwcc` calls the procedure we give it, and hands it the continuation, as `k`. Here we took `k` and did nothing with it. `41` came back in the usual way.

> What if we use it?
>
> ```scheme
> (+ 1 (cwcc (lambda (k) (k 41))))
> ```

```text
42 : int ! pure
```

`(k 41)` says: give `41` to whatever was waiting. What was waiting was `(+ 1 …)`. So, `42`.

> That is the same answer.

It got there by another road. Look.

> ```scheme
> (+ 1 (cwcc (lambda (k) (* 1000 (k 41)))))
> ```

```text
42 : int ! pure
```

`42`. Not `41001`.

> What happened to the `(* 1000 …)`?

It was abandoned. `(k 41)` does not come back with an answer for `*` to use. It leaves, taking `41` straight to `(+ 1 …)`, and whatever was in progress in between is dropped on the floor.

> A getaway.

Through a door that was marked on the way in.

> What is the type of `k`?

Here, a `(subr (goto @e) (int) void)`, for some region `@e` that FX-26 picks. Two new things in one type.

> What is `void`?

The type of an answer that never arrives. A call of `k` does not return, so there is nothing it returns.

> But `(k 41)` stood where `*` wanted an `int`.

Something that never arrives will do wherever anything is expected. Nobody will ever be disappointed by it.

> And `(goto @e)`?

An effect. It says: this may not come back to whoever called it. It may leave by a door, and the door is at `@e`.

> Why must a door be at a region?

So that the Seventh Law can work on it. Watch the effects.

> ```scheme keep
> (define early (-> (int) int)
>   (lambda (n)
>     (cwcc (lambda (k)
>             (if (< n 0)
>                 (k 0)
>                 (* n 2))))))
> ```

```text
early : (subr pure (int) int) ! pure
```

Twice `n`; unless `n` is negative, in which case we leave at once with `0`.

> It is pure!

It is. The door was made inside `early`. The only one who ever held `k` was the `lambda` in there, and it used `k` only to leave. By the time `early` returns, the door is gone, and from outside nobody could tell there had been one.

> ```scheme
> (early 21)
> (early -3)
> ```

```text
42 : int ! (read (globals early))
0 : int ! (read (globals early))
```

Either way, to the caller, a procedure took an `int` and gave an `int`.

> What if `k` gets out?
>
> ```scheme
> (define door (ref (oneof false (subr (goto @e) (int) void)) @hall)
>   (new #f))
> (define n int
>   (+ 1 (cwcc (lambda ((k (subr (goto @e) (int) void)))
>                (begin (set door k)
>                       41)))))
> ```

```text
door : (ref (oneof false (subr (goto @e) (int) void)) @hall) ! (alloc @hall)
n : int ! (maxeff (write @hall) (comefrom @e) spin (read (globals door)))
```

We made a cell in the hall that can hold a door, or `#f`. Then, while working out `n`, we left `k` in it.

> Read the effect of defining `n`.

`(write @hall)`: we wrote the cell. `(comefrom @e)`: that is new. And `spin`.

> What is `(comefrom @e)`?

The other end of a `goto`. It says: this spot has been marked, and the mark was kept. Somebody may *arrive* here later, from who knows where.

> And why `spin`?

Because `k` is still in the hall after `n` has its answer. Anyone may call it. Then `(+ 1 …)` happens again, and `n`'s definition finishes a second time. And they may call it again. It is a loop with no `letrec` and no global: only a door, left open.

> Recursion without a procedure. That is the third disguise.

A global that names itself, a cell that holds its own reader, and now a door kept open. The Fourth Law saw through all three.

### The Eleventh Law

*To leave by a door is `goto`. To mark a door that someone may use later is `comefrom`.
Both are at a region; shut the region, and nobody outside need know.*

> A `k` that is only called, right where it was made, is tame. But a real getaway starts from deep inside the job.

Then we want a door with a proper frame around it.

> ```scheme
> (define audit (-> ((listof int)) int)
>   (lambda (cuts)
>     (letregion r
>       (let ((exit (the (escape-tag int symbol r) (make-escape-tag))))
>         (prompt exit
>           (letrec ((go (subr (goto r) ((listof int)) int)
>                      (lambda (xs)
>                        (cond ((null? xs) 0)
>                              ((< (car xs) 0) (escape exit 'short-changed))
>                              (else (+ (car xs) (go (cdr xs))))))))
>             (go cuts))
>           (lambda ((why symbol)) -1))))))
> (audit (list 200 200 100))
> (audit (list 200 -50 100))
> ```

```text
audit : (subr pure ((listof int acyclic)) int) ! pure
500 : int ! (read (globals audit))
-1 : int ! (read (globals audit))
```

Slowly, from the outside in.

> `letregion r`.

A private region, for the door.

> `(make-escape-tag)`, as an `(escape-tag int symbol r)`.

A *tag*: the name of an exit. Its type says three things. Whatever is guarded by this exit gives an `int`. Whoever leaves by it carries a `symbol`. And it is at `r`.

> `(prompt exit body handler)`.

The frame. It does `body`. If `body` finishes, that is the answer. If anything inside leaves by `exit`, the `handler` is given what was carried, and *its* answer is the answer.

> `(escape exit 'short-changed)`.

Leave by `exit`, carrying a symbol. It is a `void`, and its effect is `(goto r)`.

> And `go` says `(goto r)` in its type.

It must. A call of `go` may not come back: it may leave.

> Yet `go` still needs no `spin`.

`(cdr xs)`. Leaving early never made anything run longer.

> So the audit adds up the cuts, and if it meets a negative one, deep in the recursion, it drops everything and answers `-1`.

All the `(+ (car xs) …)` that were waiting are abandoned, however many there were.

> And `audit` is pure.

The `prompt` catches every `goto` to its tag. The tag is at `r`, and `r` ends with the `letregion`. Nothing escapes but an `int`.

> What if somebody uses an exit when there is no frame around them?
>
> ```scheme
> (define exit (escape-tag int symbol @street) (make-escape-tag))
> (escape exit 'run)
> ```

```text
exit : (escape-tag int symbol @street) ! (alloc @street)
 : void ! (maxeff (goto @street) (read (globals exit)))
! evaluation failed: abort: no prompt for this tag
```

Then there is nowhere to go, and the run fails. But look: the effect said `(goto @street)` before it ever ran. Nothing had masked it, and it was there to be read.

> Can a helper leave by an exit it is handed?
>
> ```scheme keep
> (define vet
>   (poly ((r region))
>     (subr (goto r) ((escape-tag symbol symbol r) symbol) symbol))
>   (lambda (exit who)
>     (if (eq? who 'mole)
>         (escape exit 'call-it-off)
>         who)))
> ```

```text
vet : (poly ((r region)) (subr (goto r) ((escape-tag symbol symbol r) symbol) symbol)) ! pure
```

`vet` looks at a name. If it is the mole, it leaves by the exit it was given. Otherwise it hands the name back.

> Its type says `(goto r)`, for whatever region the exit is at.

The Eighth Law. `vet` does not care where the door is, so the caller chooses.

> ```scheme keep
> (define* briefing (-> ((listof symbol)) symbol)
>   (lambda (crew)
>     (letregion r
>       (let ((exit (the (escape-tag symbol symbol r) (make-escape-tag))))
>         (prompt exit
>           (letrec ((go (subr (goto r) ((listof symbol)) symbol)
>                      (lambda (xs)
>                        (if (null? xs)
>                            'all-clear
>                            (begin (vet exit (car xs))
>                                   (go (cdr xs)))))))
>             (go crew))
>           (lambda ((why symbol)) why))))))
> ```

```text
briefing : (subr (read (globals vet)) ((listof symbol acyclic)) symbol) ! pure
```

`briefing` makes the door and the frame, and passes the door down. Its own type has no `goto` in it, only the look at `vet` that the star found.

> ```scheme
> (briefing (list 'ozzie 'kim 'vera))
> (briefing (list 'ozzie 'mole 'vera))
> ```

```text
all-clear : symbol ! (read (globals briefing vet))
call-it-off : symbol ! (read (globals briefing vet))
```

All clear; and then not.

> One thing has been bothering us since chapter 2. When `second` failed on a short list, that was a kind of leaving. Was it an effect?
>
> ```scheme
> (+ 1 (error "the alarm went off"))
> ```

```text
 : int ! pure
! evaluation failed: the alarm went off
```

No. `error` stops the whole run, and its effect is `pure`. FX-26 tracks what a program may do to what is still standing. After an `error`, nothing is.

> And if we want a failure somebody can catch?

Then it is not a failure. It is an exit with a frame around it, and now we know how to build one.

> The crew can add, search, change, freeze and flee. What is left?

So far they have done everything one at a time. Tomorrow night, they all go in at once.
