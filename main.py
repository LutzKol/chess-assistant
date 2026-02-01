#!/usr/bin/env python3
"""Chess Assistant - AI-powered chess coach using Stockfish and Claude."""

import chess
import sys
from typing import Optional
from chess_engine import ChessEngine
from claude_advisor import ClaudeAdvisor
import config


class ChessAssistant:
    """Main chess assistant application."""
    
    def __init__(self):
        """Initialize the chess assistant."""
        print("🤖 Initializing Chess Assistant...")
        print("⚙️  Loading Stockfish engine...")
        
        try:
            self.engine = ChessEngine()
            print(f"✓ Stockfish loaded (depth: {config.STOCKFISH_DEPTH})")
        except Exception as e:
            print(f"❌ Error loading Stockfish: {e}")
            print(f"   Make sure Stockfish is installed and path is correct: {config.STOCKFISH_PATH}")
            sys.exit(1)
        
        print("⚙️  Initializing Claude advisor...")
        try:
            self.advisor = ClaudeAdvisor()
            print("✓ Claude initialized")
        except Exception as e:
            print(f"❌ Error initializing Claude: {e}")
            print("   Make sure ANTHROPIC_API_KEY is set in .env file")
            sys.exit(1)
        
        self.board = chess.Board()
        self.move_history = []
        print("\n✓ Chess Assistant ready!\n")
    
    def display_board(self):
        """Display the current board state."""
        print("\n" + "=" * 50)
        print(self.board)
        print("=" * 50)
        print(f"FEN: {self.board.fen()}")
        print(f"Turn: {'White' if self.board.turn == chess.WHITE else 'Black'}")
        print("=" * 50 + "\n")
    
    def get_assistance(self):
        """Get move suggestions and strategic advice."""
        if self.board.is_game_over():
            print("Game is over!")
            self._show_game_result()
            return
        
        print("🔍 Analyzing position with Stockfish...")
        top_moves = self.engine.analyze_position(self.board, num_moves=config.NUM_TOP_MOVES)
        
        if not top_moves:
            print("No legal moves available.")
            return
        
        print("\n📊 Top Moves from Stockfish:")
        for move_info in top_moves:
            score = move_info['pov_score']
            if score.is_mate():
                score_str = f"Mate in {score.mate()}"
            else:
                cp = score.score() / 100.0
                score_str = f"{cp:+.2f}"
            
            print(f"  {move_info['rank']}. {move_info['san']:8} {score_str}")
        
        print("\n🧠 Getting strategic advice from Claude...")
        advice = self.advisor.get_move_advice(self.board, top_moves, self.move_history)
        
        print("\n" + "=" * 50)
        print("CLAUDE'S ADVICE:")
        print("=" * 50)
        print(advice)
        print("=" * 50 + "\n")
    
    def make_move(self, move_str: str) -> bool:
        """Make a move on the board.
        
        Args:
            move_str: Move in SAN or UCI notation
            
        Returns:
            True if move was successful, False otherwise
        """
        try:
            # Try parsing as SAN first, then UCI
            try:
                move = self.board.parse_san(move_str)
            except:
                move = chess.Move.from_uci(move_str)
            
            if move not in self.board.legal_moves:
                print(f"❌ Illegal move: {move_str}")
                return False
            
            move_san = self.board.san(move)
            self.board.push(move)
            self.move_history.append(move_san)
            
            print(f"✓ Move made: {move_san}")
            return True
            
        except Exception as e:
            print(f"❌ Error parsing move '{move_str}': {e}")
            return False
    
    def _show_game_result(self):
        """Display the game result."""
        if self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            print(f"Checkmate! {winner} wins!")
        elif self.board.is_stalemate():
            print("Stalemate! Game is a draw.")
        elif self.board.is_insufficient_material():
            print("Draw by insufficient material.")
        elif self.board.is_fifty_moves():
            print("Draw by fifty-move rule.")
        elif self.board.is_repetition():
            print("Draw by threefold repetition.")
        else:
            print("Game over!")
    
    def interactive_mode(self):
        """Run interactive mode where user inputs moves manually."""
        print("=" * 50)
        print("CHESS ASSISTANT - INTERACTIVE MODE")
        print("=" * 50)
        print("\nCommands:")
        print("  <move>     - Make a move (e.g., 'e4', 'Nf3', 'e2e4')")
        print("  help       - Get AI assistance for current position")
        print("  board      - Display current board")
        print("  undo       - Undo last move")
        print("  reset      - Start new game")
        print("  quit       - Exit the program")
        print("=" * 50 + "\n")
        
        self.display_board()
        
        while True:
            try:
                turn = "White" if self.board.turn == chess.WHITE else "Black"
                user_input = input(f"{turn} to move> ").strip()
                
                if not user_input:
                    continue
                
                cmd = user_input.lower()
                
                if cmd == "quit" or cmd == "exit":
                    print("👋 Thanks for using Chess Assistant!")
                    break
                
                elif cmd == "help":
                    self.get_assistance()
                
                elif cmd == "board":
                    self.display_board()
                
                elif cmd == "undo":
                    if len(self.board.move_stack) > 0:
                        self.board.pop()
                        if self.move_history:
                            self.move_history.pop()
                        print("✓ Move undone")
                        self.display_board()
                    else:
                        print("❌ No moves to undo")
                
                elif cmd == "reset":
                    self.board.reset()
                    self.move_history = []
                    print("✓ New game started")
                    self.display_board()
                
                else:
                    # Try to make a move
                    if self.make_move(user_input):
                        self.display_board()
                        
                        if self.board.is_game_over():
                            self._show_game_result()
                            
                            restart = input("\nStart new game? (y/n): ").strip().lower()
                            if restart == 'y':
                                self.board.reset()
                                self.move_history = []
                                self.display_board()
                            else:
                                break
            
            except KeyboardInterrupt:
                print("\n👋 Thanks for using Chess Assistant!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def close(self):
        """Clean up resources."""
        print("\n🔧 Closing chess engine...")
        self.engine.close()
        print("✓ Done")


def main():
    """Main entry point."""
    assistant = ChessAssistant()
    
    try:
        assistant.interactive_mode()
    finally:
        assistant.close()


if __name__ == "__main__":
    main()
