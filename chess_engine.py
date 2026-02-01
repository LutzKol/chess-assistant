import chess
import chess.engine
from typing import List, Dict, Optional
import config


class ChessEngine:
    """Wrapper for Stockfish chess engine."""
    
    def __init__(self, stockfish_path: str = config.STOCKFISH_PATH):
        """Initialize the chess engine.
        
        Args:
            stockfish_path: Path to Stockfish binary
        """
        self.engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)
        self.depth = config.STOCKFISH_DEPTH
        self.time_limit = config.STOCKFISH_TIME
        
    def analyze_position(self, board: chess.Board, num_moves: int = 3) -> List[Dict]:
        """Analyze current position and return top moves with evaluations.
        
        Args:
            board: Current chess board position
            num_moves: Number of top moves to return
            
        Returns:
            List of dicts with 'move', 'score', and 'pov_score' keys
        """
        info = self.engine.analyse(
            board, 
            chess.engine.Limit(depth=self.depth, time=self.time_limit),
            multipv=num_moves  # Multi-PV for top N moves
        )
        
        results = []
        for i, pv_info in enumerate(info):
            move = pv_info.get('pv')[0] if pv_info.get('pv') else None
            score = pv_info.get('score')
            
            if move and score:
                # Convert score to centipawns from current player's perspective
                pov_score = score.white() if board.turn == chess.WHITE else score.black()
                
                results.append({
                    'move': move,
                    'san': board.san(move),  # Standard algebraic notation
                    'score': score,
                    'pov_score': pov_score,
                    'rank': i + 1
                })
        
        return results
    
    def get_best_move(self, board: chess.Board) -> Optional[chess.Move]:
        """Get the single best move for current position.
        
        Args:
            board: Current chess board position
            
        Returns:
            Best move or None if game is over
        """
        result = self.engine.play(
            board,
            chess.engine.Limit(depth=self.depth, time=self.time_limit)
        )
        return result.move
    
    def evaluate_position(self, board: chess.Board) -> Dict:
        """Get static evaluation of current position.
        
        Args:
            board: Current chess board position
            
        Returns:
            Dict with evaluation details
        """
        info = self.engine.analyse(
            board,
            chess.engine.Limit(depth=self.depth, time=self.time_limit)
        )
        
        score = info.get('score')
        pov_score = score.white() if board.turn == chess.WHITE else score.black()
        
        return {
            'score': score,
            'pov_score': pov_score,
            'turn': 'White' if board.turn == chess.WHITE else 'Black'
        }
    
    def close(self):
        """Close the engine."""
        self.engine.quit()
