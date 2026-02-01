import anthropic
import chess
from typing import List, Dict
import config


class ClaudeAdvisor:
    """Chess advisor using Claude for strategic explanations."""
    
    def __init__(self, api_key: str = config.CLAUDE_API_KEY):
        """Initialize Claude client.
        
        Args:
            api_key: Anthropic API key
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def get_move_advice(
        self, 
        board: chess.Board, 
        top_moves: List[Dict],
        move_history: List[str] = None
    ) -> str:
        """Get strategic advice for the current position.
        
        Args:
            board: Current chess board
            top_moves: List of top moves from engine analysis
            move_history: Optional list of moves in SAN notation
            
        Returns:
            Claude's strategic explanation
        """
        # Build the prompt
        fen = board.fen()
        turn = "White" if board.turn == chess.WHITE else "Black"
        
        moves_text = self._format_moves(top_moves)
        history_text = self._format_history(move_history) if move_history else "No previous moves."
        
        prompt = f"""You are a chess coach helping a player understand the current position.

Current Position (FEN): {fen}
Turn to move: {turn}

Move History:
{history_text}

Stockfish Analysis (Top {len(top_moves)} moves):
{moves_text}

Please provide:
1. A brief assessment of the current position (who's better and why)
2. Recommendation on which move to play
3. Strategic explanation of WHY this move is best (tactics, positional factors, threats)
4. Any warnings about opponent's possible responses

Keep your response concise and focused on practical advice."""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )
        
        return message.content[0].text
    
    def explain_move(self, board: chess.Board, move: chess.Move, score_change: float = None) -> str:
        """Explain why a move was played after it's been made.
        
        Args:
            board: Board position AFTER the move
            move: The move that was just played
            score_change: Change in evaluation (optional)
            
        Returns:
            Explanation of the move
        """
        # Go back one move to get the position before
        board_copy = board.copy()
        board_copy.pop()
        move_san = board_copy.san(move)
        
        turn = "White" if not board.turn else "Black"  # Opposite since move was made
        
        score_text = ""
        if score_change is not None:
            score_text = f"\nEvaluation change: {score_change:+.2f}"
        
        prompt = f"""A {turn} player just played {move_san} in this position.

Position before move (FEN): {board_copy.fen()}
{score_text}

Briefly explain (2-3 sentences):
1. What this move accomplishes
2. Whether it's a good move and why"""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=300,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )
        
        return message.content[0].text
    
    def _format_moves(self, top_moves: List[Dict]) -> str:
        """Format top moves for the prompt."""
        lines = []
        for move_info in top_moves:
            move_san = move_info['san']
            score = move_info['pov_score']
            rank = move_info['rank']
            
            # Format score nicely
            if score.is_mate():
                score_str = f"Mate in {score.mate()}"
            else:
                cp = score.score() / 100.0  # Convert centipawns to pawns
                score_str = f"{cp:+.2f}"
            
            lines.append(f"{rank}. {move_san} ({score_str})")
        
        return "\n".join(lines)
    
    def _format_history(self, move_history: List[str]) -> str:
        """Format move history for display."""
        if not move_history:
            return "No moves yet."
        
        # Format as "1. e4 e5 2. Nf3 Nc6" etc
        formatted = []
        for i in range(0, len(move_history), 2):
            move_num = (i // 2) + 1
            white_move = move_history[i]
            black_move = move_history[i + 1] if i + 1 < len(move_history) else ""
            
            if black_move:
                formatted.append(f"{move_num}. {white_move} {black_move}")
            else:
                formatted.append(f"{move_num}. {white_move}")
        
        return " ".join(formatted)
