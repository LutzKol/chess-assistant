/**
 * Chess Assistant - Automatic Visual Analysis
 * Shows best moves with arrows directly on the chess.com board
 */

(function() {
  'use strict';

  const BACKEND_URL = 'http://localhost:5000';
  const DEBUG = true;

  let lastFen = null;
  let isAnalyzing = false;
  let arrowContainer = null;
  let statusBadge = null;
  let observer = null;
  let autoAnalyzeEnabled = true;
  let playerColor = 'w';

  function log(...args) {
    if (DEBUG) console.log('[ChessAssist]', ...args);
  }

  // ============ BOARD DETECTION ============

  const PIECE_MAP = {
    'wp': 'P', 'wn': 'N', 'wb': 'B', 'wr': 'R', 'wq': 'Q', 'wk': 'K',
    'bp': 'p', 'bn': 'n', 'bb': 'b', 'br': 'r', 'bq': 'q', 'bk': 'k'
  };

  function findBoard() {
    // Try multiple selectors chess.com uses
    const selectors = [
      'wc-chess-board',
      'chess-board',
      '#board-single',
      '#board-play-computer',
      '.board',
      '[class*="board-layout-chessboard"]'
    ];

    for (const sel of selectors) {
      const board = document.querySelector(sel);
      if (board) {
        log('Found board with:', sel);
        return board;
      }
    }

    // Fallback: find via pieces
    const piece = document.querySelector('.piece');
    if (piece) {
      log('Found board via piece parent');
      return piece.parentElement;
    }

    return null;
  }

  function getBoardRect() {
    // Get the actual visual board rectangle
    const board = findBoard();
    if (!board) return null;

    // For wc-chess-board web component, get inner board
    let boardEl = board;
    if (board.tagName === 'WC-CHESS-BOARD') {
      // The actual board is inside - try to get its dimensions
      const rect = board.getBoundingClientRect();
      return rect;
    }

    return board.getBoundingClientRect();
  }

  function isBoardFlipped() {
    const board = findBoard();
    if (!board) return false;

    // Check multiple ways chess.com indicates flipped board
    if (board.classList.contains('flipped')) return true;
    if (board.getAttribute('flipped') === 'true') return true;

    // Check coordinates - if 'a' is on right side, board is flipped
    const coords = document.querySelector('.coordinates-row, .coordinate-light, .coordinate-dark');
    if (coords) {
      const text = coords.textContent;
      if (text && text.trim().startsWith('h')) return true;
    }

    return false;
  }

  function readBoardPosition() {
    const pieces = document.querySelectorAll('.piece');
    if (pieces.length === 0) {
      log('No pieces found');
      return null;
    }

    const squares = Array(8).fill(null).map(() => Array(8).fill(null));

    pieces.forEach(piece => {
      const classes = piece.className.split(' ');
      let pieceType = null;
      let squareClass = null;

      for (const cls of classes) {
        if (PIECE_MAP[cls]) pieceType = PIECE_MAP[cls];
        if (cls.startsWith('square-')) squareClass = cls;
      }

      if (pieceType && squareClass) {
        const num = squareClass.replace('square-', '');
        const file = parseInt(num[0]) - 1;
        const rank = parseInt(num[1]) - 1;
        if (file >= 0 && file < 8 && rank >= 0 && rank < 8) {
          squares[7 - rank][file] = pieceType;
        }
      }
    });

    const fenRows = squares.map(row => {
      let fenRow = '';
      let empty = 0;
      for (const sq of row) {
        if (sq === null) {
          empty++;
        } else {
          if (empty > 0) { fenRow += empty; empty = 0; }
          fenRow += sq;
        }
      }
      if (empty > 0) fenRow += empty;
      return fenRow;
    });

    const turn = detectTurn();
    playerColor = isBoardFlipped() ? 'b' : 'w';

    const fen = `${fenRows.join('/')} ${turn} KQkq - 0 1`;
    log('FEN:', fen);
    return fen;
  }

  function detectTurn() {
    const moves = document.querySelectorAll('.move-text-component, .move-text, [data-ply]');
    return moves.length % 2 === 0 ? 'w' : 'b';
  }

  function isMyTurn() {
    return detectTurn() === playerColor;
  }

  // ============ ARROW DRAWING ============

  function createArrowContainer() {
    // Remove old container if exists
    const old = document.getElementById('chess-assist-arrows');
    if (old) old.remove();

    const boardRect = getBoardRect();
    if (!boardRect) {
      log('Cannot get board rect');
      return null;
    }

    // Create a fixed-position container that overlays the board
    arrowContainer = document.createElement('div');
    arrowContainer.id = 'chess-assist-arrows';
    arrowContainer.style.cssText = `
      position: fixed;
      top: ${boardRect.top}px;
      left: ${boardRect.left}px;
      width: ${boardRect.width}px;
      height: ${boardRect.height}px;
      pointer-events: none;
      z-index: 9999;
    `;

    // Create SVG inside
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', '100%');
    svg.setAttribute('height', '100%');
    svg.setAttribute('viewBox', `0 0 ${boardRect.width} ${boardRect.height}`);
    svg.innerHTML = `
      <defs>
        <marker id="chess-arrowhead" markerWidth="12" markerHeight="8" refX="10" refY="4" orient="auto">
          <polygon points="0 0, 12 4, 0 8" fill="#00ff00" />
        </marker>
      </defs>
    `;

    arrowContainer.appendChild(svg);
    document.body.appendChild(arrowContainer);

    log('Arrow container created at', boardRect.top, boardRect.left, boardRect.width, 'x', boardRect.height);
    return arrowContainer;
  }

  function updateArrowPosition() {
    if (!arrowContainer) return;

    const boardRect = getBoardRect();
    if (!boardRect) return;

    arrowContainer.style.top = `${boardRect.top}px`;
    arrowContainer.style.left = `${boardRect.left}px`;
    arrowContainer.style.width = `${boardRect.width}px`;
    arrowContainer.style.height = `${boardRect.height}px`;

    const svg = arrowContainer.querySelector('svg');
    if (svg) {
      svg.setAttribute('viewBox', `0 0 ${boardRect.width} ${boardRect.height}`);
    }
  }

  function clearArrows() {
    if (!arrowContainer) return;
    const svg = arrowContainer.querySelector('svg');
    if (svg) {
      // Keep defs, remove everything else
      const elements = svg.querySelectorAll('rect, line, circle');
      elements.forEach(el => el.remove());
    }
  }

  function drawBestMove(fromFile, fromRank, toFile, toRank, score) {
    log('Drawing arrow:', fromFile, fromRank, '->', toFile, toRank);

    // Ensure container exists and is positioned correctly
    if (!arrowContainer) {
      createArrowContainer();
    }
    updateArrowPosition();

    if (!arrowContainer) {
      log('Failed to create arrow container');
      return;
    }

    clearArrows();

    const boardRect = getBoardRect();
    if (!boardRect) return;

    const squareSize = boardRect.width / 8;
    const flipped = isBoardFlipped();

    // Convert to visual coordinates
    // Files: 1=a, 8=h. Ranks: 1=bottom, 8=top (when not flipped)
    let visualFromX, visualFromY, visualToX, visualToY;

    if (flipped) {
      // Black's perspective: a1 is top-right
      visualFromX = (8 - fromFile + 0.5) * squareSize;
      visualFromY = (fromRank - 0.5) * squareSize;
      visualToX = (8 - toFile + 0.5) * squareSize;
      visualToY = (toRank - 0.5) * squareSize;
    } else {
      // White's perspective: a1 is bottom-left
      visualFromX = (fromFile - 0.5) * squareSize;
      visualFromY = (8 - fromRank + 0.5) * squareSize;
      visualToX = (toFile - 0.5) * squareSize;
      visualToY = (8 - toRank + 0.5) * squareSize;
    }

    const svg = arrowContainer.querySelector('svg');
    if (!svg) return;

    // Highlight source square (green)
    const fromRect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    fromRect.setAttribute('x', visualFromX - squareSize/2);
    fromRect.setAttribute('y', visualFromY - squareSize/2);
    fromRect.setAttribute('width', squareSize);
    fromRect.setAttribute('height', squareSize);
    fromRect.setAttribute('fill', 'rgba(0, 255, 0, 0.4)');
    svg.appendChild(fromRect);

    // Highlight destination square (blue)
    const toRect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    toRect.setAttribute('x', visualToX - squareSize/2);
    toRect.setAttribute('y', visualToY - squareSize/2);
    toRect.setAttribute('width', squareSize);
    toRect.setAttribute('height', squareSize);
    toRect.setAttribute('fill', 'rgba(0, 100, 255, 0.5)');
    svg.appendChild(toRect);

    // Draw arrow
    const arrow = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    arrow.setAttribute('x1', visualFromX);
    arrow.setAttribute('y1', visualFromY);
    arrow.setAttribute('x2', visualToX);
    arrow.setAttribute('y2', visualToY);
    arrow.setAttribute('stroke', '#00ff00');
    arrow.setAttribute('stroke-width', Math.max(squareSize / 6, 8));
    arrow.setAttribute('stroke-linecap', 'round');
    arrow.setAttribute('marker-end', 'url(#chess-arrowhead)');
    svg.appendChild(arrow);

    // Draw circles at endpoints for visibility
    const fromCircle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    fromCircle.setAttribute('cx', visualFromX);
    fromCircle.setAttribute('cy', visualFromY);
    fromCircle.setAttribute('r', squareSize / 5);
    fromCircle.setAttribute('fill', '#00ff00');
    svg.appendChild(fromCircle);

    log('Arrow drawn successfully');
  }

  // ============ STATUS BADGE ============

  function createStatusBadge() {
    if (statusBadge) return;

    statusBadge = document.createElement('div');
    statusBadge.id = 'chess-assist-status';
    statusBadge.style.cssText = `
      position: fixed;
      top: 10px;
      right: 10px;
      padding: 10px 18px;
      background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
      color: #00ff00;
      border-radius: 25px;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      font-size: 14px;
      font-weight: 600;
      z-index: 999999;
      box-shadow: 0 4px 15px rgba(0,0,0,0.4);
      display: flex;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      border: 2px solid #00ff00;
      transition: all 0.2s ease;
    `;
    statusBadge.innerHTML = '<span class="dot" style="font-size:18px;">●</span> <span class="text">Ready</span>';
    statusBadge.onclick = toggleAutoAnalyze;
    statusBadge.onmouseenter = () => statusBadge.style.transform = 'scale(1.05)';
    statusBadge.onmouseleave = () => statusBadge.style.transform = 'scale(1)';
    document.body.appendChild(statusBadge);
    log('Status badge created');
  }

  function updateStatus(text, type = 'ready') {
    if (!statusBadge) createStatusBadge();

    const dot = statusBadge.querySelector('.dot');
    const textEl = statusBadge.querySelector('.text');

    textEl.textContent = text;

    const colors = {
      ready: '#00ff00',
      analyzing: '#ffff00',
      error: '#ff4444',
      waiting: '#4488ff',
      disabled: '#888888'
    };

    const color = colors[type] || colors.ready;
    dot.style.color = color;
    statusBadge.style.color = color;
    statusBadge.style.borderColor = color;
  }

  function toggleAutoAnalyze() {
    autoAnalyzeEnabled = !autoAnalyzeEnabled;
    if (autoAnalyzeEnabled) {
      updateStatus('Auto ON', 'ready');
      analyzeNow();
    } else {
      updateStatus('Auto OFF', 'disabled');
      clearArrows();
    }
    log('Auto-analyze:', autoAnalyzeEnabled);
  }

  // ============ ANALYSIS ============

  async function analyzeNow() {
    if (isAnalyzing) return;

    const fen = readBoardPosition();
    if (!fen) {
      updateStatus('No board', 'error');
      return;
    }

    // Skip if same position
    if (fen === lastFen) {
      log('Same position, skipping');
      return;
    }

    lastFen = fen;
    isAnalyzing = true;
    updateStatus('Thinking...', 'analyzing');

    try {
      const response = await fetch(`${BACKEND_URL}/stockfish-only`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ fen })
      });

      if (!response.ok) throw new Error(`HTTP ${response.status}`);

      const data = await response.json();
      log('Analysis result:', data);

      if (data.error) throw new Error(data.error);

      if (data.game_over) {
        updateStatus(data.result || 'Game Over', 'ready');
        clearArrows();
        return;
      }

      if (data.best_move) {
        const m = data.best_move;
        drawBestMove(m.from_file, m.from_rank, m.to_file, m.to_rank, m.score);
        updateStatus(`Play ${m.san} (${m.score})`, 'ready');
      } else {
        updateStatus('No moves', 'error');
        clearArrows();
      }

    } catch (err) {
      log('Error:', err.message);
      updateStatus('Offline', 'error');
      clearArrows();
    } finally {
      isAnalyzing = false;
    }
  }

  function analyzeIfNeeded() {
    if (!autoAnalyzeEnabled) return;

    const myTurn = isMyTurn();
    log('My turn:', myTurn, 'Player color:', playerColor);

    if (myTurn) {
      analyzeNow();
    } else {
      updateStatus('Opponent turn', 'waiting');
      clearArrows();
    }
  }

  // ============ OBSERVER ============

  function setupObserver() {
    if (observer) return;

    let debounceTimer = null;

    const handleChange = () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => {
        log('Board changed');
        lastFen = null; // Force re-analysis
        analyzeIfNeeded();
      }, 400);
    };

    observer = new MutationObserver(handleChange);

    // Observe the whole document for piece movements
    observer.observe(document.body, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ['class', 'style', 'transform']
    });

    // Also update arrow position on scroll/resize
    window.addEventListener('scroll', updateArrowPosition);
    window.addEventListener('resize', () => {
      updateArrowPosition();
      createArrowContainer(); // Recreate on resize
    });

    log('Observer started');
  }

  // ============ INIT ============

  function init() {
    log('=== Chess Assistant Starting ===');

    let attempts = 0;
    const maxAttempts = 30;

    const tryInit = () => {
      attempts++;

      const pieces = document.querySelectorAll('.piece');
      log(`Init attempt ${attempts}, pieces found: ${pieces.length}`);

      if (pieces.length > 0) {
        log('Board detected!');
        createStatusBadge();
        createArrowContainer();
        setupObserver();

        // Initial analysis after short delay
        setTimeout(analyzeIfNeeded, 800);

        log('=== Chess Assistant Ready ===');
      } else if (attempts < maxAttempts) {
        setTimeout(tryInit, 1000);
      } else {
        log('Board not found');
        createStatusBadge();
        updateStatus('No board found', 'error');
      }
    };

    tryInit();
  }

  // Start
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.addEventListener('load', init);

})();
