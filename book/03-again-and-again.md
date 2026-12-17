# 3. Again, and Again, and Will It Ever End?

> Here is the crew once more.
>
> ```scheme keep
> (define crew (listof symbol)
>   (list 'driver 'fixer 'lookout))
> ```

```text
crew : (listof symbol acyclic) ! pure
```

Still three of them.

> How would we count a list ourselves?

An empty list has `0` members. Any other list has one more than its rest.

> Write that down.
>
> ```scheme
> (define* count (-> ((listof symbol)) int)
>   (lambda (xs)
>     (if (null? xs)
>         0
>         (+ 1 (count (cdr xs))))))
> ```

```text
fixpt: calling `count` reads `count`, so `count` may reach itself through a global: its type must say `spin` (or, to call itself directly, it binds itself with a local `letrec`)
```

It is refused, and the message is a strange one.

> Before we read it: what *would* `(count crew)` do?

It asks `(null? crew)`. No. So it is `(+ 1 (count (cdr crew)))`.

> And `(count (cdr crew))`, where the list is `(fixer lookout)`?

Not empty. So it is `(+ 1 (count (cdr (cdr crew))))`.

> And `(count (cdr (cdr crew)))`, where the list is `(lookout)`?

Not empty. One more than the count of `()`.

> And the count of `()`?

`0`. At last, a question with an answer in it.

> So `(count crew)` is `(+ 1 (+ 1 (+ 1 0)))`.

`3`. A procedure that calls itself is called *recursive*, and this one always gets to the bottom.

> Then what is FX-26 worried about?

Read the message. "`count` may reach itself through a global."

> What is the global?

The name `count`. Inside the body, `count` means "whatever `count` is when we get there". It is a look, like any other.

> Can a global be something else later?
>
> ```scheme
> (define f (-> (int) int) (lambda (n) (+ n 1)))
> (define* g (-> (int) int) (lambda (n) (f n)))
> (g 1)
> (define f (-> (int) int) (lambda (n) (* n 100)))
> (g 1)
> ```

```text
f : (subr pure (int) int) ! pure
g : (subr (read (globals f)) (int) int) ! pure
2 : int ! (read (globals f g))
; `f` redefined: every use sees the new one
f : (subr pure (int) int) ! pure
100 : int ! (read (globals f g))
```

It can. `g` was never touched, and its answer changed, because `g` looks for `f` each time it is called.

> So a procedure that finds itself by looking cannot be sure what it will find.

It may find itself. It may find itself for ever. And the message says what must be done about that: its type must say `spin`.

> Then let us say `spin`.
>
> ```scheme keep
> (define* count (subr spin ((listof symbol)) int)
>   (lambda (xs)
>     (if (null? xs)
>         0
>         (+ 1 (count (cdr xs))))))
> ```

```text
count : (subr (maxeff spin (read (globals count))) ((listof symbol acyclic)) int) ! pure
```

Now it is accepted.

> What is `(maxeff spin (read (globals count)))`?

Two effects at once. `maxeff` joins effects: this procedure may `spin`, *and* it reads the global `count`. The star found the second for us.

> And what is `spin`?

The effect of a job that may never be finished.

> What is `(count crew)`?
>
> ```scheme
> (count crew)
> ```

```text
3 : int ! (maxeff spin (read (globals count crew)))
```

`3`. It did finish. But its effect says it might not have.

> Is there a procedure that truly never finishes?
>
> ```scheme
> (define* forever (subr spin () int)
>   (lambda () (forever)))
> ```

```text
forever : (subr (maxeff spin (read (globals forever))) () int) ! pure
```

There is. Its type promises an `int`, and it will never deliver one. Do not call it.

> `count` and `forever` have the same effect. That hardly seems fair to `count`.

It is not fair. And it is catching.

> Catching?
>
> ```scheme
> (define* head-count (-> () int)
>   (lambda () (count crew)))
> ```

```text
fixpt: `head-count` is declared a (subr (read @globals) () int): a (subr (read @globals) () int) is expected here, and this is a (subr (maxeff spin (read (globals count crew))) () int)
  beyond what is expected, it has spin
```

Whoever calls a procedure that may spin may spin. `head-count` promised to be pure but for its looks, and it cannot keep the promise.

> Why should we mind `spin` in a type?

Because of everything a type without it lets someone do. A call that is sure to end may be made early, or made later, or not made at all if nobody wants its answer. A call that may spin can only be made exactly when and where it is written, by somebody prepared to wait.

