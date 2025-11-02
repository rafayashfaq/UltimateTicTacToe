import tkinter as tk
from tkinter import messagebox
import random
import math

EMPTY = '.'
PLAYER_X = 'X'
PLAYER_O = 'O'

class UltimateTicTacToe:
    def __init__(self):
        self.board = [[[EMPTY] * 3 for _ in range(3)] for _ in range(9)]
        self.global_board = [EMPTY] * 9
        self.current_player = PLAYER_X
        self.next_block = None

    def is_move_valid(self, block_idx, row, col):
        if not (0 <= block_idx <= 8 and 0 <= row <= 2 and 0 <= col <= 2):
            return False
        if self.board[block_idx][row][col] != EMPTY:
            return False
        if self.global_board[block_idx] != EMPTY:
            return False
        if self.next_block is not None and self.global_board[self.next_block] == EMPTY and block_idx != self.next_block:
            return False
        return True

    def get_all_valid_moves(self):
        moves = []
        for b in range(9):
            if self.global_board[b] != EMPTY:
                continue
            for r in range(3):
                for c in range(3):
                    if self.board[b][r][c] == EMPTY:
                        if self.next_block is None or self.global_board[self.next_block] != EMPTY or b == self.next_block:
                            moves.append((b, r, c))
        return moves

    def check_block_win(self, block_idx):
        b = self.board[block_idx]
        for i in range(3):
            if b[i][0] == b[i][1] == b[i][2] != EMPTY:
                return True
            if b[0][i] == b[1][i] == b[2][i] != EMPTY:
                return True
        if b[0][0] == b[1][1] == b[2][2] != EMPTY:
            return True
        if b[0][2] == b[1][1] == b[2][0] != EMPTY:
            return True
        return False

    def check_global_win(self):
        b = self.global_board
        for i in range(3):
            if b[i*3] == b[i*3+1] == b[i*3+2] != EMPTY:
                return True
            if b[i] == b[i+3] == b[i+6] != EMPTY:
                return True
        if b[0] == b[4] == b[8] != EMPTY:
            return True
        if b[2] == b[4] == b[6] != EMPTY:
            return True
        return False

    def switch_player(self):
        self.current_player = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X

    def get_next_block(self, move):
        b, r, c = move
        return r * 3 + c

    def minimax(self, depth, alpha, beta, is_maximizing):
        if self.check_global_win() or depth == 0:
            return self.evaluate_board(), None

        best_move = None
        moves = self.get_all_valid_moves()
        original_next_block = self.next_block

        if is_maximizing:
            max_eval = -math.inf
            for move in moves:
                b, r, c = move
                prev_val = self.board[b][r][c]
                self.board[b][r][c] = PLAYER_O
                prev_global = self.global_board[b]
                if self.check_block_win(b):
                    self.global_board[b] = PLAYER_O
                self.next_block = r * 3 + c if self.global_board[r * 3 + c] == EMPTY else None
                eval_score, _ = self.minimax(depth - 1, alpha, beta, False)
                self.board[b][r][c] = prev_val
                self.global_board[b] = prev_global
                self.next_block = original_next_block
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval, best_move
        else:
            min_eval = math.inf
            for move in moves:
                b, r, c = move
                prev_val = self.board[b][r][c]
                self.board[b][r][c] = PLAYER_X
                prev_global = self.global_board[b]
                if self.check_block_win(b):
                    self.global_board[b] = PLAYER_X
                self.next_block = r * 3 + c if self.global_board[r * 3 + c] == EMPTY else None
                eval_score, _ = self.minimax(depth - 1, alpha, beta, True)
                self.board[b][r][c] = prev_val
                self.global_board[b] = prev_global
                self.next_block = original_next_block
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval, best_move

    def evaluate_board(self):
        if self.check_global_win():
            return 1 if self.current_player == PLAYER_O else -1
        return 0

class GameGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("Ultimate Tic Tac Toe")
        self.master.configure(bg="black")
        self.canvas = tk.Canvas(self.master, width=600, height=600, bg="black", highlightthickness=0)
        self.canvas.grid(row=0, column=0, columnspan=9, rowspan=9)
        self.game = UltimateTicTacToe()
        self.buttons = {}
        for block in range(9):
            self.buttons[block] = {}
            for r in range(3):
                for c in range(3):
                    row = (block // 3) * 3 + r
                    col = (block % 3) * 3 + c
                    x0 = col * 60
                    y0 = row * 60
                    btn = tk.Button(self.master, text='', width=4, height=2, font=('Helvetica', 14), bg="black", fg="white", relief="solid", command=lambda b=block, r=r, c=c: self.handle_click(b, r, c))
                    self.canvas.create_window(x0 + 2, y0 + 2, anchor='nw', window=btn)
                    self.buttons[block][(r, c)] = btn

        # Draw bold lines to separate larger 3x3 blocks
        for i in range(1, 3):
            self.canvas.create_line(i * 180, 0, i * 180, 540, fill="white", width=3)
            self.canvas.create_line(0, i * 180, 540, i * 180, fill="white", width=3)

        self.status_label = tk.Label(self.master, text="Player X's turn", font=('Helvetica', 12), bg="black", fg="white")
        self.status_label.grid(row=10, column=0, columnspan=9)

    def handle_click(self, block, row, col):
        if not self.game.is_move_valid(block, row, col):
            return

        self.game.board[block][row][col] = PLAYER_X
        if self.game.check_block_win(block):
            self.game.global_board[block] = PLAYER_X
        self.game.next_block = self.game.get_next_block((block, row, col))
        if self.game.global_board[self.game.next_block] != EMPTY:
            self.game.next_block = None
        self.update_gui()

        if self.game.check_global_win():
            messagebox.showinfo("Game Over", "Player X wins!")
            self.master.destroy()
            return

        self.game.switch_player()
        self.status_label.config(text="Player O's turn")
        self.master.after(500, self.ai_move)

    def ai_move(self):
        _, move = self.game.minimax(depth=3, alpha=-math.inf, beta=math.inf, is_maximizing=True)
        if move:
            b, r, c = move
            self.game.board[b][r][c] = PLAYER_O
            if self.game.check_block_win(b):
                self.game.global_board[b] = PLAYER_O
            self.game.next_block = self.game.get_next_block(move)
            if self.game.global_board[self.game.next_block] != EMPTY:
                self.game.next_block = None
            self.update_gui()

            if self.game.check_global_win():
                messagebox.showinfo("Game Over", "Player O wins!")
                self.master.destroy()
                return

        self.game.switch_player()
        self.status_label.config(text="Player X's turn")

    def update_gui(self):
        for block in range(9):
            for r in range(3):
                for c in range(3):
                    btn = self.buttons[block][(r, c)]
                    btn.config(state="disabled", bg="black")

        if self.game.next_block is not None and self.game.global_board[self.game.next_block] == EMPTY:
            block = self.game.next_block
            for r in range(3):
                for c in range(3):
                    btn = self.buttons[block][(r, c)]
                    if self.game.board[block][r][c] == EMPTY:
                        btn.config(state="normal", bg="darkgreen")
        else:
            for block in range(9):
                if self.game.global_board[block] != EMPTY:
                    continue
                for r in range(3):
                    for c in range(3):
                        btn = self.buttons[block][(r, c)]
                        if self.game.board[block][r][c] == EMPTY:
                            btn.config(state="normal", bg="darkgreen")

        for block in range(9):
            for r in range(3):
                for c in range(3):
                    btn = self.buttons[block][(r, c)]
                    val = self.game.board[block][r][c]
                    if val != EMPTY:
                        btn.config(text=val, state="disabled", bg="gray")
                    elif self.game.global_board[block] != EMPTY:
                        btn.config(bg="lightgray")

# Create the game window and run the game
root = tk.Tk()
game = GameGUI(root)
root.mainloop()
