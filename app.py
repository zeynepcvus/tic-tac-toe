# app.py — Flask API

from flask import Flask, request, jsonify, send_from_directory
from game import create_board, make_move, check_winner
from ai import get_best_move, get_comparison_stats
import os

app = Flask(__name__, static_folder="static")

# Oyun durumu (tek kullanıcı için yeterli)
game_state = {
    "board": create_board(),
    "game_over": False,
    "winner": None,
    "winning_line": [],
}


def reset_game():
    game_state["board"] = create_board()
    game_state["game_over"] = False
    game_state["winner"] = None
    game_state["winning_line"] = []


def build_response():
    result, line = check_winner(game_state["board"])
    if result is not None:
        game_state["game_over"] = True
        game_state["winner"] = result
        game_state["winning_line"] = line

    return jsonify({
        "board": game_state["board"],
        "game_over": game_state["game_over"],
        "winner": game_state["winner"],
        "winning_line": game_state["winning_line"],
    })


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/state", methods=["GET"])
def get_state():
    return build_response()


@app.route("/api/move", methods=["POST"])
def human_move():
    """İnsan hamlesini al, ardından AI hamlesini yap."""
    if game_state["game_over"]:
        return jsonify({"error": "Game is over"}), 400

    data = request.get_json()
    index = data.get("index")

    if index is None or not (0 <= index <= 8):
        return jsonify({"error": "Invalid square"}), 400

    # İnsan hamlesi (X = 1)
    if not make_move(game_state["board"], index, 1):
        return jsonify({"error": "Square is already taken"}), 400

    # Oyun bitti mi kontrol et
    result, line = check_winner(game_state["board"])
    if result is not None:
        game_state["game_over"] = True
        game_state["winner"] = result
        game_state["winning_line"] = line
        return build_response()

    # AI hamlesi (O = -1)
    ai_move = get_best_move(game_state["board"], use_alphabeta=True)
    if ai_move is not None:
        make_move(game_state["board"], ai_move, -1)

    return build_response()


@app.route("/api/reset", methods=["POST"])
def reset():
    reset_game()
    return build_response()


@app.route("/api/stats", methods=["GET"])
def stats():
    """Alpha-Beta vs Minimax karşılaştırma istatistikleri."""
    comp = get_comparison_stats(game_state["board"])
    return jsonify(comp)


if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    app.run(debug=True, port=5000)