> How can `count` call itself *without* looking for itself?
>
> ```scheme keep
> (define count (-> ((listof symbol)) int)
>   (letrec ((go (-> ((listof symbol)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ 1 (go (cdr xs)))))))
>     go))
> ```

```text
; `count` redefined: every use sees the new one
count : (subr pure ((listof symbol acyclic)) int) ! pure
```

With `letrec`. It makes a procedure, here named `go`, that knows itself directly. Nobody can redefine `go`; nobody outside can even see it.

> And then `count` is simply `go`.

Yes: the value of the `letrec` is its last part.

> Look at the type. No star, no `spin`.

`(subr pure ((listof symbol acyclic)) int)`. And FX-26 says, in passing, that `count` has been redefined: every use sees the new one.

> Now does `head-count` keep its promise?
>
> ```scheme
> (define* head-count (-> () int)
>   (lambda () (count crew)))
> (head-count)
> ```

```text
head-count : (subr (read (globals count crew)) () int) ! pure
3 : int ! (read (globals count crew head-count))
```

It does.

> But wait. FX-26 *believed* us that `go` ends. Why?

It did not believe us. It checked.

> What did it check?

Every time `go` calls itself, it passes `(cdr xs)`. That is a part of `xs`, so it is smaller than `xs`.

> Smaller and smaller. But could a list go on for ever?

Not an `acyclic` one. It was built once, out of things that were there before it, and never changed since. A thing like that cannot contain itself, so taking parts of it must come to an end.

> So that is what `acyclic` buys.

That is the first thing it buys.

### The Fourth Law

*A procedure that may not end says `spin`.
To leave `spin` out, show what gets smaller.*

> A stakeout. We wait `n` nights and then we go.
>
> ```scheme
> (define stakeout (-> (int) symbol)
>   (letrec ((wait (-> (int) symbol)
>              (lambda (n)
>                (if (= n 0)
>                    'go
>                    (wait (- n 1))))))
>     wait))
> ```

```text
fixpt: `wait` is declared a (subr pure (int) symbol): a (subr pure (int) symbol) is expected here, and this is a (subr spin (int) symbol)
  beyond what is expected, it has spin; it may not end: nothing smaller, or related, is passed by the call of `wait` in `wait` (it counts down, but nothing fixed bounds the count below)
```

Refused. "It counts down, but nothing fixed bounds the count below."

> But `(- n 1)` is smaller than `n`.

Numbers are not like lists. A list runs out. An `int` can always be one less.

> What is `(stakeout -1)`, if we were allowed to ask?

A wait of `-2` nights, then `-3`, then `-4`. The test `(= n 0)` was passed long ago and will never be met.

> How do we show the bottom?
>
> ```scheme
> (define stakeout (-> (int) symbol)
>   (letrec ((wait (-> (int) symbol)
>              (lambda (n)
>                (if (<= n 0)
>                    'go
>                    (wait (- n 1))))))
>     wait))
> (stakeout 3)
> (stakeout -1)
> ```

```text
stakeout : (subr pure (int) symbol) ! pure
go : symbol ! (read (globals stakeout))
go : symbol ! (read (globals stakeout))
```

With a test that cannot be stepped over. `wait` calls itself only when `n` is more than `0`, and `n` goes down by one. That ends.

> What if we wait and the night does not pass?
>
> ```scheme
> (define stakeout (-> (int) symbol)
>   (letrec ((wait (-> (int) symbol)
>              (lambda (n)
>                (if (<= n 0)
>                    'go
>                    (wait n)))))
>     wait))
> ```

```text
fixpt: `wait` is declared a (subr pure (int) symbol): a (subr pure (int) symbol) is expected here, and this is a (subr spin (int) symbol)
  beyond what is expected, it has spin; it may not end: no argument keeps shrinking around every loop of calls
```

"No argument keeps shrinking around every loop of calls." Quite so.

> May a count go *up*?
>
> ```scheme
> (define climb (-> (int) int)
>   (letrec ((up (-> (int) int)
>              (lambda (n)
>                (if (>= n 10)
>                    n
>                    (up (+ n 1))))))
>     up))
> (climb 3)
> ```

```text
climb : (subr pure (int) int) ! pure
10 : int ! (read (globals climb))
```

If something fixed stops it above. Ten floors, and no more.

