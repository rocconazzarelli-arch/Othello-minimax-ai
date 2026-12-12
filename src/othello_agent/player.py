import math
import random
import numpy as np

from . import weights


class OthelloAgent:
    """
    Othello player: positional evaluation, minimax and alpha-beta pruning.

    The public methods keep the Portuguese names required by the course engine
    (``nova_partida`` = new game, ``escolhe_jogada`` = choose a move, ``informa_*`` = notifications).
    English aliases are defined at the end of the class.
    """

    def __init__(self):
        # Board layout and weights from weights.py
        self._weight_index = weights.weight_index
        self._weight_squares = weights.squares_by_weight
        self._first_player_weights = weights.first_player_weights
        self._second_player_weights = weights.second_player_weights

        self._rows = len(self._weight_index)
        self._columns = len(self._weight_index[0])

        # Set when a game starts
        self._player = None         # +1 or -1 (or whatever the environment uses)
        self._weights = None          # active weight table for this player

        # Search parameters – tune if you hit time problems
        self._max_depth_midgame = 4  # depth when there are still many empty squares
        self._max_depth_endgame = 6  # deeper search in late game (fewer empty squares)

    # ======================================================================
    # REQUIRED INTERFACE METHODS
    # ======================================================================

    def nova_partida(self, game, player, opponent_id=None):
        """
        Called at the start of each game.

        :param game: Initial game state.
        :param player: This player's ID: 1 moves first, -1 second.
        :param opponent_id: Optional opponent ID (unused here).
        """
        self._player = player
        # Choose corresponding weight table depending on whether we are
        # first or second player.
        self._weights = self._first_player_weights if player == 1 else self._second_player_weights

    def escolhe_jogada(self, game):
        """
        Main decision method. Chooses the move using minimax + alpha-beta.
        """
        moves = game.jogadas_legais()

        # If only one legal move, don't overthink it
        if len(moves) == 1:
            return moves[0]

        # Decide search depth based on how many empty squares remain
        empty = self._count_empty(game)
        if empty <= 10:
            max_depth = self._max_depth_endgame
        else:
            max_depth = self._max_depth_midgame

        # ROOT: we are the maximizing player
        best_value = -math.inf
        best_move = random.choice(moves)  # fallback in case of tie

        # Simple move ordering at root: evaluate 1-ply to sort moves
        ordered_moves = sorted(
            moves,
            key=lambda j: self._evaluate_move(game=game, move=j),
            reverse=True
        )

        for move in ordered_moves:
            next_game = game.joga(move)
            value = self._minimax(
                game=next_game,
                depth=max_depth - 1,
                alpha=-math.inf,
                beta=math.inf,
                maximizing=False  # after we move, opponent moves
            )
            if value > best_value:
                best_value = value
                best_move = move

        return best_move

    def informa_propria_jogada(self, board_before, move, board_after):
        """
        We ignore this info for now (no learning online).
        You could log or implement online learning here if allowed.
        """
        pass

    def informa_jogada_oponente(self, board_before, move, board_after):
        """
        We ignore this info for now (no opponent modelling).
        """
        pass

    def informa_fim(self, final_game):
        """
        Called at the end of the game. Could be used to update statistics or
        learning. We keep it empty to stay deterministic.
        """
        pass

    # ======================================================================
    # SEARCH: MINIMAX + ALPHA-BETA
    # ======================================================================

    def _minimax(self, game, depth, alpha, beta, maximizing):
        """
        Standard minimax with alpha-beta pruning.
        We alternate between maximizing (our turn) and minimizing (opponent).
        """
        moves = game.jogadas_legais()

        # Terminal node or depth limit
        if depth == 0 or not moves:
            return self._evaluate(game)

        if maximizing:
            value = -math.inf
            # Optional: simple ordering by static eval
            for move in moves:
                next_game = game.joga(move)
                child = self._minimax(next_game, depth - 1, alpha, beta, False)
                value = max(value, child)
                alpha = max(alpha, value)
                if beta <= alpha:
                    break  # beta cut-off
            return value
        else:
            value = math.inf
            for move in moves:
                next_game = game.joga(move)
                child = self._minimax(next_game, depth - 1, alpha, beta, True)
                value = min(value, child)
                beta = min(beta, value)
                if beta <= alpha:
                    break  # alpha cut-off
            return value

    # ======================================================================
    # EVALUATION
    # ======================================================================

    def _count_empty(self, game):
        """
        Counts empty cells on the board, assuming game.posicao((i,j)) == 0
        means empty.
        """
        empty = 0
        for i in range(self._rows):
            for j in range(self._columns):
                if game.posicao((i, j)) == 0:
                    empty += 1
        return empty

    def _weighted_sum(self, game):
        """
        Linear combination of board values and learned weights.
        This is the core heuristic.
        """
        val = 0.0
        for i in range(self._rows):
            for j in range(self._columns):
                p = game.posicao((i, j))
                if p != 0:
                    # indice_coeficientes[i][j] gives index into the weight table
                    idx = self._weight_index[i][j]
                    val += p * self._weights[idx]

        # Perspective: if we are player -1, invert
        # (Assuming pieces of player 1 are +1, player 2 are -1)
        if self._player == -1:
            val = -val

        return val

    def _evaluate(self, game):
        """
        Smooth bounded evaluation using tanh.
        Result in [-1, 1], where >0 is good for us, <0 is bad.
        """
        raw = self._weighted_sum(game)
        # scaling not strictly necessary, but helps avoid saturation if weights are huge
        return float(np.tanh(raw / 100.0))

    def _evaluate_move(self, game, move):
        """
        Quick static evaluation of a move (1-ply), used for move ordering.
        """
        try:
            after = game.joga(move)
        except Exception:
            # Illegal or problematic move: treat as very bad
            return -1e9
        return self._evaluate(after)

    # English aliases of the course interface
    new_game = nova_partida
    choose_move = escolhe_jogada


# ======================================================================
# FACTORY FUNCTION REQUIRED BY THE ASSIGNMENT
# ======================================================================

def create_agent():
    """Returns a new agent. The course's evaluation script calls it as ``cria_jogador``."""
    return OthelloAgent()


# Names required by the course's evaluation scripts.
cria_jogador = create_agent
crea_player = create_agent
JogadorFortissimo = OthelloAgent
