# 2. The Crew Is a List

> Who is in on the job?
>
> ```scheme
> (list 'driver 'fixer 'lookout)
> ```

```text
(driver fixer lookout) : (listof symbol acyclic) ! pure
```

A driver, a fixer and a lookout: a *list* of three symbols.

> Read its type.

`(listof symbol acyclic)`: a list, every member of which is a `symbol`.

> And `acyclic`?

It says *where* the list is, and that the list is finished: built once, never to be changed. That word turns out to matter a great deal, in chapters 3 and 8. For now, read it as "an ordinary list".

> Let us keep the crew.
>
> ```scheme keep
> (define crew (listof symbol)
>   (list 'driver 'fixer 'lookout))
> ```

```text
crew : (listof symbol acyclic) ! pure
```

We wrote `(listof symbol)` and FX-26 wrote back `(listof symbol acyclic)`. The short form means the long one.

> Who is first?
>
> ```scheme
> (car crew)
> ```

```text
driver : symbol ! (read (globals crew))
```

The `driver`. `car` gives the first member of a list.

> And everyone else?
>
> ```scheme
> (cdr crew)
> ```

```text
(fixer lookout) : (listof symbol acyclic) ! (read (globals crew))
```

`(fixer lookout)`. `cdr` gives the rest of a list, which is a list again.

> What is `(car (cdr crew))`?
>
> ```scheme
> (car (cdr crew))
> ```

```text
fixer : symbol ! (read (globals crew))
```

The `fixer`: the first of the rest.

> What is `(cdr (cdr (cdr crew)))`?
>
> ```scheme
> (cdr (cdr (cdr crew)))
> ```

```text
() : (listof symbol acyclic) ! (read (globals crew))
```

`()`, the list with nobody in it. It is still a `(listof symbol acyclic)`. An empty crew is a crew.

> How do we write the empty list ourselves?

`nil`.

> How do we ask whether a list is empty?
>
> ```scheme
> (null? crew)
> (null? (cdr (cdr (cdr crew))))
> ```

```text
#f : bool ! (read (globals crew))
#t : bool ! (read (globals crew))
```

With `null?`.

> The crew needs a safecracker.
>
> ```scheme
> (cons 'safecracker crew)
> ```

```text
(safecracker driver fixer lookout) : (pairof symbol (listof symbol acyclic) acyclic) ! (read (globals crew))
```

`cons` puts one more on the front.

> That is not the type we expected.

It is better. A `(pairof symbol (listof symbol acyclic) acyclic)` is a *pair*: a first thing, a `symbol`, and a rest, a list of symbols. A pair is a list that is certainly not empty.

> Will a pair do where a list is wanted?
>
> ```scheme
> (the (listof symbol) (cons 'safecracker crew))
> ```

```text
(safecracker driver fixer lookout) : (listof symbol acyclic) ! (read (globals crew))
```

Yes. Knowing more never hurts.

> Did `cons` change the crew?
>
> ```scheme
> (cons 'safecracker crew)
> crew
> ```

```text
(safecracker driver fixer lookout) : (pairof symbol (listof symbol acyclic) acyclic) ! (read (globals crew))
(driver fixer lookout) : (listof symbol acyclic) ! (read (globals crew))
```

No. `cons` made a new pair whose rest *is* the old crew. The old crew is as it was. Remember the word `acyclic`: nobody changes this list.

> How is a list of one built from nothing?
>
> ```scheme
> (cons 'fixer nil)
> ```

```text
(fixer) : (pairof symbol (listof symbol acyclic) acyclic) ! pure
```

By putting one on the front of `nil`.

> Then what is `(list 'driver 'fixer 'lookout)`, really?
>
> ```scheme
> (cons 'driver (cons 'fixer (cons 'lookout nil)))
> ```

```text
(driver fixer lookout) : (pairof symbol (pairof symbol (pairof symbol (listof symbol acyclic) acyclic) acyclic) acyclic) ! pure
```

Three `cons`es and a `nil`. And the type, which forgets nothing, says so: a pair whose rest is a pair whose rest is a pair.

### The Third Law

*A list is `nil`, or it is a pair: a first thing, and the rest of the list.
`car` gives the first thing. `cdr` gives the rest.*

> May the lookout bring a number?
>
> ```scheme
> (list 'driver 'fixer 7)
> ```

```text
fixpt: a symbol is expected here, and this is a int
```

No. A `(listof symbol …)` holds symbols. Every member of a list has the list's one type.

> Then how do we keep each one's cut of the take?
>
> ```scheme keep
> (define cuts (listof int) (list 200 200 100))
> ```

```text
cuts : (listof int acyclic) ! pure
```

In a list of its own, of another type.

> Can there be a list of lists?
>
> ```scheme
> (list crew (list 'inside-man))
> ```

```text
((driver fixer lookout) (inside-man)) : (listof (listof symbol acyclic) acyclic) ! (read (globals crew))
```

Certainly. Read the type from the inside out: a list of lists of symbols.

> Here is a procedure.
>
> ```scheme keep
> (define second (-> ((listof symbol)) symbol)
>   (lambda (xs) (car (cdr xs))))
> ```

```text
second : (subr pure ((listof symbol acyclic)) symbol) ! pure
```

It takes a list of symbols and gives its second member. It is pure when called: it looks at no global, only at what it is given.

> Is taking a list apart not a kind of looking?

It is, and FX-26 knows it. But an `acyclic` list never changes, so no look at it can ever come out differently, and nobody needs to be told. Chapter 8 has lists that are not so calm.

> What is `(second crew)`?
>
> ```scheme
> (second crew)
> ```

```text
fixer : symbol ! (read (globals crew second))
```

The `fixer`.

> What is `(second (list 'driver))`?
>
> ```scheme
> (second (list 'driver))
> ```

```text
 : symbol ! (read (globals second))
! evaluation failed: car or cdr of a non-pair
```

There is no answer.

> But it checked! There is a type and an effect, and then nothing.

It checked because `(list 'driver)` is a list of symbols, and that is all `second` asked for. The type `symbol` says what kind of answer there is, *if* there is one. Here there was nobody second, and the run failed.

> So the checker does not promise an answer.

It promises that no answer will be the wrong kind of thing, and that no job takes more than its type says. A failure takes nothing; it only stops.

> Could `second` have asked for a list long enough?

It could have asked for a `pairof` whose rest is a `pairof`. Most procedures do not bother; they ask `null?` first. We shall do that all through the next chapter.

> Is this a list?
>
> ```scheme
> (cons 'driver 'fixer)
> ```

```text
(driver . fixer) : (pairof symbol symbol acyclic) ! pure
```

No. It is a pair, but its rest is a `symbol` and not a list. A pair is only two things, side by side. It is a list when its rest is one.

> What are `length`, `append` and `reverse` for?
>
> ```scheme
> (length crew)
> (append crew (list 'inside-man))
> (reverse crew)
> ```

```text
3 : nat ! (read (globals crew))
(driver fixer lookout inside-man) : (listof symbol acyclic) ! (read (globals crew))
(lookout fixer driver) : (listof symbol acyclic) ! (read (globals crew))
```

Counting a list, joining two, and turning one around. They come with FX-26. (A count is a `nat`: it is never less than nothing.)

> Could we have written them ourselves?

Not yet. `length` must look at a list of any length at all, so it must do the same thing again, and again, until the list runs out.

> And can it be sure the list runs out?

That is the right question. Turn the page.
