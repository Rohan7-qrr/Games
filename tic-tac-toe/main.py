import tkinter as tk
from tkinter import messagebox
import random

# ---------------- WINDOW ---------------- #

root = tk.Tk()
root.title("Responsive Tic Tac Toe Game")
root.geometry("700x800")
root.minsize(500, 600)
root.config(bg="#121212")

background = tk.Canvas(root, highlightthickness=0, bd=0)
background.place(relx=0, rely=0, relwidth=1, relheight=1)

def draw_background(event=None):
    width = max(background.winfo_width(), 1)
    height = max(background.winfo_height(), 1)

    background.delete("all")

    for y in range(height):
        blend = y / max(height - 1, 1)
        red = int(9 + (18 - 9) * blend)
        green = int(17 + (18 - 17) * blend)
        blue = int(35 + (18 - 35) * blend)
        background.create_line(0, y, width, y, fill=f"#{red:02x}{green:02x}{blue:02x}")

    grid_color = "#182440"
    for x in range(0, width, 44):
        background.create_line(x, 0, x, height, fill=grid_color)
    for y in range(0, height, 44):
        background.create_line(0, y, width, y, fill=grid_color)

    background.create_oval(
        width - 260, -150, width + 120, 230,
        fill="#132d50", outline=""
    )
    background.create_oval(
        -190, height - 210, 170, height + 150,
        fill="#241a3b", outline=""
    )

background.bind("<Configure>", draw_background)
background.lower()

# Allow resizing
root.rowconfigure(3, weight=1)
root.columnconfigure(0, weight=1)

# ---------------- VARIABLES ---------------- #

current_player = "X"
board = [""] * 9
buttons = []

player_x_score = 0
player_o_score = 0
draw_score = 0

winning_combinations = [
    [0,1,2],[3,4,5],[6,7,8],
    [0,3,6],[1,4,7],[2,5,8],
    [0,4,8],[2,4,6]
]

# ---------------- FUNCTIONS ---------------- #

def update_score():
    score_label.config(
        text=f"X : {player_x_score}     O : {player_o_score}     Draws : {draw_score}"
    )

def reset_board():
    global board, current_player

    board = [""] * 9
    current_player = random.choice(["X", "O"])

    status_label.config(text=f"{current_player}'s Turn")

    for button in buttons:
        button.config(
            text="",
            state="normal",
            bg="#1E1E1E"
        )

def new_game():
    global player_x_score, player_o_score, draw_score

    player_x_score = 0
    player_o_score = 0
    draw_score = 0

    update_score()
    reset_board()

def check_winner():
    global player_x_score, player_o_score, draw_score

    for combo in winning_combinations:
        a, b, c = combo

        if board[a] == board[b] == board[c] != "":
            winner = board[a]

            for i in combo:
                buttons[i].config(bg="#00C853")

            if winner == "X":
                player_x_score += 1
            else:
                player_o_score += 1

            update_score()

            messagebox.showinfo("Winner", f"{winner} Wins!")
            reset_board()
            return

    if "" not in board:
        draw_score += 1
        update_score()

        messagebox.showinfo("Draw", "It's a Draw!")
        reset_board()

def button_click(index):
    global current_player

    if board[index] == "":
        board[index] = current_player

        color = "#00E5FF" if current_player == "X" else "#FF4081"

        buttons[index].config(
            text=current_player,
            fg=color,
            disabledforeground=color,
            state="disabled"
        )

        check_winner()

        current_player = "O" if current_player == "X" else "X"
        status_label.config(text=f"{current_player}'s Turn")

# ---------------- UI ---------------- #

title = tk.Label(
    root,
    text="TIC TAC TOE",
    font=("Arial", 32, "bold"),
    bg="#121212",
    fg="white"
)
title.grid(row=0, column=0, pady=(20,10))

score_label = tk.Label(
    root,
    text="X : 0     O : 0     Draws : 0",
    font=("Arial", 18, "bold"),
    bg="#121212",
    fg="#00E5FF"
)
score_label.grid(row=1, column=0, pady=10)

status_label = tk.Label(
    root,
    text=f"{current_player}'s Turn",
    font=("Arial", 20, "bold"),
    bg="#121212",
    fg="white"
)
status_label.grid(row=2, column=0, pady=10)

# ---------------- GAME FRAME ---------------- #

container = tk.Frame(root, bg="#121212")
container.grid(row=3, column=0, sticky="nsew")

# Center the board
container.rowconfigure(0, weight=1)
container.columnconfigure(0, weight=1)

game_frame = tk.Frame(container, bg="#121212")
game_frame.grid(row=0, column=0)

# Create board
for i in range(3):
    game_frame.rowconfigure(i, weight=1, minsize=120)
    game_frame.columnconfigure(i, weight=1, minsize=120)

# Create buttons
for i in range(9):

    button = tk.Button(
        game_frame,
        text="",
        font=("Arial", 32, "bold"),
        width=3,
        height=1,
        bg="#1E1E1E",
        fg="white",
        bd=0,
        relief="flat",
        activebackground="#2A2A2A",
        cursor="hand2",
        command=lambda i=i: button_click(i)
    )

    button.grid(
        row=i // 3,
        column=i % 3,
        padx=10,
        pady=10,
        sticky="nsew"
    )

    buttons.append(button)

# ---------------- CONTROL BUTTONS ---------------- #

control_frame = tk.Frame(root, bg="#121212")
control_frame.grid(row=4, column=0, pady=20)

reset_btn = tk.Button(
    control_frame,
    text="Reset Board",
    font=("Arial", 14, "bold"),
    bg="#2962FF",
    fg="white",
    bd=0,
    padx=20,
    pady=10,
    cursor="hand2",
    command=reset_board
)
reset_btn.grid(row=0, column=0, padx=10)

new_game_btn = tk.Button(
    control_frame,
    text="New Game",
    font=("Arial", 14, "bold"),
    bg="#FF1744",
    fg="white",
    bd=0,
    padx=20,
    pady=10,
    cursor="hand2",
    command=new_game
)
new_game_btn.grid(row=0, column=1, padx=10)

# ---------------- START ---------------- #

root.mainloop()