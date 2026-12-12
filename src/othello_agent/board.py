"""A small immutable Othello board, so the agent can be played without an external engine."""

from __future__ import annotations

SIZE = 8
BLACK, WHITE, EMPTY = 1, -1, 0
_DIRECTIONS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]

Move = tuple[int, int]


class Board:
    """One position. ``play`` returns a new board and never changes the current one."""

    __slots__ = ("cells", "turn", "_moves")

    #: Positions created since the last reset. Used to measure how much the search explores.
    created = 0

    def __init__(self, cells: tuple[int, ...] | None = None, turn: int = BLACK) -> None:
        if cells is None:
            start = [EMPTY] * (SIZE * SIZE)
            start[3 * SIZE + 4] = start[4 * SIZE + 3] = BLACK
            start[3 * SIZE + 3] = start[4 * SIZE + 4] = WHITE
            cells = tuple(start)
        self.cells = cells
        self.turn = turn
        self._moves: list[Move] | None = None

    def at(self, square: Move) -> int:
        return self.cells[square[0] * SIZE + square[1]]

    def flips(self, square: Move) -> list[int]:
        """Indices of the discs turned over by playing on ``square`` (empty if the move is illegal)."""
        row, column = square
        if self.cells[row * SIZE + column] != EMPTY:
            return []
        turned: list[int] = []
        for dr, dc in _DIRECTIONS:
            line: list[int] = []
            r, c = row + dr, column + dc
            while 0 <= r < SIZE and 0 <= c < SIZE and self.cells[r * SIZE + c] == -self.turn:
                line.append(r * SIZE + c)
                r, c = r + dr, c + dc
            if line and 0 <= r < SIZE and 0 <= c < SIZE and self.cells[r * SIZE + c] == self.turn:
                turned += line
        return turned

    def legal_moves(self) -> list[Move]:
        if self._moves is None:
            self._moves = [(r, c) for r in range(SIZE) for c in range(SIZE) if self.flips((r, c))]
        return self._moves

    def play(self, square: Move) -> Board:
        turned = self.flips(square)
        if not turned:
            raise ValueError(f"Illegal move: {square}")
        cells = list(self.cells)
        cells[square[0] * SIZE + square[1]] = self.turn
        for index in turned:
            cells[index] = self.turn
        Board.created += 1
        following = Board(tuple(cells), -self.turn)
        # A player without legal moves passes.
        return following if following.legal_moves() else Board(following.cells, self.turn)

    def count(self, colour: int) -> int:
        return self.cells.count(colour)

    @property
    def over(self) -> bool:
        return not self.legal_moves()

    def __str__(self) -> str:
        symbols = {BLACK: "●", WHITE: "○", EMPTY: "·"}
        rows = [f"{r + 1} " + " ".join(symbols[self.at((r, c))] for c in range(SIZE)) for r in range(SIZE)]
        return "  a b c d e f g h\n" + "\n".join(rows)

    # Names used by the course engine, which the agent relies on.
    jogadas_legais = legal_moves
    joga = play
    posicao = at
