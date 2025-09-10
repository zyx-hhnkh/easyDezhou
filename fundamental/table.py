from .card import hand_cards,Card, All_Cards
from .player import player
from debug_logger import log_info, log_debug, log_exception, log_warning

import random







class table:
    def __init__(self, BB, max_players):
        with log_exception("创建牌桌"):
            self.players = {}
            self.pot = [0]
            self.BB = BB
            self.max_players = max_players
            for i in range(1, max_players + 1):
                self.players[i] = None
            self.suit_card=All_Cards()
            self.flop = []
            self.turn = None
            self.river = None
            self.Now_SB = None
            log_info(f"牌桌创建成功: BB={BB}, 最大玩家={max_players}")

    def add_player(self, player, num=None):
        with log_exception(f"添加玩家 {player.name}"):
            if num is None:
                for i in range(1, self.max_players + 1):
                    if self.players[i] is None:
                        self.players[i] = player
                        log_info(f"玩家 {player.name} 分配到座位 {i}")
                        return i
            else:
                if num in self.players and self.players[num] is None:
                    self.players[num] = player
                    log_info(f"玩家 {player.name} 分配到指定座位 {num}")
                    return num
                else:
                    log_error(f"座位 {num} 已被占用或无效")
                    raise ValueError("Player number is already taken or invalid.")
    
    def remove_player(self, num):
        with log_exception(f"移除座位 {num} 的玩家"):
            if num in self.players and self.players[num] is not None:
                player_name = self.players[num].name
                self.players[num] = None
                log_info(f"玩家 {player_name} 从座位 {num} 移除")
                return True
            else:
                log_warning(f"座位 {num} 无效或已为空")
                print("Player number is invalid or already empty.")
                return False

    def get_empty_seat(self):
        empty_seats = [i for i in range(1, self.max_players + 1) if self.players[i] is None]
        log_debug(f"空座位: {empty_seats}")
        return empty_seats
    
    def __str__(self):
        return f"Table with {len(self.players)} players, Pot: {self.pot}, BB: {self.BB}, Max Players: {self.max_players}"
    
    def rdm_cards(self):
        # 移除洗牌的日志输出
        self.suit_card = All_Cards()
    
    def deal_cards_players(self):
        # 移除给玩家发牌的日志输出
        for seat, player in self.players.items():
            if player is not None:
                card1 = self.suit_card.cards[self.suit_card.cur]
                card2 = self.suit_card.cards[self.suit_card.cur + 1]
                player.hand = hand_cards(card1, card2)
                self.suit_card.cur += 2
    
    def deal_flop(self):
        # 移除发翻牌的日志输出
        self.suit_card.cur += 1
        self.flop = self.suit_card.cards[self.suit_card.cur : self.suit_card.cur + 3]
        self.suit_card.cur += 3
    
    def deal_turn(self):
        # 移除发转牌的日志输出
        self.suit_card.cur += 1
        self.turn = self.suit_card.cards[self.suit_card.cur]
        self.suit_card.cur += 1

    def deal_river(self):
        # 移除发河牌的日志输出
        self.suit_card.cur += 1
        self.river = self.suit_card.cards[self.suit_card.cur]
        self.suit_card.cur += 1
    
    def show_cards(self):
        # 移除显示公共牌的日志输出
        print("Flop:", [(c.number, c.suit) for c in self.flop])
        print("Turn:", (self.turn.number, self.turn.suit) if self.turn else "None")
        print("River:", (self.river.number, self.river.suit) if self.river else "None")
    
    def put_in_pot(self, player_num, amount):
        with log_exception(f"玩家 {player_num} 下注 {amount}"):
            if player_num in self.players and self.players[player_num] is not None:
                player = self.players[player_num]
                if player.money >= amount:
                    player.money -= amount
                    self.pot[-1] += amount
                    log_info(f"{player.name} 下注 {amount}, 当前底池: {self.pot}")
                else:
                    # 资金不足自动All In
                    all_in_amount = player.money
                    self.pot[-1] += all_in_amount
                    log_warning(f"{player.name} 资金不足，自动All In {all_in_amount}")
                    print(f"{player.name} does not have enough money, goes All In with {all_in_amount}. Current pot: {self.pot}.")
                    player.money = 0
            else:
                log_error(f"无效玩家编号: {player_num}")
                raise ValueError("Invalid player number or player does not exist.")

