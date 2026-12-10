class Card:
    RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    SUITS = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
    
    def __init__(self, rank: str, suit: str):
        self.rank = rank
        self.suit = suit
        self.value = self.RANKS.index(rank)
        
class Hand:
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
        
    def __init__(self, cards: list):
        if len(cards) != 5:
            raise ValueError("Not")
        
        self.cards = cards.sort(key = lambda x: x.value, reverse = True)
        self.hand_type, self.tie_breaker = self._evalute_hand()
        self.hand_rank = self.HAND_RANKINGS.index(self.hand_type)
    
    def _is_flush(self):
        # 
        return len(set(card.suit for card in self.cards)) == 1
    
    def _is_straight(self):
        # [1, 2, 3, 4, 5]
        values = [card.value for card in self.cards].sort()
        if values[4] - values[0] == 4:
            return values[4]
        if self.cards == [0, 1, 2, 3, 12]:
            return 3
        return None
    
    def _evalute_hand(self):
        value_counts = {}
        # {4: 4, 5: 1}
        for card in self.cards:
            value_counts[card] = value_counts.get(card, 0) + 1
        
        # sorted by count
        # {2: 4, 8: 1}}
        sorted_counts = value_counts.items().sort(key = lambda x: (x[1], x[0]), reverse = True)
        
        # [4, 1]
        counts = [count for _, count in sorted_counts.items()]
        # [2, 8]
        tie_breaker = [value for value, _ in sorted_counts.items()]
        
        is_flush = self.is_flush()
        is_straight = self._is_straight()
        
        if is_flush and is_straight:
            return 'Straight Flush', is_straight
        if counts == [4, 1]:
            return 'Four of a Kind', tie_breaker