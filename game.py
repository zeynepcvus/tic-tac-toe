# game.py — Tic-Tac-Toe oyun motoru

def create_board():
    """Boş 3x3 tahta oluştur. 0 = boş, 1 = X (insan), -1 = O (AI)"""
    return [0] * 9

def make_move(board, index, player):
    """Belirtilen kareye hamle yap. Geçersizse False döndür."""
    if board[index] != 0:
        return False
    board[index] = player
    return True

def get_available_moves(board):
    """Boş karelerin indexlerini döndür."""
    return [i for i, cell in enumerate(board) if cell == 0]

def check_winner(board):
    """
    Kazananı kontrol et.
    Dönüş: 1 (X kazandı), -1 (O kazandı), 0 (beraberlik), None (oyun devam ediyor)
    """
    # Kazanma kombinasyonları: satırlar, sütunlar, köşegenler
    winning_lines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # satırlar
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # sütunlar
        [0, 4, 8], [2, 4, 6],             # köşegenler
    ]

    for line in winning_lines:
        values = [board[i] for i in line]
        if values == [1, 1, 1]:
            return 1, line   # X kazandı
        if values == [-1, -1, -1]:
            return -1, line  # O kazandı

    if 0 not in board:
        return 0, []         # beraberlik

    return None, []          # oyun devam ediyor

def is_game_over(board):
    """Oyun bitti mi?"""
    result, _ = check_winner(board)
    return result is not None

def print_board(board):
    """Tahtayı terminale yazdır (test için)."""
    symbols = {0: ".", 1: "X", -1: "O"}
    for row in range(3):
        print(" | ".join(symbols[board[row * 3 + col]] for col in range(3)))
        if row < 2:
            print("---------")
    print()


# --- Hızlı test ---
if __name__ == "__main__":
    b = create_board()
    make_move(b, 0, 1)   # X sol üst
    make_move(b, 1, 1)   # X üst orta
    make_move(b, 2, 1)   # X sağ üst → kazanmalı
    print_board(b)
    result, line = check_winner(b)
    print(f"Result: {result}, Winning line: {line}")