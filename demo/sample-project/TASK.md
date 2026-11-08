# Extend duration parsing

Add hours, case-insensitive units, and spaces between components to `parse_duration`.
Keep hours, minutes, and seconds in that order; each unit may occur once.
Accept nonnegative whole-number values and optional surrounding whitespace.

Examples: `1h` returns `3600`; `1H 2M 3S` returns `3723`.

Run `python3 -m unittest test_existing acceptance -v` after making the change.
The acceptance tests intentionally fail on this starter. Do not change the tests.
