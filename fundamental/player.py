from .card import Card, hand_cards, All_Cards
from debug_logger import log_info, log_debug, log_exception




class player:
    def __init__(self, name, money, hand_cards=None, Is_computer=False):
        with log_exception(f"创建玩家 {name}"):
            self.name = name
            self.Is_computer = Is_computer
            self.hand = hand_cards if hand_cards is not None else []
            self.money = money
            log_info(f"玩家创建成功: {name}, 资金: {money}, 电脑: {Is_computer}")

    def add_card(self, hand_cards):
        with log_exception(f"玩家 {self.name} 添加手牌"):
            self.hand = hand_cards
            log_debug(f"玩家 {self.name} 手牌更新: {self.hand}")
    
    def add_money(self, money):
        with log_exception(f"玩家 {self.name} 资金变动"):
            old_money = self.money
            self.money += money
            if self.money < 0:
                log_warning(f"{self.name} 破产!")
                self.money = 0
            log_info(f"玩家 {self.name} 资金变动: {old_money} -> {self.money}")

    
