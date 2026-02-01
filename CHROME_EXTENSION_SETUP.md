# Chess Assistant Chrome Extension Setup

## Project Structure

```
chess-assistant/
├── backend/
│   └── server.py          # Flask API server
├── chrome-extension/
│   ├── manifest.json      # Extension config
│   ├── content.js         # Board reading script
│   ├── sidebar.css        # Sidebar styles
│   ├── background.js      # Service worker
│   ├── popup.html         # Extension popup
│   ├── popup.js
│   └── icons/
│       ├── icon16.png
│       ├── icon48.png
│       └── icon128.png
├── chess_engine.py        # Stockfish wrapper
├── claude_advisor.py      # Claude API wrapper
├── config.py              # Configuration
└── .env                   # Your API keys
```

## Step 1: Start the Backend Server

The backend server must be running for the extension to work. It handles Stockfish analysis and Claude API calls.

Open a terminal and run:

```bash
cd C:\Users\kolle\chess-assistant
python backend/server.py
```

You should see:
```
==================================================
Chess Assistant Backend Server
==================================================
Stockfish ready!
Claude ready!

Server starting on http://localhost:5000
```

**Keep this terminal open while using the extension.**

## Step 2: Load the Chrome Extension

1. Open Chrome and go to: `chrome://extensions/`

2. Enable **Developer mode** (toggle in top-right corner)

3. Click **Load unpacked**

4. Navigate to and select: `C:\Users\kolle\chess-assistant\chrome-extension`

5. The extension should appear with a purple knight icon

## Step 3: Use the Extension

1. Go to chess.com and start or watch a game
   - Works on: `chess.com/game/*`, `chess.com/play/*`, `chess.com/live/*`

2. A sidebar will appear on the right side of the page

3. Click **"Get Advice"** to analyze the current position

4. The sidebar will show:
   - **Top 3 moves** from Stockfish with evaluations
   - **Strategic advice** from Claude explaining the best move

## Troubleshooting

### "Backend not running" error

Make sure the backend server is running:
```bash
cd C:\Users\kolle\chess-assistant
python backend/server.py
```

### Sidebar doesn't appear

- Refresh the chess.com page
- Make sure you're on a game page (not the homepage)
- Check the Chrome console (F12) for errors

### Extension not loading

- Make sure Developer mode is enabled
- Try removing and re-adding the extension
- Check for errors in `chrome://extensions/`

### Board position not detected

- The extension reads piece positions from chess.com's HTML
- If chess.com updates their site, the selectors may need updating
- Check the browser console for "Board not found" messages

## Security Notes

- Your Anthropic API key stays secure in the `.env` file on your computer
- The extension only communicates with `localhost:5000` (your backend)
- No data is sent to external servers except the Anthropic API

## Updating

If you make changes to the extension files:
1. Go to `chrome://extensions/`
2. Click the refresh icon on the Chess Assistant extension

If you make changes to the backend:
1. Stop the server (Ctrl+C)
2. Restart it: `python backend/server.py`
