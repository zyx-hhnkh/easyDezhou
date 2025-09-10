
import random
from debug_logger import log_info, log_debug, log_exception

class Card:
    def __init__(self, number, suit):
        # 移除创建卡牌的日志输出
        self.number = number
        self.suit = suit

class hand_cards:
    def __init__(self, card1:Card, card2:Card):
        # 移除创建手牌的日志输出
        self.cards = [card1, card2]
    
    def __str__(self):
        return f"{[(c.number, c.suit) for c in self.cards]}"

class All_Cards:
    def __init__(self):
        # 移除初始化牌堆的日志输出
        self.count=52
        self.cards = []
        for suit in ['Hearts', 'Diamonds', 'Clubs', 'Spades']:
            for num in range(1, 14): 
                self.cards.append(Card(num, suit))
        random.shuffle(self.cards)
        self.cur=0
