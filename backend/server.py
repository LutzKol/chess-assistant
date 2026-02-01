"""Flask backend server for Chess Assistant Chrome Extension."""

import sys
import os

# Add parent directory to path to import existing modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import chess
from chess_engine import ChessEngine
from claude_advisor import ClaudeAdvisor
import config

app = Flask(__name__)

# Explicit CORS configuration - allow all origins for Chrome extension
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
        "supports_credentials": False
    }
})

# Initialize engine and advisor (singleton pattern)
engine = None
advisor = None


def get_engine():
    global engine
    if engine is None:
        print("[Backend] Initializing Stockfish engine...")
        engine = ChessEngine()
        print("[Backend] Stockfish ready!")
    return engine


def get_advisor():
    global advisor
    if advisor is None:
        print("[Backend] Initializing Claude advisor...")
        advisor = ClaudeAdvisor()
        print("[Backend] Claude ready!")
    return advisor


@app.after_request
def after_request(response):
    """Add CORS headers to every response."""
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-Requested-With')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response


@app.route('/health', methods=['GET', 'OPTIONS'])
def health():
    """Health check endpoint."""
    if request.method == 'OPTIONS':
        return make_response('', 204)
    print("[Backend] Health check - OK")
    return jsonify({"status": "ok", "message": "Chess Assistant backend is running"})


