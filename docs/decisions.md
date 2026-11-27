dataclass for cards
- Tuple: no control, cannot read color or number separately
- Plain class: works but need to write al ot of functions
- NamedTuple: immutable and readable but difficult to validate
- @dataclass(frozen=True): readable, immutable, comparable, hashable, easy to validate