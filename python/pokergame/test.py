class Card:
    """A single card"""
    RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    SUITS = ['H', 'D', 'C', 'S']
    
    def __init__(self, rank, suit):
        if rank == 'JOKER':
            self.rank = None
            self.suit = None
            self.value = -1
            return
        
        if rank not in self.RANKS:
            raise ValueError('Invalid Rank')
        if suit not in self.SUITS:
            raise ValueError('Invalid Suit')
        
        self.rank = rank
        self.suit = suit
        self.value = self.RANKS.index(rank) 
    
    def __repr__(self):
        if self.value == -1:
            return 'JOKER'
        return f'{self.rank}{self.suit}'
    
class PokerHand:
    """A poker hand of 5 cards"""
    
    HAND_RANKINGS = {
        'Straight Flush': 8,
        'Four of a Kind': 7,
        'Full House': 6,
        'Flush': 5,
        'Straight': 4,
        'Three of a Kind': 3,
        'Two Pair': 2,
        'One Pair': 1,
        'High Card': 0
    }
        
    def __init__(self, cards):
        if len(cards) != 5:
            raise ValueError('Need 5 cards')
        # List of cards in descending order
        self.cards = sorted(cards, key = lambda x: x.value, reverse = True)
        # Check for Jokers
        self.has_joker = False
        for card in self.cards:
            if card.value == -1:
                self.has_joker = True
                break
        self.hand_type, self.tie_breaker = self._evaluate_hand()
        self.hand_rank = self.HAND_RANKINGS[self.hand_type]    
    
    def _get_suit_counts(self):
        counts = {}
        for card in self.cards:
            counts[card.suit] = counts.get(card.suit, 0) + 1
        return counts
    
    def _is_flush(self):
        """Returns the tie breaker list"""
        if self.has_joker:
            suit_counts = self._get_suit_counts()
            if list(suit_counts.values()) == [4, 1]:
                values = sorted([card.value for card in self.cards], reverse = True)
                values.pop()
                for i in range(12, -1, -1):
                    if i not in values:
                        values.append(i)
                        return sorted(values, reverse = True)
                
        if len(set(card.suit for card in self.cards)) == 1:
            return [card.value for card in self.cards]
        
    def _is_straight(self):
        values = sorted([card.value for card in self.cards], reverse = True)
        values.pop()
        if self.has_joker:
            if values == list(range(self.cards[3].value, self.cards[3].value + 4)) and self.cards[0].value != 12:
                return self.cards[0].value + 1
            elif values == list(range(self.cards[3].value, self.cards[3].value + 4)) and self.cards[0].value == 12:
                return 12
            elif (values[0] - 2) * 5 - sum(values) in list(range(values[3], values[0] - 1)):
                return self.cards[0].value
        
        if values == list(range(self.cards[4].value, self.cards[4].value + 5)):
            return self.cards[0].value
        
        # Special case for 5 high straight
        if values == [12, 3, 2, 1, 0]:
            return 3

        return None
    
    def _evaluate_hand(self) -> tuple[str, list]:
        """
        Calculate the rank of the hand as well as the tie breaker. Tie breaker is the largest value
        card sorted by frequency.
        """
        is_flush = self._is_flush()
        is_straight = self._is_straight()
        # Map of value to count
        values = {}
        for card in self.cards:
            values[card.value] = values.get(card.value, 0) + 1
        
        sorted_groups = sorted(values.items(), key = lambda x: (x[1], x[0]), reverse = True)

        counts = [count for count, _ in sorted_groups]
        tie_breaker = [value for _, value in sorted_groups]

        if is_flush and is_straight:
            return ('Straight Flush', is_straight)
        if counts == [4, 1]:
            return ('Four of a Kind', tie_breaker)
        if counts == [3, 2]:
            return ('Full House', tie_breaker)
        if is_flush:
            return ('Flush', [card.value for card in self.cards])
        if is_straight:
            return ('Straight', is_straight)
        if counts == [3, 1, 1]:
            return ('Three of a Kind', tie_breaker)
        if counts == [2, 2, 1]:
            return ('Two Pair', tie_breaker)
        if counts == [2, 1, 1, 1]:
            return ('One Pair', tie_breaker)

        return ('High Card', [card.value for card in self.cards])

    def __repr__(self):
        hand = ' '.join([str(card) for card in self.cards])
        return f"{self.hand_type}: {hand}"
    
    def __lt__(self, other):
        if self.hand_rank != other.hand_rank:
            return self.hand_rank < other.hand_rank
        
        return self.tie_breaker < other.tie_breaker
    
    def __gt__(self, other):
        if self.hand_rank != other.hand_rank:
            return self.hand_rank > other.hand_rank
        
        return self.tie_breaker > other.tie_breaker
    
    def __eq__(self, other):
        return self.hand_rank == other.hand_rank and self.tie_breaker == other.tie_breaker
    
def parse_card(card):
    if card == 'JOKER':
        return Card('JOKER', None)
    
    return Card(card[:-1], card[-1])

def parse_hand(cards: str):
    cards_list = cards.strip().split()
    hand = [parse_card(card) for card in cards_list]
    return PokerHand(hand)
    
if __name__ == '__main__':
    c1 = parse_hand('AH 2H 3H 4H 5H')
    c2 = parse_hand('7C 3S KH QH JD')
    print(c1)
    print(c2)
    
    print(c1 > c2)
    print(c1 < c2)
    
    c3 = parse_hand('AH 2H 3H 4H JOKER')
    print(c3)