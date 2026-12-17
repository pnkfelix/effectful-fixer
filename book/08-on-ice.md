# 8. On Ice

> Three of the crew, waiting in the alley.
>
> ```scheme keep
> (define line (listof symbol @alley)
>   (list 'ozzie 'kim 'vera))
> ```

```text
line : (listof symbol @alley) ! (alloc @alley)
```

A list, but not like the lists we know. This one is at `@alley`, a region of the ordinary kind, like `@vault`. And making it was not pure: `(alloc @alley)`.

> What difference does a region make to a list?
>
> ```scheme
> (car line)
> ```

```text
ozzie : symbol ! (maxeff (read @alley) (read (globals line)))
```

Looking at it is now a `(read @alley)`.

> Why?
>
> ```scheme keep
> (set-car! line 'mole)
> ```

```text
#u : unit ! (maxeff (write @alley) (read (globals line)))
```

Because it can change. `set-car!` puts something new at the front of a pair. `(write @alley)`.

> ```scheme
> line
> ```

```text
(mole kim vera) : (listof symbol @alley) ! (read (globals line))
```

The mole has taken Ozzie's place. The pairs of this list are cells.

> Can we do that to our old crew?
>
> ```scheme
> (define crew (listof symbol) (list 'driver 'fixer 'lookout))
> (set-car! crew 'mole)
> ```

```text
crew : (listof symbol acyclic) ! pure
fixpt: this writes frozen data, whose region is `const`
```

No. "This writes frozen data." An `acyclic` list is on ice: nobody writes it, ever. That is why reading one was never an effect.

> Count the alley.
>
> ```scheme
> (define count-alley (subr (read @alley) ((listof symbol @alley)) int)
>   (letrec ((go (subr (read @alley) ((listof symbol @alley)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ 1 (go (cdr xs)))))))
>     go))
> ```

```text
fixpt: `go` is declared a (subr (read @alley) ((listof symbol @alley)) int): a (subr (read @alley) ((listof symbol @alley)) int) is expected here, and this is a (subr (maxeff (read @alley) spin) ((listof symbol @alley)) int)
  beyond what is expected, it has spin; it may not end: nothing smaller, or related, is passed by the call of `go` in `go` (a part of a list that may be written is no smaller: it may be cyclic)
```

Refused! We said `(read @alley)`, and that was right, and it was not enough.

> "A part of a list that may be written is no smaller: it may be cyclic." What is cyclic?

A list that goes round. Watch.

> ```scheme keep
> (set-cdr! (cdr (cdr line)) line)
> ```

```text
#u : unit ! (maxeff (read @alley) (write @alley) (read (globals line)))
```

`(cdr (cdr line))` is the last pair, the one holding `vera`. `set-cdr!` changes its rest. Its rest was `nil`. Now its rest is the whole line.

> So after `vera` comes…

The `mole`. Then `kim`. Then `vera`. Then the `mole`.

> ```scheme
> line
> (car (cdr (cdr (cdr line))))
> ```

```text
#0=(mole kim vera . #0#) : (listof symbol @alley) ! (read (globals line))
mole : symbol ! (maxeff (read @alley) (read (globals line)))
```

FX-26 prints it as well as anyone could: `#0=` marks a spot and `#0#` says "and here we are back at it". Three steps down the line, and we are at the front again.

> What would `count-alley` have done with that?

`1 +` `1 +` `1 +` `1 +` … for ever. The checker was right to refuse. We may write it if we say `spin`.

> ```scheme
> (define count-alley (subr (maxeff (read @alley) spin) ((listof symbol @alley)) int)
>   (letrec ((go (subr (maxeff (read @alley) spin) ((listof symbol @alley)) int)
>              (lambda (xs)
>                (if (null? xs)
>                    0
>                    (+ 1 (go (cdr xs)))))))
>     go))
> ```

```text
count-alley : (subr (maxeff (read @alley) spin) ((listof symbol @alley)) int) ! pure
```

Accepted, and not to be called on `line` by anyone in a hurry.

> How did a list come to hold itself? In chapter 3 we said a thing built from what was there before cannot.

It was not built that way. It was built, and *then written*. Every cycle in every piece of data is made by a write that comes after the making.

> So no writes, no cycles.

And that is the whole meaning of the word `acyclic`: this was built and never written, so it has no cycles, so walking it ends.

> We have some good procedures: `count`, `each`, `fold`. Here is `count` again, from chapter 6.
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

Pure, for a list of anything.

> Does it work on the alley?
>
> ```scheme
> (count line)
> ```

```text
fixpt: argument 1 is a (listof symbol @alley), where a (listof symbol acyclic) is expected
```

No. It asks for an `acyclic` list. `line` is not one, and for good reason.