@app.route('/analyze', methods=['POST', 'OPTIONS'])
def analyze():
    """Analyze a chess position and get advice."""
    # Handle preflight
    if request.method == 'OPTIONS':
        return make_response('', 204)

    print("\n" + "=" * 50)
    print("[Backend] Received /analyze request")

    try:
        data = request.get_json()
        print(f"[Backend] Request data: {data}")

        fen = data.get('fen')
        move_history = data.get('move_history', [])

        if not fen:
            print("[Backend] ERROR: No FEN provided")
            return jsonify({"error": "FEN position required"}), 400

        print(f"[Backend] FEN: {fen}")
        print(f"[Backend] Move history: {move_history}")

        # Parse the position
        try:
            board = chess.Board(fen)
            print(f"[Backend] Board parsed successfully")
        except ValueError as e:
            print(f"[Backend] ERROR: Invalid FEN - {e}")
            return jsonify({"error": f"Invalid FEN: {str(e)}"}), 400

        # Check if game is over
        if board.is_game_over():
            result = "Game over: "
            if board.is_checkmate():
                winner = "Black" if board.turn == chess.WHITE else "White"
                result += f"Checkmate! {winner} wins."
            elif board.is_stalemate():
                result += "Stalemate - Draw"
            elif board.is_insufficient_material():
                result += "Draw by insufficient material"
            else:
                result += "Draw"

            print(f"[Backend] Game over: {result}")
            return jsonify({
                "game_over": True,
                "result": result,
                "top_moves": [],
                "advice": result
            })

        # Get Stockfish analysis
        print("[Backend] Running Stockfish analysis...")
        chess_engine = get_engine()
        top_moves = chess_engine.analyze_position(board, num_moves=config.NUM_TOP_MOVES)
        print(f"[Backend] Stockfish found {len(top_moves)} moves")

        # Format moves for response
        formatted_moves = []
        for move_info in top_moves:
            score = move_info['pov_score']
            if score.is_mate():
                score_str = f"Mate in {score.mate()}"
            else:
                cp = score.score() / 100.0
                score_str = f"{cp:+.2f}"

            formatted_moves.append({
                "rank": move_info['rank'],
                "move": move_info['san'],
                "score": score_str
            })
            print(f"[Backend]   {move_info['rank']}. {move_info['san']} ({score_str})")

        # Get Claude's advice
        print("[Backend] Getting Claude's advice...")
        claude = get_advisor()
        advice = claude.get_move_advice(board, top_moves, move_history)
        print(f"[Backend] Claude advice received ({len(advice)} chars)")

        turn = "White" if board.turn == chess.WHITE else "Black"

        response_data = {
            "game_over": False,
            "turn": turn,
            "top_moves": formatted_moves,
            "advice": advice
        }

        print("[Backend] Sending response")
        print("=" * 50 + "\n")
        return jsonify(response_data)

    except Exception as e:
        print(f"[Backend] ERROR in /analyze: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/stockfish-only', methods=['POST', 'OPTIONS'])
def stockfish_only():
    """Get Stockfish analysis WITHOUT Claude (no API costs)."""
    if request.method == 'OPTIONS':
        return make_response('', 204)

    print("[Backend] /stockfish-only request")

    try:
        data = request.get_json()
        fen = data.get('fen')

        if not fen:
            return jsonify({"error": "FEN position required"}), 400

        board = chess.Board(fen)

        # Check if game is over
        if board.is_game_over():
            result = "Game over"
            if board.is_checkmate():
                winner = "Black" if board.turn == chess.WHITE else "White"
                result = f"Checkmate! {winner} wins."
            return jsonify({
                "game_over": True,
                "result": result,
                "best_move": None
            })

        chess_engine = get_engine()
        top_moves = chess_engine.analyze_position(board, num_moves=config.NUM_TOP_MOVES)

        if not top_moves:
            return jsonify({"game_over": False, "best_move": None})

        # Get the best move with coordinates for arrow drawing
        best = top_moves[0]
        move = best['move']  # chess.Move object
        score = best['pov_score']

        if score.is_mate():
            score_str = f"Mate in {score.mate()}"
        else:
            cp = score.score() / 100.0
            score_str = f"{cp:+.2f}"

        # Convert squares to chess.com format (1-indexed)
        from_sq = chess.square_name(move.from_square)  # e.g., "e2"
        to_sq = chess.square_name(move.to_square)      # e.g., "e4"

        # Convert to chess.com square numbers (file 1-8, rank 1-8)
        from_file = chess.square_file(move.from_square) + 1  # 1-8
        from_rank = chess.square_rank(move.from_square) + 1  # 1-8
        to_file = chess.square_file(move.to_square) + 1
        to_rank = chess.square_rank(move.to_square) + 1

        turn = "White" if board.turn == chess.WHITE else "Black"

        print(f"[Backend] Best: {best['san']} ({from_sq}->{to_sq}) eval:{score_str}")

        return jsonify({
            "game_over": False,
            "turn": turn,
            "best_move": {
                "san": best['san'],
                "score": score_str,
                "from_square": from_sq,
                "to_square": to_sq,
                "from_file": from_file,
                "from_rank": from_rank,
                "to_file": to_file,
                "to_rank": to_rank
            }
        })

    except Exception as e:
        print(f"[Backend] ERROR: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/quick-eval', methods=['POST', 'OPTIONS'])
def quick_eval():
    """Get just Stockfish evaluation without Claude analysis (faster)."""
    if request.method == 'OPTIONS':
        return make_response('', 204)

    try:
        data = request.get_json()
        fen = data.get('fen')

        if not fen:
            return jsonify({"error": "FEN position required"}), 400

        board = chess.Board(fen)
        chess_engine = get_engine()

        eval_info = chess_engine.evaluate_position(board)
        score = eval_info['pov_score']

        if score.is_mate():
            score_str = f"Mate in {score.mate()}"
        else:
            cp = score.score() / 100.0
            score_str = f"{cp:+.2f}"

        return jsonify({
            "turn": eval_info['turn'],
            "score": score_str
        })

    except Exception as e:
        print(f"[Backend] ERROR in /quick-eval: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/test', methods=['GET'])
def test():
    """Test endpoint to verify server is working."""
    print("[Backend] Test endpoint called")
    return jsonify({
        "status": "ok",
        "message": "Backend is working!",
        "stockfish_path": config.STOCKFISH_PATH,
        "api_key_set": bool(config.CLAUDE_API_KEY)
    })


if __name__ == '__main__':
    print("=" * 50)
    print("Chess Assistant Backend Server")
    print("=" * 50)
    print(f"Stockfish path: {config.STOCKFISH_PATH}")
    print(f"API key configured: {'Yes' if config.CLAUDE_API_KEY else 'No'}")
    print("=" * 50)

    # Pre-initialize to catch errors early
    try:
        get_engine()
        get_advisor()
    except Exception as e:
        print(f"\nERROR during initialization: {e}")
        print("Please check your configuration and try again.")
        sys.exit(1)

    print("\n" + "=" * 50)
    print("Server starting on http://localhost:5000")
    print("Test URL: http://localhost:5000/test")
    print("Health URL: http://localhost:5000/health")
    print("=" * 50)
    print("Press Ctrl+C to stop\n")

    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
