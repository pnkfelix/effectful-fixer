# The Laws

### The First Law

*Every expression has a value, a type and an effect:
what you get, what kind of thing it is, and what it took.*

### The Second Law

*Making a procedure is pure.
What it will do waits in its type, and is paid for where it is called.*

### The Third Law

*A list is `nil`, or it is a pair: a first thing, and the rest of the list.
`car` gives the first thing. `cdr` gives the rest.*

### The Fourth Law

*A procedure that may not end says `spin`.
To leave `spin` out, show what gets smaller.*

### The Fifth Law

*A procedure that finds itself by looking up a global may find anything.
A procedure that must find itself binds itself, with `letrec`.*

### The Sixth Law

*A cell lives at a region.
To make one is `alloc`, to look inside is `read`, to change it is `write`;
and every effect names the region, never the cell.*

### The Seventh Law

*What is done at a region that nothing outside can name
is nobody's business outside.*

### The Eighth Law

*When the body does not care, let the caller choose:
a type, a region, or an effect.*

### The Ninth Law

*Say every shape a thing may have.
Then every shape must be answered, and no other can arrive.*

### The Tenth Law

*What is frozen is never written again, so reading it takes nothing.
What was never written has no cycles, so walking it ends.*

### The Eleventh Law

*To leave by a door is `goto`. To mark a door that someone may use later is `comefrom`.
Both are at a region; shut the region, and nobody outside need know.*

### The Twelfth Law

*Two jobs may be done at once
when neither writes what the other reads or writes.*
