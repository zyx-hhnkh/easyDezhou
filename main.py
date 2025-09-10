try:
    from fundamental import Card, hand_cards, All_Cards, player, table
    from StepByStep import CashGame, MTT
    from utils import rank_players
except ImportError:
    from .fundamental import Card, hand_cards, All_Cards, player, table
    from .StepByStep import CashGame, MTT
    from .utils import rank_players

from debug_logger import log_info, log_exception, save_logs, set_console_output

def get_setting():
    """
    获取用户设置的基础参数
    """
    with log_exception("获取用户设置"):
        print("欢迎来到德州扑克游戏！")
        game_type = input("请选择游戏模式 (1: Cash Game, 2: MTT): ")
        while game_type not in ["1", "2"]:
            print("无效输入，请重新选择！")
            game_type = input("请选择游戏模式 (1: Cash Game, 2: MTT): ")

        BB = int(input("请输入大盲注金额 (如: 50): "))
        max_players = int(input("请输入最大玩家数量 (如: 6): "))
        money = int(input("请输入每位玩家的初始筹码金额 (如: 1000): "))

        log_info(f"用户设置: 游戏类型={game_type}, BB={BB}, 最大玩家={max_players}, 初始筹码={money}")
        return game_type, BB, max_players, money


def main():
    """
    主函数，控制游戏流程
    """
    with log_exception("主游戏流程"):
        # 关闭终端输出，只保留文件日志
        set_console_output(False)
        
        # 获取用户设置
        # game_type, BB, max_players, money = get_setting()
        game_type = "1"
        BB = 50
        max_players = 6
        money = 1000

        # 根据用户选择的模式初始化游戏
        if game_type == "1":
            game = CashGame(BB, max_players)
            print("已创建现金游戏！")
        elif game_type == "2":
            game = MTT(BB, max_players)
            print("已创建锦标赛模式！")

        # 添加玩家
        my_seat = game.table.add_player(player("self", money))
        for i in range(1, max_players):
            game.table.add_player(player(f"电脑{i}", money, Is_computer=True))

        log_info(f"游戏初始化完成: 我的座位={my_seat}, 总玩家数={max_players}")

        # 游戏循环
        game_round = 1
        while True:
            log_info(f"开始第 {game_round} 轮游戏")
            print("\n--- 新一轮开始 ---")
            game.Start_One_Game(my_seat)

            # 检查玩家筹码情况
            my_player = game.players[my_seat]
            computer_players = [p for seat, p in game.players.items() if p and p.Is_computer]
            
            print(f"\n当前筹码情况:")
            print(f"玩家 {my_player.name}: {my_player.money}")
            for p in computer_players:
                print(f"电脑 {p.name}: {p.money}")
            
            # 记录到日志
            log_info(f"游戏结束后筹码情况:")
            log_info(f"玩家 {my_player.name}: {my_player.money}")
            for p in computer_players:
                log_info(f"电脑 {p.name}: {p.money}")
            
            # 检查玩家是否需要重新买入
            if my_player.money == 0:
                print(f"\n玩家 {my_player.name} 筹码为0！")
                rebuy = input("是否重新买入？(y/n): ")
                if rebuy.lower() == "y":
                    my_player.money = money
                    print(f"玩家 {my_player.name} 重新买入，筹码: {money}")
                else:
                    print("玩家选择不重新买入，游戏结束！")
                    break
            
            # 检查电脑玩家是否被淘汰
            eliminated_computers = []
            for p in computer_players:
                if p.money == 0:
                    eliminated_computers.append(p)
                    print(f"电脑玩家 {p.name} 筹码为0，被淘汰！")
            
            # 移除被淘汰的电脑玩家
            for p in eliminated_computers:
                for seat, player_obj in game.players.items():
                    if player_obj == p:
                        game.players[seat] = None
                        break
            
            # 检查是否所有电脑都被淘汰
            remaining_computers = [p for seat, p in game.players.items() if p and p.Is_computer]
            if not remaining_computers:
                print("所有电脑玩家都被淘汰！玩家胜利！")
                break
            
            # # 判断是否继续游戏
            # cont = input("是否继续游戏？(y/n): ")
            # if cont.lower() != "y":
            #     print("游戏结束！感谢您的参与！")
            #     log_info("用户选择结束游戏")
            #     break
            game_round += 1


if __name__ == "__main__":
    try:
        log_info("=== 德州扑克游戏启动 ===")
        main()
        log_info("=== 游戏正常结束 ===")
    except Exception as e:
        log_info(f"=== 游戏异常结束: {e} ===")
    finally:
        save_logs()