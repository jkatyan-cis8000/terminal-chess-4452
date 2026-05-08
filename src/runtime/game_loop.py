# Runtime - Game Loop

"""Game loop orchestration and main game flow."""

from src.types.board import BoardState, Color
from src.types.move import Move
from src.config.pieces import PIECE_SYMBOLS
from src.utils.board import render_board
from src.providers.move_validator import MoveValidator
from src.service.game import ChessGame
from src.providers.check_detection import CheckDetector
from src.providers.move_execution import MoveExecutor
from src.utils.notation import parse_move_input, format_move


class GameLoop:
    """Manages the game loop and player interactions."""
    
    def __init__(self):
        """Initialize the game loop."""
        self.game = ChessGame()
        self.check_detector = CheckDetector(self.game.board, self.game.en_passant_target)
    
    def run(self) -> None:
        """Run the main game loop."""
        print("Terminal Chess - Welcome!")
        print("Use standard algebraic notation (e.g., 'e2e4', 'Ke8', 'O-O')")
        print("Type 'quit' to exit\n")
        
        while not self.check_detector.is_checkmate(self.game.current_turn):
            self._display_board()
            self._display_status()
            
            move = self._get_player_move()
            if move is None:
                continue
            
            if not self.game.execute_move(move):
                print("Invalid move. Try again.")
                continue
            
            if self.game.is_game_over:
                break
            
            self.game.switch_turn()
        
        self._display_final_status()
    
    def _display_board(self) -> None:
        """Display the current board state."""
        print(render_board(self.game.board))
    
    def _display_status(self) -> None:
        """Display current game status."""
        status = self.check_detector.get_check_status(self.game.current_turn)
        turn_name = "White" if self.game.current_turn == Color.WHITE else "Black"
        
        if status == 'check':
            print(f"{turn_name} is in check!")
        elif status == 'checkmate':
            print(f"Checkmate! {turn_name} loses.")
        elif status == 'stalemate':
            print("Stalemate! The game is a draw.")
        else:
            print(f"{turn_name}'s turn")
    
    def _get_player_move(self) -> Move | None:
        """Get a move from the player."""
        turn_name = "White" if self.game.current_turn == Color.WHITE else "Black"
        user_input = input(f"{turn_name}> ").strip()
        
        if user_input.lower() == 'quit':
            return None
        
        move = parse_move_input(user_input, self.game.board, self.game.current_turn)
        return move
    
    def _display_final_status(self) -> None:
        """Display final game status."""
        print("\n=== Game Over ===")
        status = self.check_detector.get_check_status(self.game.current_turn)
        turn_name = "White" if self.game.current_turn == Color.WHITE else "Black"
        
        if status == 'checkmate':
            winner = "Black" if self.game.current_turn == Color.WHITE else "White"
            print(f"Checkmate! {winner} wins!")
        elif status == 'stalemate':
            print("Stalemate! The game is a draw.")
        else:
            print("Game ended prematurely.")
