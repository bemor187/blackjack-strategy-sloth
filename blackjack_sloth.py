"""Blackjack Strategy Sloth: Hi-Lo card counting, basic strategy and simulation.

Pure Python 3, standard library only. Game logic lives in functions with no
input() calls; only main() talks to the user.
"""

from __future__ import annotations

import random

DEFAULT_DECKS = 6
CARD_VALUES = {
    "A": 11,
    "2": 2,
    "3": 3,
    "4": 4,
    "5": 5,
    "6": 6,
    "7": 7,
    "8": 8,
    "9": 9,
    "10": 10,
    "J": 10,
    "Q": 10,
    "K": 10,
    "T": 10,
}
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]


def normalize_card(card) -> str:
    """Return the canonical rank text for a card such as 'k', 10 or 'A'."""
    if isinstance(card, int):
        if card == 1 or card == 11:
            return "A"
        if card == 10:
            return "10"
        if 2 <= card <= 9:
            return str(card)
        raise ValueError(f"invalid card: {card!r}")
    text = str(card).strip().upper()
    aliases = {"11": "A", "1": "A", "0": "10"}
    text = aliases.get(text, text)
    if text not in CARD_VALUES:
        raise ValueError(f"invalid card: {card!r}")
    return text


def card_value(card) -> int:
    """Blackjack value of one card, with an ace counted as 11."""
    return CARD_VALUES[normalize_card(card)]


def hi_lo_value(card) -> int:
    """Hi-Lo count value: 2-6 = +1, 7-9 = 0, 10/J/Q/K/A = -1."""
    rank = normalize_card(card)
    if rank in ("2", "3", "4", "5", "6"):
        return 1
    if rank in ("7", "8", "9"):
        return 0
    return -1


def true_count(running_count: float, decks_remaining: float) -> float:
    """Running count divided by decks remaining (never below 0.5)."""
    decks = max(float(decks_remaining), 0.5)
    return running_count / decks


def hand_value(cards) -> tuple[int, bool]:
    """Return (best total, is_soft) for a list of cards."""
    total = 0
    aces = 0
    for card in cards:
        rank = normalize_card(card)
        if rank == "A":
            aces += 1
        total += CARD_VALUES[rank]
    soft = aces > 0
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
        soft = aces > 0
    return total, soft


def _dealer_bucket(dealer_up) -> int:
    """Dealer upcard value with ace as 11."""
    return card_value(dealer_up)


def _is_pair(player_cards) -> bool:
    if len(player_cards) != 2:
        return False
    return card_value(player_cards[0]) == card_value(player_cards[1])


def _hard_strategy(total: int, dealer: int) -> str:
    if total >= 17:
        return "stand"
    if 5 <= total <= 8:
        return "hit"
    if total == 9:
        return "double" if 3 <= dealer <= 6 else "hit"
    if total == 10:
        return "double" if 2 <= dealer <= 9 else "hit"
    if total == 11:
        return "double" if 2 <= dealer <= 10 else "hit"
    if total == 12:
        return "stand" if 4 <= dealer <= 6 else "hit"
    # 13-16
    return "stand" if 2 <= dealer <= 6 else "hit"


def _soft_strategy(total: int, dealer: int) -> str:
    if total >= 19:
        return "stand"
    if total == 18:
        if 3 <= dealer <= 6:
            return "double"
        if dealer in (2, 7, 8):
            return "stand"
        return "hit"
    if total == 17:
        return "double" if 3 <= dealer <= 6 else "hit"
    if total in (15, 16):
        return "double" if 4 <= dealer <= 6 else "hit"
    if total in (13, 14):
        return "double" if 5 <= dealer <= 6 else "hit"
    return "hit"


def _pair_strategy(rank: int, dealer: int) -> str | None:
    """Return the pair action, or None when the pair plays as a hard total."""
    if rank == 11:  # A-A
        return "split"
    if rank == 10:  # 10-10
        return "stand"
    if rank == 9:  # 9-9
        if dealer in (2, 3, 4, 5, 6, 8, 9):
            return "split"
        return "stand"
    if rank == 8:  # 8-8
        return "split"
    if rank == 7:  # 7-7
        return "split" if 2 <= dealer <= 7 else "hit"
    if rank == 6:  # 6-6
        return "split" if 2 <= dealer <= 6 else "hit"
    if rank == 4:  # 4-4
        return "split" if dealer in (5, 6) else "hit"
    if rank == 3 or rank == 2:  # 3-3, 2-2
        return "split" if 2 <= dealer <= 7 else "hit"
    return None  # 5-5 plays as hard 10


