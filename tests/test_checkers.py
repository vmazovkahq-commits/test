import unittest

from checkers import BOARD_SIZE, CheckersGame


def make_game(board=None, turn="white"):
    game = CheckersGame.__new__(CheckersGame)
    game.board = board if board is not None else [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    game.turn = turn
    game.selected = None
    game.available_moves = []
    game.must_continue_from = None
    game.game_over = False
    game.draw = lambda: None
    return game


class CheckersGameLogicTests(unittest.TestCase):
    def test_start_board_has_expected_piece_count_and_layout(self):
        game = make_game()
        board = game.create_start_board()

        white_positions = [
            (row, col)
            for row in range(BOARD_SIZE)
            for col in range(BOARD_SIZE)
            if board[row][col] == "w"
        ]
        black_positions = [
            (row, col)
            for row in range(BOARD_SIZE)
            for col in range(BOARD_SIZE)
            if board[row][col] == "b"
        ]

        self.assertEqual(len(white_positions), 12)
        self.assertEqual(len(black_positions), 12)
        self.assertTrue(all(row in (5, 6, 7) and game.is_dark(row, col) for row, col in white_positions))
        self.assertTrue(all(row in (0, 1, 2) and game.is_dark(row, col) for row, col in black_positions))

    def test_men_move_forward_only_without_capture(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[5][2] = "w"
        board[2][3] = "b"
        game = make_game(board)

        self.assertEqual(
            game.get_piece_simple_moves(5, 2),
            [
                {"from": (5, 2), "to": (4, 1), "capture": None},
                {"from": (5, 2), "to": (4, 3), "capture": None},
            ],
        )
        self.assertEqual(
            game.get_piece_simple_moves(2, 3),
            [
                {"from": (2, 3), "to": (3, 2), "capture": None},
                {"from": (2, 3), "to": (3, 4), "capture": None},
            ],
        )

    def test_man_can_capture_in_any_diagonal_direction(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[3][3] = "w"
        board[2][2] = "b"
        board[2][4] = "b"
        board[4][2] = "b"
        board[4][4] = "b"
        game = make_game(board)

        captures = game.get_piece_captures(3, 3)

        self.assertCountEqual(
            captures,
            [
                {"from": (3, 3), "to": (1, 1), "capture": (2, 2)},
                {"from": (3, 3), "to": (1, 5), "capture": (2, 4)},
                {"from": (3, 3), "to": (5, 1), "capture": (4, 2)},
                {"from": (3, 3), "to": (5, 5), "capture": (4, 4)},
            ],
        )

    def test_capture_move_removes_enemy_and_switches_turn(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[0][1] = "b"
        board[5][2] = "w"
        board[4][3] = "b"
        game = make_game(board, turn="white")

        game.make_move({"from": (5, 2), "to": (3, 4), "capture": (4, 3)})

        self.assertIsNone(game.board[5][2])
        self.assertIsNone(game.board[4][3])
        self.assertEqual(game.board[3][4], "w")
        self.assertEqual(game.turn, "black")
        self.assertFalse(game.game_over)

    def test_capture_chain_keeps_same_turn_and_requires_continuation(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[5][0] = "w"
        board[4][1] = "b"
        board[2][3] = "b"
        game = make_game(board, turn="white")

        game.make_move({"from": (5, 0), "to": (3, 2), "capture": (4, 1)})

        self.assertEqual(game.turn, "white")
        self.assertEqual(game.selected, (3, 2))
        self.assertEqual(game.must_continue_from, (3, 2))
        self.assertEqual(
            game.available_moves,
            [{"from": (3, 2), "to": (1, 4), "capture": (2, 3)}],
        )

    def test_piece_is_promoted_on_last_rank(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[1][2] = "w"
        game = make_game(board, turn="white")

        game.make_move({"from": (1, 2), "to": (0, 1), "capture": None})

        self.assertEqual(game.board[0][1], "W")
        self.assertEqual(game.turn, "black")

    def test_king_moves_and_captures_along_diagonals(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[3][3] = "W"
        board[1][1] = "b"
        board[5][5] = "w"
        game = make_game(board)

        self.assertIn({"from": (3, 3), "to": (2, 2), "capture": None}, game.get_piece_simple_moves(3, 3))
        self.assertIn({"from": (3, 3), "to": (0, 0), "capture": (1, 1)}, game.get_piece_captures(3, 3))
        self.assertNotIn({"from": (3, 3), "to": (6, 6), "capture": None}, game.get_piece_simple_moves(3, 3))

    def test_game_over_when_current_player_has_no_legal_moves(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[0][1] = "w"
        game = make_game(board, turn="white")

        game.check_game_over()

        self.assertTrue(game.game_over)


if __name__ == "__main__":
    unittest.main()