> Then there are two worlds: lists we can change, and lists we can trust.

There is a door between them. It opens one way.

> ```scheme keep
> (define roster
>   (letfreeze r
>     (let ((xs (the (listof symbol r) (list 'ozzie 'kim 'vera))))
>       (begin (set-car! xs 'mole)
>              xs))))
> ```

```text
roster : (listof symbol const) ! pure
```

`letfreeze` is like `letregion`: it makes a private region `r`, and inside it we may build and write as we please. But this time the value *is* allowed out.

> In chapter 5, a value whose type mentioned `r` could never leave.

This one leaves with its `r` turned into `const`: the region of frozen things. Look at the type of `roster`: `(listof symbol const)`.

> And defining it was pure, though we wrote.

The writes were at `r`, and `r` is gone. The Seventh Law.

> ```scheme
> roster
> (car roster)
> ```

```text
(mole kim vera) : (listof symbol const) ! (read (globals roster))
mole : symbol ! (read (globals roster))
```

The mole is in it; the write happened. And `(car roster)` took only a look at the name. Reading frozen data is not an effect.

> Can we write it now?
>
> ```scheme
> (set-car! roster 'ozzie)
> ```

```text
fixpt: this writes frozen data, whose region is `const`
```

Never again.

> How can FX-26 be sure nobody kept a way in?

Because the only thing that came out of the `letfreeze` was its value, and its value came out frozen. Nothing else that knew `r` survived.

> What if something tries to survive?
>
> ```scheme
> (letfreeze r
>   (let ((c (the (ref int r) (new 0))))
>     (lambda () (set c 1))))
> ```

```text
fixpt: the value of `letfreeze r` could still write its region's data: its type is (subr (write r) () unit)
```

"The value of `letfreeze r` could still write its region's data." A procedure that writes `r` would be a key to the freezer. It may not leave.

> So `roster` is `const`. Is it `acyclic`?
>
> ```scheme
> (count roster)
> ```

```text
fixpt: argument 1 is a (listof symbol const), where a (listof symbol acyclic) is expected
```

No. `const` says it will not change from now on. It does not say what was done to it before the door shut. We did write it.

> But we only changed a name. We made no cycle.

We know that. The type knows only that there were writes.

> Is there a frozen list with a cycle in it?
>
> ```scheme keep
> (define ring
>   (letfreeze r
>     (let ((xs (the (listof symbol r) (list 'north 'east 'south 'west))))
>       (begin (set-cdr! (cdr (cdr (cdr xs))) xs)
>              xs))))
> ```

```text
ring : (listof symbol const) ! pure
```

There is now. A patrol route: after west comes north.

> ```scheme
> ring
> ```

```text
#0=(north east south west . #0#) : (listof symbol const) ! (read (globals ring))
```

It goes round, and it will go round for ever, since nobody can write it again.

> What if the body of a `letfreeze` builds, and never writes?
>
> ```scheme
> (letfreeze r
>   (the (listof symbol r) (list 'ozzie 'kim 'vera)))
> ```

```text
(ozzie kim vera) : (listof symbol acyclic) ! pure
```

Then FX-26 has seen for itself that there was no write, and the value comes out not merely `const` but `acyclic`.

> So `acyclic` is `const`, and better.

Frozen, and never written at all. Every `acyclic` thing is `const`. Not the other way round.

### The Tenth Law

*What is frozen is never written again, so reading it takes nothing.
What was never written has no cycles, so walking it ends.*

> Poor `roster`. Frozen, harmless, three long, and `count` will not take it.

There is one more door. We can *look*.

> ```scheme
> (acyclic roster
>   (ok (count ok))
>   -1)
> ```

```text
3 : int ! (read (globals count roster))
```

`(acyclic e (x body) otherwise)` examines `e` as the program runs. If there is no cycle in it, `body` is done, with `x` naming the very same thing at a better type. If there is one, `otherwise`.

> Why does the check need a new name?

Because `roster` is still a `(listof symbol const)`, as it was declared. `ok` is the same list, known to be `acyclic`.

> And the patrol route?
>
> ```scheme
> (acyclic ring
>   (ok (count ok))
>   -1)
> ```

```text
-1 : int ! (read (globals count ring))
```

`-1`. It does go round.

> Can we look at `line` that way, in the alley?

No. The look is only for frozen things. `line` is not frozen: someone could tie it in a knot the moment after we looked, and the look would have proved nothing.

> So the order is: build, freeze, and then trust.

Write while it is yours alone. Freeze it when you hand it over. After that everybody may read it, in any order, at any time, and nobody need say so.

> In any order, and at any time. That is the second time we have heard that.

We shall hear it once more, in chapter 10, when the whole crew works at once. But first somebody has to learn to leave in a hurry.