def basic_strategy(player_cards, dealer_up) -> str:
    """Basic strategy for multi-deck, dealer stands on soft 17, DAS allowed.

    Returns "hit", "stand", "double" or "split".
    """
    if not player_cards:
        raise ValueError("player_cards must not be empty")
    dealer = _dealer_bucket(dealer_up)
    cards = [normalize_card(c) for c in player_cards]

    if _is_pair(cards):
        pair_action = _pair_strategy(card_value(cards[0]), dealer)
        if pair_action is not None:
            return pair_action

    total, soft = hand_value(cards)
    if total > 21:
        return "stand"
    if soft:
        return _soft_strategy(total, dealer)
    return _hard_strategy(total, dealer)


def _make_shoe(decks: int, rng: random.Random) -> list[str]:
    shoe = [rank for _ in range(decks) for rank in RANKS]
    rng.shuffle(shoe)
    return shoe


def _draw(shoe: list[str], rng: random.Random, decks: int) -> str:
    if len(shoe) < 15:
        shoe[:] = _make_shoe(decks, rng)
    return shoe.pop()


def _play_hand(cards, dealer_up, shoe, rng, decks, can_double, can_split):
    """Play one hand with basic strategy; return (cards, bet_multiplier, done)."""
    bet = 1.0
    while True:
        total, soft = hand_value(cards)
        if not can_split:
            pair_check = False
        else:
            pair_check = len(cards) == 2 and card_value(cards[0]) == card_value(cards[1])
        action = basic_strategy(cards, dealer_up)
        if action == "double" and (not can_double or len(cards) != 2):
            action = "hit"
        if action == "split" and not pair_check:
            action = "hit" if total < 17 or soft else "stand"
        if action == "double":
            cards.append(_draw(shoe, rng, decks))
            bet = 2.0
            return cards, bet, "stand"
        if action == "split":
            return cards, bet, "split"
        if action == "hit":
            cards.append(_draw(shoe, rng, decks))
            total, _ = hand_value(cards)
            if total >= 21:
                return cards, bet, "stand"
            continue
        return cards, bet, "stand"


def _settle(player_hand, dealer_cards, dealer_natural):
    cards, bet, natural = player_hand
    total, _ = hand_value(cards)
    if total > 21:
        return -bet
    if natural:
        if dealer_natural:
            return 0.0
        return 1.5 * bet
    if dealer_natural:
        return -bet
    d_total, _ = hand_value(dealer_cards)
    if d_total > 21:
        return bet
    if total > d_total:
        return bet
    if total < d_total:
        return -bet
    return 0.0


