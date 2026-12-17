# 1. What You Get, and What It Took

> What is `5`?

A number.

> What does FX-26 say it is?
>
> ```scheme
> 5
> ```

```text
5 : int ! pure
```

It says three things, and it always says three things.

> What is the first thing?

`5`, the *value*. It is what we get.

> What is the second thing, after the colon?

`int`, the *type*. It is the kind of thing we get.

> And the third thing, after the bang?

`pure`, the *effect*. It is what it took to get it.

> What did it take to get `5`?

Nothing. That is what `pure` means: nothing was read, nothing was written, nothing was made, and nobody will ever know we asked.

> Is this a number?
>
> ```scheme
> 'crowbar
> ```

```text
crowbar : symbol ! pure
```

No. It is a `symbol`: a name, and nothing but a name. The quote keeps FX-26 from asking what the name stands for.

> What is the effect of `'crowbar`?

`pure`. We only wrote a name down.

> What are these?
>
> ```scheme
> "the vault"
> #\v
> #t
> #f
> ```

```text
"the vault" : string ! pure
#\v : char ! pure
#t : bool ! pure
#f : bool ! pure
```

A `string`, a `char`, and the two `bool`s.

> And this?
>
> ```scheme
> #u
> ```

```text
#u : unit ! pure
```

The one value of type `unit`. It is what we get when there is nothing worth getting.

> Why would anyone want nothing worth getting?

Wait for chapter 4. Somebody is going to open a vault, and what matters will be what it took.

> What is `(* 6 7)`?
>
> ```scheme
> (* 6 7)
> ```

```text
42 : int ! pure
```

Forty-two. The procedure comes first, then what it is given, all inside one pair of parentheses.

> And `(- 10 (* 2 3))`?
>
> ```scheme
> (- 10 (* 2 3))
> ```

```text
4 : int ! pure
```

Four. The inside is worked out first.

> What is the type of `(+ 2 3)`?
>
> ```scheme
> (+ 2 3)
> ```

```text
5 : (nat 5) ! pure
```

`(nat 5)`: a natural number, and that natural number is five. FX-26 sometimes knows more than `int`.

> Is a `(nat 5)` an `int`?
>
> ```scheme
> (the int (+ 2 3))
> ```

```text
5 : int ! pure
```

Yes. `(the T e)` says "`e`, and I expect a `T`". Whatever is a `(nat 5)` will do where an `int` is expected.

> What is `(+ 2 'crowbar)`?
>
> ```scheme
> (+ 2 'crowbar)
> ```

```text
fixpt: argument 2 is a symbol, where a int is expected
```

It is nothing. There is no value, so there is no type and no effect either.

> Did FX-26 try to add them and fail?

No. It never tried. It *checked* first, and a program that does not check does not run.

> What is `(< 2 3)`?
>
> ```scheme
> (< 2 3)
> (= 2 3)
> ```

```text
#t : bool ! pure
#f : bool ! pure
```

True, and then false.

> What is `(if (< 2 3) 'early 'late)`?
>
> ```scheme
> (if (< 2 3) 'early 'late)
> ```

```text
early : symbol ! pure
```

`early`. The test was true, so `if` gives its second part. Had it been false, the third.

> Can the two answers of an `if` be different kinds of thing?
>
> ```scheme
> (if (< 2 3) 'early 9)
> ```

```text
fixpt: the branches are a symbol and a int
```

Not like this. Whichever way the test goes, we must know what we are getting. (There is a way to say "one of these", and it is in chapter 7.)

### The First Law

*Every expression has a value, a type and an effect:
what you get, what kind of thing it is, and what it took.*

> Now, a name of our own.
>
> ```scheme keep
> (define take int 500)
> ```

```text
take : int ! pure
```

`define` gives a name, then the type we promise, then the value. FX-26 answers with the name and the type it now has.

> What did defining `take` cost?

`pure`. It cost nothing to work out `500`.

> What is `take`?
>
> ```scheme
> take
> ```

```text
500 : int ! (read (globals take))
```

`500`, an `int`. But look at what it took.

> It took `(read (globals take))`. What is that?

Our first real effect. To learn what `take` is, somebody had to *look*. The name `take` is a place where a value is kept, and we read that place.

> Why is looking worth mentioning?

