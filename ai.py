# ai.py — Minimax ve Alpha-Beta Pruning

from game import get_available_moves, check_winner

# İstatistik takibi (rapor için)
stats = {"nodes_minimax": 0, "nodes_alphabeta": 0, "prune_events": 0}

# Skor konvansiyonu (klasik minimax):
#   AI  (O) = maximizing player → kazanırsa +(10-depth)
#   İnsan (X) = minimizing player → kazanırsa -(10-depth)
#   Beraberlik = 0
#   get_best_move() maksimum skoru seçer.


def minimax(board, depth, is_maximizing):
    """
    Saf Minimax algoritması.
    is_maximizing=True  → AI (O) hamlesi, skoru maksimize eder.
    is_maximizing=False → İnsan (X) hamlesi, skoru minimize eder.
    """
    stats["nodes_minimax"] += 1

    result, _ = check_winner(board)
    if result is not None:
        # result: -1=O(AI) kazandı → +, 1=X(insan) kazandı → -
        return -(result) * (10 - depth)

    moves = get_available_moves(board)
    player = -1 if is_maximizing else 1  # is_maximizing=True → AI (O=-1), False → insan (X=1)

    if is_maximizing:
        best = -100
        for move in moves:
            board[move] = player
            score = minimax(board, depth + 1, False)
            board[move] = 0
            best = max(best, score)
        return best
    else:
        best = 100
        for move in moves:
            board[move] = player
            score = minimax(board, depth + 1, True)
            board[move] = 0
            best = min(best, score)
        return best


def alphabeta(board, depth, alpha, beta, is_maximizing):
    """
    Alpha-Beta Pruning ile optimize edilmiş Minimax.
    alpha: AI'ın (maximizer) garantileyebildiği en iyi skor.
    beta:  İnsanın (minimizer) garantileyebildiği en iyi skor.
    beta <= alpha olunca o dal budanır (geriye kalan hamleler taranmaz).
    """
    stats["nodes_alphabeta"] += 1

    result, _ = check_winner(board)
    if result is not None:
        return -(result) * (10 - depth)

    moves = get_available_moves(board)
    player = -1 if is_maximizing else 1  # is_maximizing=True → AI (O=-1), False → insan (X=1)

    if is_maximizing:
        best = -100
        for move in moves:
            board[move] = player
            score = alphabeta(board, depth + 1, alpha, beta, False)
            board[move] = 0
            best = max(best, score)
            alpha = max(alpha, best)
            if beta <= alpha:
                stats["prune_events"] += 1  # gerçek prune event
                break
        return best
    else:
        best = 100
        for move in moves:
            board[move] = player
            score = alphabeta(board, depth + 1, alpha, beta, True)
            board[move] = 0
            best = min(best, score)
            beta = min(beta, best)
            if beta <= alpha:
                stats["prune_events"] += 1  # gerçek prune event
                break
        return best


def get_best_move(board, use_alphabeta=True):
    """
    AI (O, maximizing) için en iyi hamleyi bul.
    En yüksek skoru veren hamleyi seçer.
    """
    best_score = -100
    best_move = None

    for move in get_available_moves(board):
        board[move] = -1
        if use_alphabeta:
            score = alphabeta(board, 0, -100, 100, False)
        else:
            score = minimax(board, 0, False)
        board[move] = 0

        if score > best_score:
            best_score = score
            best_move = move

    return best_move


def get_comparison_stats(board):
    """
    Aynı tahta için Minimax ve Alpha-Beta'yı karşılaştır.
    Rapor için düğüm sayılarını döndür.
    """
    stats["nodes_minimax"] = 0
    stats["nodes_alphabeta"] = 0
    stats["prune_events"] = 0

    import copy
    b1 = copy.copy(board)
    b2 = copy.copy(board)

    for move in get_available_moves(b1):
        b1[move] = -1
        minimax(b1, 0, False)
        b1[move] = 0

    for move in get_available_moves(b2):
        b2[move] = -1
        alphabeta(b2, 0, -100, 100, False)
        b2[move] = 0

    return {
        "minimax_nodes": stats["nodes_minimax"],
        "alphabeta_nodes": stats["nodes_alphabeta"],
        # prune_events: beta<=alpha koşulunun kaç kez tetiklendiği (gerçek budama sayısı)
        "prune_events": stats["prune_events"],
        # pruned: iki algoritma arasında ziyaret edilmeyen düğüm farkı
        "pruned": stats["nodes_minimax"] - stats["nodes_alphabeta"],
        "efficiency": round(
            (1 - stats["nodes_alphabeta"] / max(stats["nodes_minimax"], 1)) * 100, 1
        ),
    }


# --- Hızlı test ---
if __name__ == "__main__":
    from game import create_board, print_board

    board = create_board()
    print("Empty board — AI first move:")
    stats["nodes_minimax"] = 0
    move = get_best_move(board, use_alphabeta=False)
    print(f"  Minimax choice: square {move}, nodes visited: {stats['nodes_minimax']}")

    stats["nodes_alphabeta"] = 0
    move = get_best_move(board, use_alphabeta=True)
    print(f"  Alpha-Beta choice: square {move}, nodes visited: {stats['nodes_alphabeta']}")

    comp = get_comparison_stats(board)
    print(f"\nComparison (empty board):")
    print(f"  Minimax nodes    : {comp['minimax_nodes']}")
    print(f"  Alpha-Beta nodes : {comp['alphabeta_nodes']}")
    print(f"  Pruned (node diff): {comp['pruned']}")
    print(f"  Efficiency gain  : {comp['efficiency']}%")