def simulate(hands: int, decks: int = DEFAULT_DECKS, seed=None) -> dict:
    """Simulate flat-bet rounds with basic strategy and return results.

    Rules: 3:2 blackjack, doubles, splits once, dealer stands on soft 17.
    Returns wins, losses, pushes and net units per hand. A split hand
    counts as two separate hand outcomes.
    """
    if hands <= 0:
        raise ValueError("hands must be positive")
    rng = random.Random(seed)
    shoe = _make_shoe(decks, rng)
    wins = losses = pushes = 0
    net = 0.0
    for _ in range(hands):
        player_cards = [_draw(shoe, rng, decks), _draw(shoe, rng, decks)]
        dealer_cards = [_draw(shoe, rng, decks), _draw(shoe, rng, decks)]
        dealer_up = dealer_cards[0]
        player_natural = len(player_cards) == 2 and hand_value(player_cards)[0] == 21
        dealer_natural = len(dealer_cards) == 2 and hand_value(dealer_cards)[0] == 21

        # Hands to play: (cards, bet, natural, from_split, hit_aces_once)
        pending = [[player_cards, 1.0, player_natural, False]]
        finished = []
        splits = 0
        while pending:
            cards, bet, natural, from_split = pending.pop(0)
            if natural:
                finished.append((cards, bet, True))
                continue
            can_split = (
                len(cards) == 2
                and card_value(cards[0]) == card_value(cards[1])
                and splits < 1
            )
            can_double = len(cards) == 2 and not (from_split and card_value(cards[0]) == 11)
            result_cards, result_bet, action = _play_hand(
                cards, dealer_up, shoe, rng, decks, can_double, can_split
            )
            if action == "split":
                splits += 1
                rank = card_value(result_cards[0])
                first = [result_cards[0], _draw(shoe, rng, decks)]
                second = [result_cards[1], _draw(shoe, rng, decks)]
                if rank == 11:
                    # Split aces get one card each and no more.
                    finished.append((first, result_bet, False))
                    finished.append((second, result_bet, False))
                else:
                    pending.insert(0, [second, result_bet, False, True])
                    pending.insert(0, [first, result_bet, False, True])
            else:
                finished.append((result_cards, result_bet, False))

        any_live = any(hand_value(cards)[0] <= 21 for cards, _, _ in finished)
        if any_live and not (player_natural and len(finished) == 1):
            while True:
                total, soft = hand_value(dealer_cards)
                if total < 17 or (total == 17 and soft):
                    dealer_cards.append(_draw(shoe, rng, decks))
                else:
                    break
        elif any_live and player_natural and not dealer_natural:
            pass

        for cards, bet, natural in finished:
            outcome = _settle((cards, bet, natural), dealer_cards, dealer_natural)
            net += outcome
            if outcome > 0:
                wins += 1
            elif outcome < 0:
                losses += 1
            else:
                pushes += 1

    return {
        "hands": hands,
        "wins": wins,
        "losses": losses,
        "pushes": pushes,
        "net": net,
        "net_per_hand": net / hands,
    }


def _format_count(running: float, seen: int, decks: int) -> str:
    decks_left = max(decks - seen / 52.0, 0.5)
    true = true_count(running, decks_left)
    return (
        f"Running count: {running:+g} | True count: {true:+.2f} "
        f"(cards seen: {seen}, decks remaining: {decks_left:.2f})"
    )


def _parse_recommendation(tokens) -> tuple[list[str], str] | None:
    """Parse `p 10 6 d 9`; return (player_cards, dealer_card) or None."""
    lower = [t.lower() for t in tokens]
    if "p" not in lower or "d" not in lower:
        return None
    p_idx = lower.index("p")
    d_idx = lower.index("d", p_idx + 1)
    player = tokens[p_idx + 1 : d_idx]
    dealer_tokens = tokens[d_idx + 1 :]
    if len(player) < 2 or not dealer_tokens:
        return None
    return player, dealer_tokens[0]


def main() -> None:
    running = 0
    seen = 0
    decks = DEFAULT_DECKS
    print(
        f"Blackjack Strategy Sloth ({decks}-deck Hi-Lo, dealer stands on soft 17). "
        "Enter cards (e.g. 5 10 K A), p ... d ... for strategy, sim, reset, q."
    )
    while True:
        try:
            line = input("> ").strip()
        except EOFError:
            print()
            break
        if not line:
            continue
        tokens = line.split()
        first = tokens[0].lower()
        if first == "q":
            break
        if first == "reset":
            running = 0
            seen = 0
            print("Count reset.")
            continue
        if first == "sim":
            try:
                next_line = input("Number of hands: ").strip()
                hands = int(next_line)
                if hands <= 0:
                    raise ValueError
            except (EOFError, ValueError):
                print("Please give a positive number of hands.")
                continue
            result = simulate(hands, decks=decks, seed=None)
            print(
                f"Hands: {result['hands']} | Wins: {result['wins']} | "
                f"Losses: {result['losses']} | Pushes: {result['pushes']} | "
                f"Net: {result['net']:+.1f} units "
                f"({result['net_per_hand'] * 100:+.2f}% per hand)"
            )
            continue
        if first == "p":
            parsed = _parse_recommendation(tokens)
            if parsed is None:
                print("Use p <card> <card> ... d <card>, for example: p 10 6 d 9")
                continue
            player, dealer = parsed
            try:
                action = basic_strategy(player, dealer)
            except ValueError as exc:
                print(exc)
                continue
            print(f"Recommendation: {action}")
            continue
        try:
            cards = [normalize_card(t) for t in tokens]
        except ValueError as exc:
            print(exc)
            continue
        for card in cards:
            running += hi_lo_value(card)
            seen += 1
        print(_format_count(running, seen, decks))


if __name__ == "__main__":
    main()
