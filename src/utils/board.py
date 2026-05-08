# Utils - Board

"""Board rendering utilities."""

from src.types.board import BoardState, Piece, Color, PieceType, Square


def render_board(board: BoardState) -> str:
    """Render the board as a string for terminal display.
    
    Args:
        board: The board state to render
    
    Returns:
        Formatted string representation of the board
    """
    lines = []
    
    # Header
    lines.append("")
    lines.append("  +---+---+---+---+---+---+---+---+")
    
    # Board rows (rank 8 to rank 1)
    for rank in range(7, -1, -1):
        rank_str = str(rank + 1)
        line = f"{rank_str} |"
        
        for file in range(8):
            square = Square(file=file, rank=rank)
            piece = board.get(square)
            
            if piece:
                symbol = piece.piece_type.symbol(piece.color)
                line += f" {symbol} |"
            else:
                line += "   |"
        
        lines.append(line)
        lines.append("  +---+---+---+---+---+---+---+---+")
    
    # Footer
    lines.append("    a   b   c   d   e   f   g   h")
    lines.append("")
    
    return "\n".join(lines)


def get_square_color(square: Square) -> str:
    """Get the color of a square for highlighting."""
    is_dark = (square.file + square.rank) % 2 == 1
    return "black" if is_dark else "white"
