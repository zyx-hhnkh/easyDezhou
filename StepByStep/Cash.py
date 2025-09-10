from fundamental import Card, hand_cards, All_Cards, player, table
import random
from utils import rank_players
from debug_logger import log_info, log_debug, log_exception, log_warning, log_error

class CashGame:
    def __init__(self, BB, max_players):
        with log_exception("创建现金游戏"):
            self.table = table(BB, max_players)
            self.players = self.table.players
            self.BB = BB
            self.Now_SB = None
            self.Now_BB = None
            self.players_status = {}
            self.max_players = max_players
            self.pot = self.table.pot
            self.Game_Over = False
            self.Run_All_In = False
            log_info(f"现金游戏创建成功: BB={BB}, 最大玩家={max_players}")
    
    def get_next_player(self, current_player_num):
        with log_exception(f"获取下一个玩家，当前玩家: {current_player_num}"):
            next_player_num = (current_player_num % self.max_players) + 1
            times = 0
            while (self.players[next_player_num] is None or 
                   self.players_status[next_player_num][0] == -1):
                next_player_num = (next_player_num % self.max_players) + 1
                times += 1
                if times > self.max_players+4:
                    log_warning(f"无法找到下一个有效玩家，返回原玩家: {current_player_num}")
                    return (current_player_num % self.max_players) + 1
            log_debug(f"下一个玩家: {current_player_num} -> {next_player_num}")
            return next_player_num

    def BET(self, player_num, amount, turn, IS_ALL_IN=False):
        with log_exception(f"玩家 {player_num} 下注 {amount}, 轮次 {turn}, All In: {IS_ALL_IN}"):
            player = self.players[player_num]
            log_info(f"玩家 {player.name} 下注前筹码: {player.money}")
            
            if IS_ALL_IN or amount >= self.players[player_num].money:
                amount = self.players[player_num].money
                self.players_status[player_num][turn] += amount
                # 直接操作玩家筹码和底池，避免重复检查
                player.money -= amount
                self.pot[-1] += amount
                self.players_status[player_num][0] = turn  # 标记为All In
                log_info(f"玩家 {self.players[player_num].name} All In: {amount}, 下注后筹码: {player.money}")
            else:
                self.table.put_in_pot(player_num, amount)
                self.players_status[player_num][turn] += amount
                log_info(f"玩家 {self.players[player_num].name} 下注: {amount}, 下注后筹码: {player.money}")

    def get_start(self):
        with log_exception("游戏开始"):
            self.init_player_status()
            self.Game_Over = False
            self.Run_All_In = False
            # 清空底池
            self.table.pot=[0]
            self.pot=self.table.pot
            log_info(f"清空底池: {self.pot}")
            # 洗牌
            self.table.rdm_cards()
            # 位置挪一个
            if self.Now_SB is None:
                while True:
                    x=random.randint(1,self.max_players)
                    if self.players[x] is not None:
                        self.Now_SB=x
                        break
            else:
                next_SB=self.get_next_player(self.Now_SB)
                self.Now_SB=next_SB
            self.Now_BB = self.get_next_player(self.Now_SB)
            log_info(f"游戏开始: SB={self.Now_SB}, BB={self.Now_BB}")
            return self.Now_SB
    
    def init_player_status(self):
        with log_exception("初始化玩家状态"):
            for seat, player in self.players.items():
                if player is not None:
                    # 在池情况（-1不在池，0在池，x为第x轮选择All in，x为1、2、3、4）
                    self.players_status[seat] = [0,0,0,0,0,-1]  # [在池情况, 翻牌前下注, 翻牌后下注, 转牌下注, 河牌下注, 对应边池号码]
                    log_debug(f"玩家 {player.name} 状态初始化: {self.players_status[seat]}")
                else:
                    self.players_status[seat] = [-1,0,0,0,0,-1]
    
    def human_action(self, action_opt, Call_std, now_player_num, turn):
        with log_exception(f"人类玩家 {now_player_num} 选择操作"):
            print(f"可选操作: {action_opt}")
            for i, action in enumerate(action_opt):
                print(f"{i + 1}: {action}")
            choice = input("请选择操作 (输入数字): ")
            action = action_opt[int(choice) - 1]
            amount = 0  # 初始化amount变量
            
            if action == "Bet" or action == "Raise":
                amount = int(input(f"请输入下注金额 (最小 {Call_std - self.players_status[now_player_num][turn]}，最大{self.players[now_player_num].money} ): "))
                while amount <= Call_std - self.players_status[now_player_num][turn]:
                    print(f"下注金额太小")
                    amount = int(input(f"请输入下注金额 (最小 {Call_std - self.players_status[now_player_num][turn]}): "))
                    if amount > self.players[now_player_num].money:
                        amount = self.players[now_player_num].money
            elif action == "Call":
                amount = Call_std - self.players_status[now_player_num][turn]
            elif action == "ALL IN":
                amount = self.players[now_player_num].money
            elif action == "Check":
                amount = 0
            elif action == "Fold":
                amount = 0
            else:
                amount = 0
                
            if amount + self.players_status[now_player_num][turn] > Call_std:
                is_new_leader = True
            else:
                is_new_leader = False
            log_info(f"人类玩家选择: {action}, 金额: {amount}, 新领导者: {is_new_leader}")
            return action, amount, is_new_leader

    def computer_action(self, action_opt, Call_std, now_player_num, turn):
        with log_exception(f"电脑玩家 {now_player_num} 选择操作"):
            action = random.choice(action_opt)
            amount = 0  # 初始化amount变量
            
            if action == "Bet" or action == "Raise":
                amount = random.randint(Call_std - self.players_status[now_player_num][turn] + self.BB, self.players[now_player_num].money)
            elif action == "Call":
                amount = Call_std - self.players_status[now_player_num][turn]
            elif action == "ALL IN":
                amount = self.players[now_player_num].money
            elif action == "Check":
                amount = 0
            elif action == "Fold":
                amount = 0
                
            # 移除重复的输出，只保留日志记录
            if amount + self.players_status[now_player_num][turn] > Call_std:
                is_new_leader = True
            else:
                is_new_leader = False
            log_info(f"电脑玩家选择: {action}, 金额: {amount}, 新领导者: {is_new_leader}")
            return action, amount, is_new_leader
    
    
    def Select_Bet(self, Call_std, now_player_num, turn):
        player = self.players[now_player_num]
        
        # 检查玩家是否已经All In
        if self.players_status[now_player_num][0] > 0:
            # 已经All In的玩家不能选择任何操作
            print(f"{player.name} 已经All In，跳过操作")
            return "Skip", 0, False
            
        if Call_std - self.players_status[now_player_num][turn]>= self.players[now_player_num].money:
            # 只能ALL IN 或者 弃牌
            action_opt= ["ALL IN", "Fold"]
        elif Call_std == 0:
            # 可以过牌、下注、弃牌
            action_opt = ["Check", "Bet", "Fold", "ALL IN"]
        else:
            # 可以跟注、加注、弃牌
            action_opt = ["Call", "Raise", "Fold", "ALL IN"]

        if player.Is_computer:
            action, amount, is_new_leader = self.computer_action(action_opt, Call_std, now_player_num, turn)
        else:
            action, amount, is_new_leader = self.human_action(action_opt, Call_std, now_player_num, turn)
        
        if action == "Check":
            print(f"{player.name} 选择过牌")
            amount = 0
        elif action == "Call":
            amount = Call_std - self.players_status[now_player_num][turn]
            self.BET(now_player_num, amount, turn)
            print(f"{player.name} 选择跟注，金额: {amount}，当前底池: {self.pot}")
        elif action == "Fold":
            self.players_status[now_player_num][0] = -1  # 标记为弃牌
            amount = 0
            print(f"{player.name} 选择弃牌")
        elif action == "Raise" or action == "Bet":
            self.BET(now_player_num, amount, turn)
            print(f"{player.name} 选择下注/加注，金额: {amount}，当前底池: {self.pot}")
            Call_std += amount
        elif action == "ALL IN":
            all_in_amount = self.players[now_player_num].money
            self.BET(now_player_num, 1, turn, IS_ALL_IN=True)
            print(f"{player.name} 选择全押，金额: {all_in_amount}，当前底池: {self.pot}")
            Call_std += all_in_amount
            amount = all_in_amount
        elif action == "Skip":
            amount = 0
        else:
            amount = 0
            
        return action, amount, is_new_leader
        

    
    def One_Turn(self, turn):
        print(f"=== 进入One_Turn({turn}) ===")
        if self.Game_Over :
            print(f"游戏已结束，无法进行第{turn}轮。")
            return
        Call_std = 0
        start_player_num = None
        now_player_num = 0
        origin_pot = self.pot[-1]
        if turn == 1:  # 翻牌前
            print("----------翻牌前下注阶段-----------")
            if self.players[self.Now_SB].money < self.BB // 2:
                print(f"{self.players[self.Now_SB].name} 没有足够的筹码进行小盲注，All In")
                self.BET(self.Now_SB, 1, turn, IS_ALL_IN=True)#都还没更新status
            else:
                self.BET(self.Now_SB, self.BB // 2, turn)  # 小盲注

            if self.players[self.Now_BB].money < self.BB:
                print(f"{self.players[self.Now_BB].name} 没有足够的筹码进行大盲注，All In")
                self.BET(self.Now_BB, 1, turn, IS_ALL_IN=True) 
            else:
                self.BET(self.Now_BB, self.BB, turn)  # 大盲注
            print(f"小盲{self.Now_SB}号玩家（{self.players[self.Now_SB].name}）放入{self.BB // 2}，大盲{self.Now_BB}号玩家（{self.players[self.Now_BB].name}）放入{self.BB}")
            print(f"当前底池: {self.pot}")
            Call_std = self.BB
            now_player_num = self.get_next_player(self.Now_BB)
            start_player_num = now_player_num  # 初始化起始玩家
        elif turn == 2:  # 翻牌后
            print("----------翻牌后下注阶段-----------")
            Call_std = 0
            now_player_num = self.Now_SB
            start_player_num = self.Now_SB  # 初始化起始玩家
        elif turn == 3:  # 转牌
            print("----------转牌后下注阶段-----------")
            Call_std = 0
            now_player_num = self.Now_SB
            start_player_num = self.Now_SB  # 初始化起始玩家
        elif turn == 4:  # 河牌
            print("----------河牌后下注阶段-----------")
            Call_std = 0
            now_player_num = self.Now_SB
            start_player_num = self.Now_SB  # 初始化起始玩家
        else:
            raise ValueError("Invalid turn number. Must be 1, 2, 3, or 4.")
        print(f"=== 进入下注循环 ===")
        ## 下注阶段
        first_round = True
        while (first_round or now_player_num != start_player_num):
            if first_round:
                first_round = False
            if self.Run_All_In:
                print("跑马，跳过下注")
                break
                
            action, amount, is_new_leader = self.Select_Bet(Call_std, now_player_num, turn)
            if action == "Skip":
                # 跳过All In的玩家
                print(f"玩家 {self.players[now_player_num].name} 已经ALL IN，跳过下注")
                now_player_num = self.get_next_player(now_player_num)
                continue
            if is_new_leader:
                start_player_num = now_player_num
                Call_std += amount
            
            # 检查是否只剩下一个玩家
            active_players_count = sum(1 for status in self.players_status.values() if status[0] != -1)
            if active_players_count <= 1:
                self.Game_Over = True
                break
            
            all_in_count = sum(1 for status in self.players_status.values() if status[0] > 0)
            active_players = sum(1 for status in self.players_status.values() if status[0] != -1)
            if (all_in_count == active_players and active_players > 0):
                # 所有玩家都allin
                self.Run_All_In = True
                break
            if all_in_count == active_players - 1 and active_players > 1 and self.players_status[now_player_num][0] == 0:
                # 此玩家之外所有玩家都allin，且此玩家在池
                self.Run_All_In = True
                break
                
            now_player_num = self.get_next_player(now_player_num)
        # 输出状态
        all_in_count = sum(1 for status in self.players_status.values() if status[0] > 0)
        active_players = sum(1 for status in self.players_status.values() if status[0] != -1)
        # print(f"边池前，剩余玩家数: {active_players}，allin玩家数: {all_in_count}")
        # print(f"玩家状态: {self.players_status}")
        # print(f"底池情况: {self.pot},原始底池: {origin_pot}\n")
        
        # 计算all in玩家的边池
        allin_players_turn = self.get_allin_players_one_turn(turn)
        last_allin = 0
        count_turn = sum(
            1 for status in self.players_status.values()
            if status[0] == turn or status[0] == 0
        )# 参与到此轮的人：在本轮allin 或者 在池玩家
        for i, allin_player in enumerate(allin_players_turn):
            # 计算这个All In玩家贡献的筹码
            allin_amount = allin_player[1] - last_allin
            # # 计算有多少玩家参与这个边池（从当前All In玩家开始，包括后续的All In玩家）
            # participants = count_turn - i
            # # 这个边池的总金额 = All In金额 * 参与玩家数
            # side_pot_amount = allin_amount * participants
            side_pot_amount = 0
            players_status_copy = self.players_status.copy()
            for num, status in players_status_copy.items():
                if status[turn] == 0:
                    continue
                if status[turn] <= allin_amount:
                    side_pot_amount += status[turn]
                    players_status_copy[num][turn] = 0
                else:
                    side_pot_amount += allin_amount
                    players_status_copy[num][turn] -= allin_amount

            self.players_status[allin_player[0]][-1] = len(self.pot) - 1
            self.pot.insert(-1, side_pot_amount + origin_pot)
            last_allin = allin_player[1]
            self.pot[-1] -= self.pot[-2]

        # 输出状态
        all_in_count = sum(1 for status in self.players_status.values() if status[0] > 0)
        active_players = sum(1 for status in self.players_status.values() if status[0] != -1)
        print(f"本轮剩余玩家数: {active_players}，allin玩家数: {all_in_count}")
        print(f"玩家状态: {self.players_status}")
        print(f"底池情况: {self.pot}，原始底池: {origin_pot}\n")
            



    
    def get_allin_players_one_turn(self, turn):
        allin_players = [
            (num, status[turn])
            for num, status in self.players_status.items()
            if status[0] == turn
        ]
        allin_players.sort(key=lambda x: x[1])
        return allin_players
        

    def Start_One_Game(self, my_seat):
        # Step0+1
        # 洗牌+挪庄家
        self.get_start()
        # 发牌
        self.table.deal_cards_players()
        print(f"玩家手牌:{self.players[my_seat].hand}")

        # Step2
        ##1为翻牌前，2为翻牌后，3为转牌，4为河牌
        self.One_Turn(1)
        # if self.Game_Over:
        #     # 如果游戏在All In后结束，需要发出所有公共牌并进行结算
        #     print("游戏在All In后结束，发出所有公共牌并进行结算")
        #     if not self.table.flop:
        #         self.table.deal_flop()
        #     if not self.table.turn:
        #         self.table.deal_turn()
        #     if not self.table.river:
        #         self.table.deal_river()
        #     self.table.show_cards()
            
        #     # 为所有在池玩家分配主池
        #     for seat, player in self.players_status.items():
        #         if player[0] != -1 and player[0] == 0:  # 在池且未All In
        #             self.players_status[seat][-1] = len(self.pot) - 1
        #     self.split_pot()
        #     return
            
        self.table.deal_flop()
        self.table.show_cards()

        self.One_Turn(2)

        self.table.deal_turn()
        self.table.show_cards()

        self.One_Turn(3)
        self.table.deal_river()
        self.table.show_cards()

        self.One_Turn(4)

        for seat, player in self.players_status.items():
            if player[0] == 0:
                self.players_status[seat][-1] = len(self.pot) - 1
        self.split_pot()

    def split_pot(self):
        print("----------摊牌阶段-----------")
        print(f"当前边池情况: {self.pot}")
        try:
            result = self.get_winner_players()
            print(f"获取到的排名结果: {result}")
            if not result:
                print("警告：排名结果为空，跳过筹码分配")
                return
            self.show_rank(result)
            win_amounts = self.distribute_pots(result)
            print("筹码分配完成")
        except Exception as e:
            print(f"摊牌阶段出现异常: {e}")
            import traceback
            traceback.print_exc()

    def show_rank(self, result):
        """打印排名结果：result = [[seat1, seat2], [seat3], ...]"""
        for i, group in enumerate(result, 1):
            names = [self.players[num].name for num in group]
            print(f"第 {i} 名: {names}")

    def distribute_pots(self, result):
        """
        输入:
            result  : [[seat...], [seat...], ...]  —— rank_players 得出的排名
            self.pot: [side0, side1, ..., main]   —— 边池 + 剩余池
            self.players_status[seat][-1]         —— 该玩家可拿到的最大边池编号
        过程:
            从边池0开始，依次找到排名最高且"有资格"瓜分此池的玩家组，均分该池
        输出:
            win_amounts: {seat: 总赢得金额}
        """
        win_amounts = {seat: 0 for seat, p in self.players.items() if p is not None}
        
        print(f"开始分配筹码，底池情况: {self.pot}")
        total_pot = sum(self.pot)
        print(f"总底池金额: {total_pot}")

        # 记录已分配的筹码总数，用于验证
        allocated_chips = 0

        for pot_idx, pot_amount in enumerate(self.pot):
            if pot_amount == 0:
                continue

            print(f"分配边池 {pot_idx}: {pot_amount}")

            # 找本池"有资格参与"的玩家
            eligible = {
                seat
                for seat, status in self.players_status.items()
                if status[0] != -1 and status[-1] >= pot_idx
            }
            if not eligible:
                continue  # 理论不会发生，安全兜底

            # 按名次顺序，找到第一组(可能并列)且全部在 eligible 的玩家
            for group in result:
                contenders = [s for s in group if s in eligible]
                if contenders:          # 找到可分者
                    share, rem = divmod(pot_amount, len(contenders))
                    for s in contenders:
                        win_amounts[s] += share
                    # 把余数给桌面位置最小的玩家(常见规则；如有别的规则可替换)
                    if rem:
                        win_amounts[random.choice(contenders)] += rem
                    allocated_chips += pot_amount
                    print(f"边池 {pot_idx} 分配给玩家: {[self.players[s].name for s in contenders]}, 每人: {share}, 余数: {rem}")
                    break  # 该边池分完，进入下一池

        # 验证分配的筹码总数是否正确
        if allocated_chips != total_pot:
            print(f"警告：分配的筹码总数({allocated_chips})与总底池({total_pot})不符！")
            # # 修正分配，确保总数正确
            # if allocated_chips > total_pot:
            #     excess = allocated_chips - total_pot
            #     print(f"需要减少分配: {excess}")
            #     # 从最大的分配中减去多余的部分
            #     max_seat = max(win_amounts.keys(), key=lambda s: win_amounts[s])
            #     win_amounts[max_seat] -= excess
            # elif allocated_chips < total_pot:
            #     shortage = total_pot - allocated_chips
            #     print(f"需要增加分配: {shortage}")
            #     # 将短缺的部分给排名最高的玩家
            #     for group in result:
            #         for seat in group:
            #             if seat in win_amounts:
            #                 win_amounts[seat] += shortage
            #                 break
            #         else:
            #             continue
            #         break

        # 把奖金加回玩家筹码
        for seat, money in win_amounts.items():
            if money > 0:
                self.players[seat].money += money
                print(f"玩家 {self.players[seat].name} 赢得 {money}")

        # 清空底池
        self.pot = [0]
        print("底池已清空")

        return win_amounts


    def get_winner_players(self):
        players_info = []
        for player_num, status in self.players_status.items():
            if status[0] == -1:
                continue
            players_info.append({
                "player_num": player_num,
                "hand": self.players[player_num].hand
            })
        
        # 构建公共牌列表，只包含已发出的牌
        community_cards = list(self.table.flop)
        if self.table.turn is not None:
            community_cards.append(self.table.turn)
        if self.table.river is not None:
            community_cards.append(self.table.river)
        
        # 如果游戏在翻牌前就All In，需要发出所有公共牌
        if len(community_cards) == 0:
            print("游戏在翻牌前就All In，发出所有公共牌")
            self.table.deal_flop()
            self.table.deal_turn()
            self.table.deal_river()
            self.table.show_cards()
            community_cards = list(self.table.flop)
            community_cards.append(self.table.turn)
            community_cards.append(self.table.river)
            
        return rank_players(community_cards, players_info)
        
        # show_player_num = [player_num for player_num, status in self.players_status.items() if status[0] != -1]
        # print(f"参与摊牌的玩家有: {[self.players[num].name for num in show_player_num]}")



    # def add_player(self, player, Is_computer=False, num=None):
    #     if num is None:
    #         seat_number = self.table.add_player(player)
    #     elif num in self.table.get_empty_seat():
    #         seat_number = self.table.add_player(player, num)
    #     else:
    #         seat_number = self.table.add_player(player)
    #     return seat_number

    # def remove_player(self, num):
    #     if num in self.players and self.players[num] is not None:
    #         self.players[num] = None
    #         return True
    #     else:
    #         print("Player number is invalid or already empty.")
    #         return False

class MTT:
    def __init__(self, BB, max_players):
        self.table = table(BB, max_players)
        self.players = self.table.players
        self.BB = BB
        self.max_players = max_players