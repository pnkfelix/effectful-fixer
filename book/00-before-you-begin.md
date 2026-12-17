# Before You Begin

This is a book about FX-26, the language of [Fixpt](https://github.com/pnkfelix/fixpt). FX-26 is a language whose types say what code *does*, and not only what it gives back: what it reads and writes, whether it may run for ever, whether it may leave without returning. The book is about that one idea, taken slowly.

It is written as a conversation. On the left is a question. On the right is an answer. Cover the right-hand side, and try to answer before you look. The questions are easy at first, and they stay easy for exactly as long as you do not skip any.

You need to know very little: what a number is, what a list is, and that parentheses come in pairs. You do not need to know Lisp, or types, or what an effect is. If you do know them, some of what you know will turn out to be slightly different here, and the differences are the interesting part.

Every example was run. Where a box follows a program, it shows what `fixpt eval` printed for it, to the letter, except that the place of an error in its file is left out. That includes the refusals: a good half of what the checker has to teach is in what it says when it will not take a program, so the book goes out of its way to be refused.

To follow along, build Fixpt, put the program in a file, and ask:

```text
$ fixpt eval job.fx
```

There are twelve laws in the book. They are stated when they have been earned, and collected at the back. None of them is to be memorized. Each is only a short way of saying what the examples before it have already shown.

The crew you are about to meet are not good people. But their types are honest.
