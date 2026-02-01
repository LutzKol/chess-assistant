import os
from dotenv import load_dotenv

load_dotenv()

# Claude API Configuration
CLAUDE_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Stockfish Configuration
STOCKFISH_PATH = os.getenv("STOCKFISH_PATH", "/usr/games/stockfish")  # Default Ubuntu path
STOCKFISH_DEPTH = 12  # Analysis depth (reduced for speed)
STOCKFISH_TIME = 0.5  # Time limit in seconds (fast)

# Analysis Configuration
NUM_TOP_MOVES = 1  # Just the best move for speed
