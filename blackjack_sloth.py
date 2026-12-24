#!/usr/bin/env python3
"""
Blackjack Strategy Sloth - Full Hi-Lo Card Counter + Basic Strategy Trainer
For school project. Pure Python, no dependencies.
"""

import random
from collections import defaultdict

# Hi-Lo values
HILO = {
    '2': 1, '3': 1, '4': 1, '5': 1, '6': 1,
    '7': 0, '8': 0, '9': 0,
    '10': -1, 'J': -1, 'Q': -1, 'K': -1, 'A': -1
}

RANKS = ['2','3','4','5','6','7','8','9','10','J','Q','K','A']
SUITS = ['h','d','c','s']

class BlackjackTrainer:
    def __init__(self, num_decks=6):
        self.num_decks = num_decks
        self.reset()

    def reset(self):
        self.shoe = []
        for _ in range(self.num_decks):
            for r in RANKS:
                for s in SUITS:
                    self.shoe.append(r)
        random.shuffle(self.shoe)
        self.running_count = 0
        self.cards_seen = 0
        self.total_cards = self.num_decks * 52

    def true_count(self):
        remaining_decks = max(0.5, (self.total_cards - self.cards_seen) / 52.0)
        return self.running_count / remaining_decks

    def deal_card(self):
        if not self.shoe:
            self.reset()
        card = self.shoe.pop()
        self.running_count += HILO.get(card, 0)
        self.cards_seen += 1
        return card

    def hand_value(self, cards):
        total = 0
        aces = 0
        for c in cards:
            if c == 'A':
                aces += 1
                total += 11
            elif c in ['J','Q','K','10']:
                total += 10
            else:
                total += int(c)
        while total > 21 and aces:
            total -= 10
            aces -= 1
        return total, aces > 0

    def basic_strategy(self, player, dealer_up, can_double=True, can_split=True):
        total, soft = self.hand_value(player)
        dealer = 11 if dealer_up == 'A' else (10 if dealer_up in ['10','J','Q','K'] else int(dealer_up))
        pairs = len(set(player)) == 1 and len(player) == 2

        if pairs and can_split:
            rank = player[0]
            if rank == 'A' or rank == '8': return 'SPLIT'
            if rank in ['2','3','7'] and dealer <= 7: return 'SPLIT'
            if rank == '6' and 2 <= dealer <= 6: return 'SPLIT'
            if rank == '9' and dealer not in [7,10,11]: return 'SPLIT'
            if rank == '4' and dealer in [5,6]: return 'SPLIT'

        if soft:
            if total >= 20: return 'STAND'
            if total == 19: return 'STAND' if dealer != 6 else ('DOUBLE' if can_double else 'STAND')
            if total == 18:
                if dealer in [2,7,8]: return 'STAND'
                if dealer in [3,4,5,6]: return 'DOUBLE' if can_double else 'STAND'
                return 'HIT'
            if total == 17: return 'DOUBLE' if can_double and 3 <= dealer <= 6 else 'HIT'
            if total in [15,16]: return 'DOUBLE' if can_double and 4 <= dealer <= 6 else 'HIT'
            if total in [13,14]: return 'DOUBLE' if can_double and 5 <= dealer <= 6 else 'HIT'
            return 'HIT'

        if total >= 17: return 'STAND'
        if total <= 8: return 'HIT'
        if total == 9: return 'DOUBLE' if can_double and 3 <= dealer <= 6 else 'HIT'
        if total == 10: return 'DOUBLE' if can_double and dealer <= 9 else 'HIT'
        if total == 11: return 'DOUBLE' if can_double and dealer <= 10 else 'HIT'
        if 12 <= total <= 16:
            return 'STAND' if dealer <= 6 else 'HIT'
        return 'HIT'

    def simulate_hand(self):
        player = [self.deal_card(), self.deal_card()]
        dealer = [self.deal_card(), self.deal_card()]
        dealer_up = dealer[0]
        p_total, _ = self.hand_value(player)
        while True:
            action = self.basic_strategy(player, dealer_up)
            if action in ['STAND', 'DOUBLE']:
                break
            player.append(self.deal_card())
            p_total, _ = self.hand_value(player)
            if p_total > 21:
                break
        if p_total > 21:
            return 'lose', p_total, self.hand_value(dealer)[0]
        d_total, _ = self.hand_value(dealer)
        while d_total < 17:
            dealer.append(self.deal_card())
            d_total, _ = self.hand_value(dealer)
        if d_total > 21 or p_total > d_total:
            return 'win', p_total, d_total
        elif p_total < d_total:
            return 'lose', p_total, d_total
        else:
            return 'push', p_total, d_total

    def run_simulation(self, n_hands=10000):
        results = defaultdict(int)
        for _ in range(n_hands):
            res, _, _ = self.simulate_hand()
            results[res] += 1
        edge = (results['win'] - results['lose']) / n_hands
        return {
            'hands': n_hands,
            'wins': results['win'],
            'pushes': results['push'],
            'losses': results['lose'],
            'win_rate_pct': round(results['win'] / n_hands * 100, 2),
            'approx_edge_pct': round(edge * 100, 2)
        }

def interactive():
    print('=== Blackjack Strategy Sloth ===')
    print('Hi-Lo + Basic Strategy. Commands: cards like 5 10 K, sim, reset, q')
    decks = int(input('Decks (6): ') or 6)
    t = BlackjackTrainer(decks)
    while True:
        cmd = input('\n> ').strip().upper()
        if cmd in ['Q', 'QUIT']:
            break
        if cmd == 'SIM':
            n = int(input('Hands (10000): ') or 10000)
            print(t.run_simulation(n))
            t.reset()
            continue
        if cmd == 'RESET':
            t.reset()
            print('Reset')
            continue
        for c in cmd.replace(',', ' ').split():
            c = '10' if c in ['T', '10'] else c
            if c in HILO:
                t.running_count += HILO[c]
                t.cards_seen += 1
        print(f'RC: {t.running_count} | TC: {t.true_count():.2f} | Seen: {t.cards_seen}')

if __name__ == '__main__':
    interactive()
