# Config - Board

"""Board dimensions and initial layout."""

# Board dimensions
BOARD_SIZE = 8
FILES = 'abcdefgh'
RANKS = '12345678'

# Initial board setup (from white's perspective, rank 0 is rank 1)
INITIAL_BOARD_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

# Piece values for evaluation
PIECE_VALUES = {
    'pawn': 100,
    'knight': 320,
    'bishop': 330,
    'rook': 500,
    'queen': 900,
    'king': 20000,
}
