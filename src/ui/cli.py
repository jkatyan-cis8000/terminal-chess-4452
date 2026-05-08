# UI - CLI

"""Command-line interface for terminal chess."""

from src.types.board import Color
from src.types.move import Move
from src.config.pieces import PIECE_SYMBOLS
from src.utils.board import render_board
from src.service.game import ChessGame
from src.providers.check_detection import CheckDetector
from src.providers.move_execution import MoveExecutor
from src.utils.notation import parse_move_input


class CLI:
    """Command-line interface for chess game."""
    
    def __init__(self, game: ChessGame | None = None):
        """Initialize the CLI.
        
        Args:
            game: Optional ChessGame instance (creates new if None)
        """
        self.game = game or ChessGame()
        self.check_detector = CheckDetector(self.game.board, self.game.en_passant_target)
    
    def start(self) -> None:
        """Start the interactive CLI session."""
        print("Terminal Chess - Welcome!")
        print("Enter moves in algebraic notation (e.g., e2e4, Nf3, O-O)")
        print("Commands: 'quit', 'save <file>', 'load <file>', 'resign'\n")
        
        while not self.check_detector.is_checkmate(self.game.current_turn):
            self._prompt_and_handle_move()
        
        self._show_final_result()
    
    def _prompt_and_handle_move(self) -> None:
        """Prompt for and handle a player move."""
        self._show_board()
        self._show_status()
        
        user_input = input(f"{self._turn_name()}> ").strip()
        
        if user_input.lower() == 'quit':
            print("Game exited.")
            return
        
        if user_input.lower() == 'resign':
            self._resign()
            return
        
        if user_input.startswith('save '):
            filename = user_input[5:]
            self._save_game(filename)
            return
        
        if user_input.startswith('load '):
            filename = user_input[5:]
            self._load_game(filename)
            return
        
        move = parse_move_input(user_input, self.game.board, self.game.current_turn)
        
        if move is None:
            print("Invalid move format. Try again.")
            return
        
        if not self.game.execute_move(move):
            print("Invalid move. Try again.")
            return
    
    def _show_board(self) -> None:
        """Display the board."""
        print(render_board(self.game.board))
    
    def _show_status(self) -> None:
        """Display current game status."""
        status = self.check_detector.get_check_status(self.game.current_turn)
        
        if status == 'check':
            print(f"{self._turn_name()} is in check!")
        elif status == 'checkmate':
            print(f"Checkmate! {self._opponent_name()} wins.")
        elif status == 'stalemate':
            print("Stalemate! The game is a draw.")
    
    def _show_final_result(self) -> None:
        """Show final game result."""
        status = self.check_detector.get_check_status(self.game.current_turn)
        
        if status == 'checkmate':
            winner = self._opponent_name()
            print(f"\nCheckmate! {winner} wins!")
        elif status == 'stalemate':
            print("\nStalemate! The game is a draw.")
    
    def _turn_name(self) -> str:
        """Get the name of current player."""
        return "White" if self.game.current_turn == Color.WHITE else "Black"
    
    def _opponent_name(self) -> str:
        """Get the name of opponent."""
        return "Black" if self.game.current_turn == Color.WHITE else "White"
    
    def _resign(self) -> None:
        """Handle resignation."""
        print(f"{self._turn_name()} resigns. {self._opponent_name()} wins!")
    
    def _save_game(self, filename: str) -> None:
        """Save current game state."""
        try:
            self.game.save_to_file(filename)
            print(f"Game saved to {filename}")
        except Exception as e:
            print(f"Failed to save: {e}")
    
    def _load_game(self, filename: str) -> None:
        """Load game state from file."""
        try:
            loaded = ChessGame.load_from_file(filename)
            self.game = loaded
            self.check_detector = CheckDetector(self.game.board, self.game.en_passant_target)
            print(f"Game loaded from {filename}")
        except Exception as e:
            print(f"Failed to load: {e}")
