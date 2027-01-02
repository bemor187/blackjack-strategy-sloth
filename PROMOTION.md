# Blackjack Strategy Sloth - build log

Silly-named school project tool for Blackjack: Hi-Lo card counting, basic strategy advice and a simulation mode, in one pure-Python file.

## 2027-01-02 - The tool the README described now exists

**What's new:** `blackjack_sloth.py` now implements Hi-Lo card counting (running and true count), multi-deck basic strategy recommendations, a simulation mode and a small CLI. A new test file covers it.

**How we got here:** The repo had a README but no code file. A `lane:freebuff` issue asked for the tool the README described, with tests. `python3 -m unittest discover -s tests -v` passed 14 tests.

**Interesting facts:** 14 unit tests pass; the tool uses only the Python standard library.

**Hook:** Card counting and basic strategy in a script named after a sloth.