Because what is kept there could change. An answer that depends on looking is only as good as the last look.

> What does `(* take 2)` take?
>
> ```scheme
> (* take 2)
> ```

```text
1000 : int ! (read (globals take))
```

The same look. Multiplying costs nothing more.

> What is this?
>
> ```scheme
> (lambda ((n int)) (* n 2))
> ```

```text
#<native-closure 2 fields 0 bytes> : (subr pure (int) int) ! pure
```

A procedure that takes an `int` named `n` and gives back twice as much. Its value is not much to look at.

> Its type is more interesting. Read it aloud.

`(subr pure (int) int)`: a subroutine which, when called, has the effect `pure`, takes one `int`, and gives an `int`.

> There are two `pure`s on that line.

There are. The one inside the type is what *calling* the procedure will take. The one after the bang is what *making* it took.

> What does making a procedure take?

Nothing. A plan is not a job.

> Let us give it a name.
>
> ```scheme keep
> (define double (subr pure (int) int)
>   (lambda (n) (* n 2)))
> ```

```text
double : (subr pure (int) int) ! pure
```

Now that the type is written down first, the `lambda` need not say that `n` is an `int`. It is checked *against* the type.

> What is `(double 21)`?
>
> ```scheme
> (double 21)
> ```

```text
42 : int ! (read (globals double))
```

`42`, and it took one look, to find out what `double` is.

> Is there a shorter way to write `(subr pure (int) int)`?
>
> ```scheme keep
> (define triple (-> (int) int)
>   (lambda (n) (* n 3)))
> ```

```text
triple : (subr pure (int) int) ! pure
```

`(-> (int) int)`. The arrow is for procedures that are pure when called, and FX-26 prints the long form back.

> What is `(double 'crowbar)`?
>
> ```scheme
> (double 'crowbar)
> ```

```text
fixpt: argument 1 is a symbol, where a int is expected
```

Nothing, again. And notice who complained: not `*`, deep inside `double`, but the call, right where the mistake was made.

> The crew has four members.
>
> ```scheme keep
> (define crew-size int 4)
> ```

```text
crew-size : int ! pure
```

Four it is.

> Here is a procedure for an even split of the take.
>
> ```scheme
> (define share (-> (int) int)
>   (lambda (loot) (quotient loot crew-size)))
> ```

```text
fixpt: `share` is declared a (subr pure (int) int): a (subr pure (int) int) is expected here, and this is a (subr (read (globals crew-size)) (int) int)
  beyond what is expected, it has (read (globals crew-size))
```

It is refused!

> But why? It only divides.

It divides by `crew-size`, and to know `crew-size` it must look. We promised, with that arrow, a procedure that is pure when called. This one is not.

> What does the message say `share` really is?

A `(subr (read (globals crew-size)) (int) int)`. The look has moved *inside the type*, to where the first `pure` used to be.

> Then let us say so.
>
> ```scheme
> (define share (subr (read (globals crew-size)) (int) int)
>   (lambda (loot) (quotient loot crew-size)))
> (share take)
> ```

```text
share : (subr (read (globals crew-size)) (int) int) ! pure
125 : int ! (read (globals crew-size share take))
```

Now it checks. Defining `share` is pure. *Calling* it takes three looks: at `share`, at `take`, and, from inside, at `crew-size`.

> The effect waited in the type until the call.

Yes. It is called a *latent* effect. It is the part of the job written into the plan.

> Must we always find and list every global ourselves?
>
> ```scheme keep
> (define* share (-> (int) int)
>   (lambda (loot) (quotient loot crew-size)))
> ```

```text
share : (subr (read (globals crew-size)) (int) int) ! pure
```

No. `define*` finds the globals the body looks at and adds them to the type for us. We say the rest.

> So the star does the looking for looks.

And only for looks. Everything else a procedure does, we will have to say ourselves.

> What is `(share (double take))`?
>
> ```scheme
> (share (double take))
> ```

```text
250 : int ! (read (globals crew-size double share take))
```

`250`: twice the take, split four ways. Four looks.

### The Second Law

*Making a procedure is pure.
What it will do waits in its type, and is paid for where it is called.*

> Is that all there is to an effect? Looking at names?

It is the smallest one there is. Rest a while. The next chapter has a crew in it.
