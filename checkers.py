import tkinter as tk
from tkinter import messagebox


BOARD_SIZE = 8
CELL_SIZE = 74
PADDING = 18
INFO_HEIGHT = 62

LIGHT_SQUARE = "#ead7b7"
DARK_SQUARE = "#8b5a2b"
SELECTED_SQUARE = "#3b82f6"
MOVE_DOT = "#f8fafc"
CAPTURE_DOT = "#f97316"
WHITE_PIECE = "#f8fafc"
BLACK_PIECE = "#111827"
WHITE_EDGE = "#cbd5e1"
BLACK_EDGE = "#020617"


class CheckersGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Шашки")
        self.root.resizable(False, False)

        width = BOARD_SIZE * CELL_SIZE + PADDING * 2
        height = BOARD_SIZE * CELL_SIZE + PADDING * 2 + INFO_HEIGHT
        self.canvas = tk.Canvas(root, width=width, height=height, bg="#f3f4f6", highlightthickness=0)
        self.canvas.pack()

        self.board = self.create_start_board()
        self.turn = "white"
        self.selected = None
        self.available_moves = []
        self.must_continue_from = None
        self.game_over = False

        self.canvas.bind("<Button-1>", self.on_click)
        self.draw()

    def create_start_board(self):
        board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        for row in range(3):
            for col in range(BOARD_SIZE):
                if self.is_dark(row, col):
                    board[row][col] = "b"
        for row in range(5, 8):
            for col in range(BOARD_SIZE):
                if self.is_dark(row, col):
                    board[row][col] = "w"
        return board

    def draw(self):
        self.canvas.delete("all")
        self.draw_info()
        self.draw_board()
        self.draw_pieces()

    def draw_info(self):
        text = "Ход белых" if self.turn == "white" else "Ход черных"
        if self.must_continue_from:
            text += " - продолжите взятие"
        if self.game_over:
            winner = "черные" if self.turn == "white" else "белые"
            text = f"Игра окончена. Победили {winner}."

        self.canvas.create_text(
            PADDING,
            INFO_HEIGHT // 2,
            text=text,
            anchor="w",
            font=("Arial", 16, "bold"),
            fill="#111827",
        )
        self.canvas.create_text(
            BOARD_SIZE * CELL_SIZE + PADDING,
            INFO_HEIGHT // 2,
            text="R - новая игра",
            anchor="e",
            font=("Arial", 11),
            fill="#4b5563",
        )
        self.root.bind("r", lambda _event: self.reset())
        self.root.bind("R", lambda _event: self.reset())

    def draw_board(self):
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x1, y1, x2, y2 = self.cell_bounds(row, col)
                color = DARK_SQUARE if self.is_dark(row, col) else LIGHT_SQUARE
                if self.selected == (row, col):
                    color = SELECTED_SQUARE
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color)

        for move in self.available_moves:
            row, col = move["to"]
            x1, y1, x2, y2 = self.cell_bounds(row, col)
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            dot = CAPTURE_DOT if move["capture"] else MOVE_DOT
            self.canvas.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, fill=dot, outline="")

    def draw_pieces(self):
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if not piece:
                    continue

                x1, y1, x2, y2 = self.cell_bounds(row, col)
                margin = 10
                fill = WHITE_PIECE if self.piece_color(piece) == "white" else BLACK_PIECE
                edge = WHITE_EDGE if self.piece_color(piece) == "white" else BLACK_EDGE
                self.canvas.create_oval(
                    x1 + margin,
                    y1 + margin,
                    x2 - margin,
                    y2 - margin,
                    fill=fill,
                    outline=edge,
                    width=3,
                )
                self.canvas.create_oval(
                    x1 + margin + 8,
                    y1 + margin + 8,
                    x2 - margin - 8,
                    y2 - margin - 8,
                    outline=edge,
                    width=2,
                )
                if self.is_king(piece):
                    self.canvas.create_text(
                        (x1 + x2) // 2,
                        (y1 + y2) // 2,
                        text="Д",
                        font=("Arial", 18, "bold"),
                        fill="#d97706" if self.piece_color(piece) == "white" else "#facc15",
                    )

    def on_click(self, event):
        if self.game_over:
            return

        cell = self.point_to_cell(event.x, event.y)
        if not cell:
            return

        row, col = cell
        if self.selected and self.try_make_selected_move(row, col):
            return

        if self.must_continue_from:
            return

        piece = self.board[row][col]
        if piece and self.piece_color(piece) == self.turn:
            self.select_piece(row, col)

    def try_make_selected_move(self, row, col):
        for move in self.available_moves:
            if move["to"] == (row, col):
                self.make_move(move)
                return True
        return False

    def select_piece(self, row, col):
        forced_captures = self.get_all_captures(self.turn)
        moves = self.get_piece_captures(row, col)
        if not forced_captures:
            moves += self.get_piece_simple_moves(row, col)

        if not moves:
            self.selected = None
            self.available_moves = []
        else:
            self.selected = (row, col)
            self.available_moves = moves
        self.draw()

    def make_move(self, move):
        from_row, from_col = move["from"]
        to_row, to_col = move["to"]
        piece = self.board[from_row][from_col]

        self.board[from_row][from_col] = None
        self.board[to_row][to_col] = piece

        if move["capture"]:
            cap_row, cap_col = move["capture"]
            self.board[cap_row][cap_col] = None

        promoted = self.promote_if_needed(to_row, to_col)

        if move["capture"] and not promoted:
            next_captures = self.get_piece_captures(to_row, to_col)
            if next_captures:
                self.selected = (to_row, to_col)
                self.available_moves = next_captures
                self.must_continue_from = (to_row, to_col)
                self.draw()
                return

        self.selected = None
        self.available_moves = []
        self.must_continue_from = None
        self.turn = "black" if self.turn == "white" else "white"
        self.check_game_over()
        self.draw()

    def promote_if_needed(self, row, col):
        piece = self.board[row][col]
        if piece == "w" and row == 0:
            self.board[row][col] = "W"
            return True
        if piece == "b" and row == BOARD_SIZE - 1:
            self.board[row][col] = "B"
            return True
        return False

    def check_game_over(self):
        has_piece = False
        has_move = False
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and self.piece_color(piece) == self.turn:
                    has_piece = True
                    if self.get_piece_captures(row, col) or self.get_piece_simple_moves(row, col):
                        has_move = True
        self.game_over = not has_piece or not has_move

    def get_all_captures(self, color):
        captures = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and self.piece_color(piece) == color:
                    captures.extend(self.get_piece_captures(row, col))
        return captures

    def get_piece_simple_moves(self, row, col):
        piece = self.board[row][col]
        if not piece:
            return []

        if self.is_king(piece):
            return self.get_king_simple_moves(row, col)

        result = []
        direction = -1 if self.piece_color(piece) == "white" else 1
        for dc in (-1, 1):
            to_row = row + direction
            to_col = col + dc
            if self.in_bounds(to_row, to_col) and self.board[to_row][to_col] is None:
                result.append({"from": (row, col), "to": (to_row, to_col), "capture": None})
        return result

    def get_king_simple_moves(self, row, col):
        result = []
        for dr, dc in self.diagonal_dirs():
            next_row = row + dr
            next_col = col + dc
            while self.in_bounds(next_row, next_col) and self.board[next_row][next_col] is None:
                result.append({"from": (row, col), "to": (next_row, next_col), "capture": None})
                next_row += dr
                next_col += dc
        return result

    def get_piece_captures(self, row, col):
        piece = self.board[row][col]
        if not piece:
            return []
        if self.is_king(piece):
            return self.get_king_captures(row, col)
        return self.get_man_captures(row, col)

    def get_man_captures(self, row, col):
        result = []
        color = self.piece_color(self.board[row][col])
        for dr, dc in self.diagonal_dirs():
            enemy_row = row + dr
            enemy_col = col + dc
            to_row = row + dr * 2
            to_col = col + dc * 2
            if not self.in_bounds(to_row, to_col):
                continue
            enemy = self.board[enemy_row][enemy_col]
            if enemy and self.piece_color(enemy) != color and self.board[to_row][to_col] is None:
                result.append({"from": (row, col), "to": (to_row, to_col), "capture": (enemy_row, enemy_col)})
        return result

    def get_king_captures(self, row, col):
        result = []
        color = self.piece_color(self.board[row][col])
        for dr, dc in self.diagonal_dirs():
            enemy_square = None
            next_row = row + dr
            next_col = col + dc

            while self.in_bounds(next_row, next_col):
                piece = self.board[next_row][next_col]
                if piece is None:
                    if enemy_square:
                        result.append({"from": (row, col), "to": (next_row, next_col), "capture": enemy_square})
                elif self.piece_color(piece) == color:
                    break
                elif enemy_square is None:
                    enemy_square = (next_row, next_col)
                else:
                    break

                next_row += dr
                next_col += dc
        return result

    def reset(self):
        self.board = self.create_start_board()
        self.turn = "white"
        self.selected = None
        self.available_moves = []
        self.must_continue_from = None
        self.game_over = False
        self.draw()

    def cell_bounds(self, row, col):
        x1 = PADDING + col * CELL_SIZE
        y1 = PADDING + INFO_HEIGHT + row * CELL_SIZE
        return x1, y1, x1 + CELL_SIZE, y1 + CELL_SIZE

    def point_to_cell(self, x, y):
        board_x = x - PADDING
        board_y = y - PADDING - INFO_HEIGHT
        if board_x < 0 or board_y < 0:
            return None
        col = board_x // CELL_SIZE
        row = board_y // CELL_SIZE
        if self.in_bounds(row, col):
            return int(row), int(col)
        return None

    @staticmethod
    def is_dark(row, col):
        return (row + col) % 2 == 1

    @staticmethod
    def in_bounds(row, col):
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE

    @staticmethod
    def diagonal_dirs():
        return [(-1, -1), (-1, 1), (1, -1), (1, 1)]

    @staticmethod
    def piece_color(piece):
        return "white" if piece.lower() == "w" else "black"

    @staticmethod
    def is_king(piece):
        return piece.isupper()


def main():
    root = tk.Tk()
    CheckersGame(root)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except tk.TclError as error:
        messagebox.showerror("Ошибка запуска", str(error))