> Is the fixer on the crew?
>
> ```scheme keep
> (define member? (-> (symbol (listof symbol)) bool)
>   (letrec ((look (-> (symbol (listof symbol)) bool)
>              (lambda (who xs)
>                (cond ((null? xs) #f)
>                      ((eq? who (car xs)) #t)
>                      (else (look who (cdr xs)))))))
>     look))
> ```

```text
member? : (subr pure (symbol (listof symbol acyclic)) bool) ! pure
```

`cond` asks its questions in order and gives the answer beside the first true one. The last question is always `else`.

> What gets smaller?

`xs`. `who` is passed along unchanged, and that is fine. One shrinking thing is enough.

> What is `(member? 'fixer crew)`? And `(member? 'mole crew)`?
>
> ```scheme
> (member? 'fixer crew)
> (member? 'mole crew)
> ```

```text
#t : bool ! (read (globals crew member?))
#f : bool ! (read (globals crew member?))
```

Yes, and thankfully no.

> What is the whole take?
>
> ```scheme
> (define total (-> ((listof int)) int)
>   (letrec ((add (-> ((listof int)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ (car xs) (add (cdr xs)))))))
>     add))
> (total (list 200 200 100))
> ```

```text
total : (subr pure ((listof int acyclic)) int) ! pure
500 : int ! (read (globals total))
```

`500`. Look how much `total` is like `count`. Most procedures on lists have this shape: ask `null?`, do something with the `car`, and call again on the `cdr`.

> Can two procedures call each other?
>
> ```scheme
> (define even-split? (-> (int) bool)
>   (letrec ((ev (-> (int) bool)
>              (lambda (n) (if (> n 0) (od (- n 1)) #t)))
>            (od (-> (int) bool)
>              (lambda (n) (if (> n 0) (ev (- n 1)) #f))))
>     ev))
> (even-split? 10)
> ```

```text
even-split? : (subr pure (int) bool) ! pure
#t : bool ! (read (globals even-split?))
```

In one `letrec`, yes. Around the loop from `ev` to `od` and back to `ev`, `n` has gone down twice, above a fixed floor. Pure.

> How many times can the take be halved before there is nothing left to split?
>
> ```scheme
> (define halvings (-> (int) int)
>   (letrec ((go (-> (int) int)
>              (lambda (n)
>                (if (<= n 1)
>                    0
>                    (+ 1 (go (quotient n 2)))))))
>     go))
> ```

```text
fixpt: `go` is declared a (subr pure (int) int): a (subr pure (int) int) is expected here, and this is a (subr spin (int) int)
  beyond what is expected, it has spin; it may not end: nothing smaller, or related, is passed by the call of `go` in `go`
```

Refused: "nothing smaller, or related, is passed."

> But half of `n` *is* smaller than `n`, when `n` is more than `1`!

It is. We can see that. FX-26 knows about parts of lists and about counting by ones, up or down. It does not know about halves.

> So `spin` does not mean "this runs for ever".

It means "nobody has shown that it stops". When the checker cannot see it, we say `spin`, and we tell no lie.

> ```scheme
> (define halvings (subr spin (int) int)
>   (letrec ((go (subr spin (int) int)
>              (lambda (n)
>                (if (<= n 1)
>                    0
>                    (+ 1 (go (quotient n 2)))))))
>     go))
> (halvings 500)
> ```

```text
halvings : (subr spin (int) int) ! pure
8 : int ! (maxeff spin (read (globals halvings)))
```

Eight, honestly labelled.

> Here is a strange one. If `n` is even, halve it. If it is odd, triple it and add one. How many steps until it reaches `1`?
>
> ```scheme
> (define steps (subr spin (int) int)
>   (letrec ((go (subr spin (int int) int)
>              (lambda (n k)
>                (if (= n 1)
>                    k
>                    (go (if (= 0 (remainder n 2))
>                            (quotient n 2)
>                            (+ (* 3 n) 1))
>                        (+ k 1))))))
>     (lambda (n) (go n 0))))
> (steps 27)
> ```

```text
steps : (subr spin (int) int) ! pure
111 : int ! (maxeff spin (read (globals steps)))
```

A hundred and eleven steps for `27`.

> Could we drop the `spin` from that one, if we were clever enough?

Nobody knows. Whether it always reaches `1` is a question people have been asking since the 1930s. FX-26 does not pretend to know either.

### The Fifth Law

*A procedure that finds itself by looking up a global may find anything.
A procedure that must find itself binds itself, with `letrec`.*

> We have counted, searched and added, and it cost us nothing but looks. Does anything in this language ever *change*?

Bring a torch. We are going into the vault.
