# Chess Assistant 🤖♟️

An AI-powered chess coach that combines Stockfish engine analysis with Claude's strategic explanations to help you understand and improve your chess game.

## Features

- **Real-time Analysis**: Get top move suggestions from Stockfish
- **Strategic Explanations**: Claude explains WHY moves are good, not just WHAT to play
- **Position Evaluation**: Understand who's better and why
- **Move Commentary**: Get explanations for moves after they're played
- **Interactive Terminal UI**: Easy-to-use command-line interface

## How It Works

1. **Stockfish** analyzes the position and finds the best moves
2. **Claude** takes those suggestions and explains the strategy, tactics, and threats
3. You get both computer precision AND human understanding

## Prerequisites

### 1. Install Stockfish

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install stockfish
```

**macOS:**
```bash
brew install stockfish
```

**Windows:**
Download from [stockfishchess.org](https://stockfishchess.org/download/)

### 2. Get Claude API Key

1. Go to [console.anthropic.com](https://console.anthropic.com/)
2. Create an account or sign in
3. Navigate to API Keys
4. Create a new API key

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
```bash
cd chess-assistant
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
cp .env.template .env
```

Edit `.env` and add your API key:
```
ANTHROPIC_API_KEY=sk-ant-xxxxx
STOCKFISH_PATH=/usr/games/stockfish  # Adjust if needed
```

## Usage

### Interactive Mode

Run the assistant:
```bash
python main.py
```

### Available Commands

- **`<move>`** - Make a move (e.g., `e4`, `Nf3`, `e2e4`)
  - Supports both SAN (Standard Algebraic Notation) and UCI notation
  
- **`help`** - Get AI assistance for the current position
  - Shows Stockfish's top 3 moves with evaluations
  - Claude provides strategic explanation and recommendations

- **`board`** - Display the current board position

- **`undo`** - Take back the last move

- **`reset`** - Start a new game

- **`quit`** - Exit the program

### Example Session

```
White to move> e4
✓ Move made: e4

Black to move> e5
✓ Move made: e5

White to move> help

🔍 Analyzing position with Stockfish...

📊 Top Moves from Stockfish:
  1. Nf3     +0.30
  2. Bc4     +0.25
  3. Nc3     +0.20

🧠 Getting strategic advice from Claude...

==================================================
CLAUDE'S ADVICE:
==================================================
The position is roughly equal after 1.e4 e5. Both sides have 
developed their center pawns and are ready to develop pieces.

I recommend Nf3 as the best move because:

1. It develops a knight to its ideal square
2. It attacks the e5 pawn, forcing Black to defend
3. It prepares kingside castling
4. It's a flexible move that keeps multiple plans open

The main alternatives (Bc4, Nc3) are also good but slightly less 
flexible. After Nf3, watch for Black's responses - Nc6 is most 
common, defending e5 and developing naturally.
==================================================
```

## Configuration

Edit `config.py` to customize:

- `STOCKFISH_DEPTH`: Analysis depth (default: 20)
  - Higher = better analysis but slower
  
- `STOCKFISH_TIME`: Time limit in seconds (default: 2.0)
  - Higher = more thorough analysis

- `NUM_TOP_MOVES`: Number of top moves to show (default: 3)

## Future Enhancements

Potential features for future versions:

1. **Browser Integration**: Monitor chess.com/lichess games automatically
2. **Game Analysis**: Load PGN files and analyze past games
3. **Opening Book**: Recognize and explain chess openings
4. **Position Patterns**: Identify tactical themes (pins, forks, etc.)
5. **GUI Interface**: Visual board instead of terminal
6. **Training Mode**: Pose puzzle positions and check solutions

## Ethical Usage

⚠️ **Important**: This tool is for **learning and analysis only**

- ✅ Use for post-game analysis
- ✅ Use against computer opponents
- ✅ Use in unrated practice games
- ❌ Do NOT use in rated online games (violates TOS)
- ❌ Do NOT use in tournaments

Using chess engines during rated games is considered cheating and will result in account bans on chess platforms.

## Troubleshooting

### "Error loading Stockfish"
- Verify Stockfish is installed: `which stockfish` (Linux/Mac) or `where stockfish` (Windows)
- Update `STOCKFISH_PATH` in `.env` to match your installation

### "Error initializing Claude"
- Check that `ANTHROPIC_API_KEY` is set correctly in `.env`
- Verify your API key is active at console.anthropic.com
- Make sure you have API credits available

### Slow analysis
- Reduce `STOCKFISH_DEPTH` in `config.py` (try 15 instead of 20)
- Reduce `STOCKFISH_TIME` (try 1.0 instead of 2.0)

## License

This is a personal learning project. Stockfish is GPL v3 licensed. Claude API usage follows Anthropic's terms of service.

## Contributing

This is a learning project! Feel free to fork and enhance it. Some ideas:
- Add PGN export/import
- Create a web interface
- Add position databases
- Implement different skill levels

---

**Happy learning! 🎓♟️**
