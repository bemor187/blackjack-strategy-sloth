# Blackjack Strategy Sloth

Silly-named school project tool for Blackjack.

## Features
- Hi-Lo card counting (Running Count + True Count)
- Basic Strategy recommendations (multi-deck)
- Simulation mode to see win rates / approximate edge

## Run
```bash
python3 blackjack_sloth.py
```

Commands:
- Enter cards: `5 10 K A`
- `p 10 6 d 9` for a basic strategy recommendation
- `sim` then number of hands for simulation
- `reset`
- `q` to quit

## Test
```bash
python3 -m py_compile blackjack_sloth.py
python3 -m unittest discover -s tests -v
printf '5 10 K A\np 10 6 d 9\nsim\n2000\nq\n' | python3 blackjack_sloth.py
```
