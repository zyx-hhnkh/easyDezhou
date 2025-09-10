# utils/hand_evaluator.py
from itertools import combinations
from collections import defaultdict
from typing import List, Tuple, Dict, Any
from debug_logger import log_info, log_debug, log_exception

# 牌型主等级：数值越大越强
HAND_ORDER = {
    "straight_flush": 8,
    "four_kind":      7,
    "full_house":     6,
    "flush":          5,
    "straight":       4,
    "three_kind":     3,
    "two_pair":       2,
    "one_pair":       1,
    "high_card":      0,
}

def _rank_value(card):
    """把 Card.number(1..13) 转换为比较用数值：A->14，其它不变"""
    if card.number == 1:
        return 14
    return card.number

def _sorted_ranks_desc(cards: List[Any]) -> List[int]:
    """按点数从大到小排序（A=14）"""
    return sorted((_rank_value(c) for c in cards), reverse=True)

def _is_flush(cards: List[Any]) -> bool:
    return len({c.suit for c in cards}) == 1

def _straight_high(ranks_desc: List[int]) -> int | None:
    """
    给定 5 张的降序点数（已把 A 当 14），判断是否顺子，返回最高牌；
    特判 A-2-3-4-5：若 set=={14,5,4,3,2} 则返回 5。
    仅用于 5 张集合的判断。
    """
    rs = sorted(set(ranks_desc), reverse=True)
    if len(rs) != 5:
        return None
    if rs[0] - rs[-1] == 4:
        return rs[0]
    # 轮到 5 的顺子：A2345
    if set(rs) == {14, 5, 4, 3, 2}:
        return 5
    return None

def _rank_five(cards: List[Any]) -> Tuple:
    """
    对恰好 5 张牌评分类别与踢脚，返回一个可比较的元组：
    (主等级, tie-breakers...)
    """
    # 移除评估5张牌的日志输出
    ranks = _sorted_ranks_desc(cards)  # e.g. [K, Q, 9, 9, 3]
    suits = [c.suit for c in cards]
    is_flush = len(set(suits)) == 1
    # 顺子判定
    s_high = _straight_high(ranks)

    # 计数
    from collections import Counter
    cnt = Counter(ranks)  # {rank: count}
    counts = sorted(cnt.values(), reverse=True)  # e.g. [3,1,1], [2,2,1], [4,1]
    unique_sorted = sorted(cnt.keys(), reverse=True)  # 去重后按点数降序

    # 同花顺
    if is_flush and s_high:
        result = (HAND_ORDER["straight_flush"], s_high)
        return result

    # 四条
    if counts[0] == 4:
        quad_rank = max(cnt, key=lambda r: (cnt[r] == 4, r))
        kicker = max(r for r in ranks if r != quad_rank)
        result = (HAND_ORDER["four_kind"], quad_rank, kicker)
        return result

    # 葫芦
    if counts[0] == 3 and counts[1] == 2:
        triple = max(r for r in cnt if cnt[r] == 3)
        pair   = max(r for r in cnt if cnt[r] == 2)
        result = (HAND_ORDER["full_house"], triple, pair)
        return result

    # 同花
    if is_flush:
        # 同花按 5 张点数逐一比较
        result = (HAND_ORDER["flush"], *ranks)
        return result

    # 顺子
    if s_high:
        result = (HAND_ORDER["straight"], s_high)
        return result

    # 三条
    if counts[0] == 3:
        triple = max(r for r in cnt if cnt[r] == 3)
        kickers = sorted([r for r in ranks if r != triple], reverse=True)[:2]
        result = (HAND_ORDER["three_kind"], triple, *kickers)
        return result

    # 两对
    if counts[0] == 2 and counts[1] == 2:
        pairs = sorted([r for r in cnt if cnt[r] == 2], reverse=True)
        high_pair, low_pair = pairs[0], pairs[1]
        kicker = max(r for r in ranks if r not in pairs)
        result = (HAND_ORDER["two_pair"], high_pair, low_pair, kicker)
        return result

    # 一对
    if counts[0] == 2:
        pair = max(r for r in cnt if cnt[r] == 2)
        kickers = sorted([r for r in ranks if r != pair], reverse=True)[:3]
        result = (HAND_ORDER["one_pair"], pair, *kickers)
        return result

    # 高牌
    result = (HAND_ORDER["high_card"], *ranks)
    return result

def best_hand_value(seven_cards: List[Any]) -> Tuple:
    """
    从 7 张牌里选出评分最高的 5 张，返回评分元组。
    """
    # 移除评估最佳牌力的日志输出
    if len(seven_cards) < 5:
        return None
        
    best = None
    for five in combinations(seven_cards, 5):
        val = _rank_five(list(five))
        if (best is None) or (val > best):
            best = val
    return best

def rank_players(community_cards: List[Any], players_info: List[Dict[str, Any]]) -> List[List[int]]:
    """
    输入：
      - community_cards: 5 张 Card
      - players_info: [{"player_num": seat, "hand": hand_cards}, ...]
    输出：按牌力从强到弱的并列分组，如 [[3,5], [2], [6]]
    """
    # 移除玩家排名的日志输出
    seat_to_best = {}
    for info in players_info:
        seat = info["player_num"]
        hole = info["hand"].cards  # hand_cards 两张牌
        seven = community_cards + hole
        seat_to_best[seat] = best_hand_value(seven)

    # 检查是否有None值
    if None in seat_to_best.values():
        return []
        
    # 按评分从大到小排序
    ordered_seats = sorted(seat_to_best.keys(), key=lambda s: seat_to_best[s], reverse=True)

    # 分组（相同评分并列）
    groups = defaultdict(list)
    for s in ordered_seats:
        groups[seat_to_best[s]].append(s)

    # 维持从强到弱的评分顺序
    result = [groups[val] for val in sorted(groups.keys(), reverse=True)]
    return result
