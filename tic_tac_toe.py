# Tic Tac Toe - built for TCS NQT prep
# Sameer Chauhan | took around 2 days | first tkinter project
# referenced w3schools tkinter docs and one stackoverflow answer for the lambda fix
# if you're reading this during interview hi lol

from tkinter import *
from tkinter import messagebox

# global variables
board = [""] * 9
current_player = "X"
move_count = 0
game_over = False
scores = {"X": 0, "O": 0, "D": 0}

winning_combos = [
    [0,1,2],[3,4,5],[6,7,8],
    [0,3,6],[1,4,7],[2,5,8],
    [0,4,8],[2,4,6]
]

def check_winner(p1_name, p2_name):
    global game_over
    # MISTAKE 1 — Wrong board indexing
    # BUG: i thought board was 2D so i was doing board[i][j] and got IndexError
    # for i in range(3):
    #     for j in range(3):
    #         if board[i][j] == board[i][j+1] == board[i][j+2]:  # crashed here
    # FIX: board is just a flat list of 9, switched to winning_combos approach
    
    # ok so i need to check all 8 combinations
    # took me like 30 mins to figure this out
    for combo in winning_combos:
        if board[combo[0]] == board[combo[1]] == board[combo[2]] != "":
            winner_name = p1_name if board[combo[0]] == "X" else p2_name
            status_lbl.config(text=f"{winner_name} wins! 🎉", fg="#00ff88")
            
            # Highlight the winning cells - border only
            for i in combo:
                buttons[i].config(
                    highlightbackground="#00ff88",
                    highlightthickness=4,
                    highlightcolor="#00ff88"
                )
            
            # MISTAKE 3 — Score incrementing twice
            # BUG: score was going up by 2 every win
            # i was calling update_score() in both check_winner() and handle_click()
            # FIX: removed the call from handle_click(), only call inside check_winner() now
            scores[board[combo[0]]] += 1
            update_score(p1_name, p2_name)
            game_over = True
            return True
    return False

def update_score(p1_name, p2_name):
    # finally this worked after 3 tries
    scr.config(text=f"{p1_name} (X): {scores['X']}  |  {p2_name} (O): {scores['O']}  |  Draws: {scores['D']}")

def handle_click(idx):
    global current_player, move_count, game_over, board
    if game_over or board[idx] != "":
        return
        
    # MISTAKE 4 — Player name reading empty
    # BUG: i wrote p1_name = entry1.get() at the top when window loads
    # it was always "" because user hadnt typed anything yet obviously lol
    # FIX: now i only call entry1.get() inside handle_click() when first move is made
    p1_name = entry1.get().strip()
    p2_name = entry2.get().strip()
    if p1_name == "" or p2_name == "":
        messagebox.showwarning("Warning", "Player names cannot be empty!")
        return
        
    board[idx] = current_player
    symbol = current_player # iska matlab hai current player ka naam
    color = "#e94560" if current_player == "X" else "#00d4ff"
    buttons[idx].config(text=symbol, fg=color)
    move_count += 1
    current_name = p1_name if current_player == "X" else p2_name
    
    # Sloppy Move History Section
    # ye wala part tricky tha
    move_text = str(move_count) + ". " + current_name + " → " + "Row " + str((idx//3)+1) + " Col " + str((idx%3)+1)
    hist.insert(END, move_text)  # could have done this cleaner but its fine
    
    if check_winner(p1_name, p2_name):
        # TODO: add sound effect later maybe
        return
    if move_count == 9:
        status_lbl.config(text="It's a draw! 🤝", fg="#ffa500")
        scores["D"] += 1
        update_score(p1_name, p2_name)
        game_over = True
        return
    current_player = "O" if current_player == "X" else "X"
    next_name = p1_name if current_player == "X" else p2_name
    status_lbl.config(text=f"{next_name}'s turn ({'X' if current_player == 'X' else 'O'})", fg="white")

def new_game():
    global board, current_player, move_count, game_over
    board = [""] * 9
    current_player = "X"
    move_count = 0
    game_over = False
    for btn in buttons:
        btn.config(text="", fg="white",
                   highlightbackground="#0f3460",
                   highlightthickness=2,
                   highlightcolor="#0f3460",
                   bg="#16213e")
    p1_name = entry1.get().strip() or "Player 1"
    status_lbl.config(text=f"{p1_name}'s turn (X)", fg="white")
    hist.delete(0, END)

# main window setup
root = Tk()
root.title("Sameer's Tic Tac Toe - TCS Project")
root.configure(bg="#1a1a2e")
root.resizable(False, False)

# center window on screen
screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
x = (screen_w // 2) - (480 // 2)
y = (screen_h // 2) - (720 // 2)
root.geometry(f"480x720+{x}+{y}")
# not sure why but this works lol

# title label
title_lbl = Label(root, text="Sameer's Tic Tac Toe - TCS Project", font=("Arial", 17, "bold"), fg="#e94560", bg="#1a1a2e")
title_lbl.pack(pady=(14,4))

# separator line 1
Frame(root, height=1, bg="#0f3460").pack(fill=X, padx=20, pady=4)

# name entry section
names_frame = Frame(root, bg="#1a1a2e")
names_frame.pack(pady=6)

lbl1 = Label(names_frame, text="Player 1 (X):", fg="#a0a0b0", bg="#1a1a2e", font=("Arial", 10))
lbl1.pack(side=LEFT, padx=2)
entry1 = Entry(names_frame, bg="#16213e", fg="white", insertbackground="white",
               font=("Arial", 11), relief=FLAT, width=10,
               highlightthickness=1, highlightbackground="#0f3460",
               highlightcolor="#e94560")
entry1.insert(0, "Arjun")
entry1.pack(side=LEFT, padx=5)

lbl2 = Label(names_frame, text="Player 2 (O):", fg="#a0a0b0", bg="#1a1a2e", font=("Arial", 10))
lbl2.pack(side=LEFT, padx=2)
entry2 = Entry(names_frame, bg="#16213e", fg="white", insertbackground="white",
               font=("Arial", 11), relief=FLAT, width=10,
               highlightthickness=1, highlightbackground="#0f3460",
               highlightcolor="#e94560")
entry2.insert(0, "Sneha")
entry2.pack(side=LEFT, padx=5)

# status label
status_lbl = Label(root, text="Arjun's turn (X)", font=("Arial", 13, "bold"), bg="#1a1a2e", fg="white")
status_lbl.pack(pady=(6,2))

# board container frame
board_frame = Frame(root, bg="#0f3460", padx=4, pady=4)
board_frame.pack(pady=8)

inner = Frame(board_frame, bg="#0f3460")
inner.pack()

buttons = []
for i in range(9):
    btn = Button(inner, text="", font=("Arial", 36, "bold"),
                 width=4, height=2,
                 bg="#16213e", fg="white",
                 relief=FLAT, borderwidth=0,
                 activebackground="#0f3460",
                 cursor="hand2",
                 highlightthickness=2,
                 highlightbackground="#0f3460",
                 highlightcolor="#0f3460")
    btn.grid(row=i//3, column=i%3, padx=4, pady=4)
    buttons.append(btn)

# MISTAKE 2 — Lambda closure bug
for i in range(9):
    # BUG: forgot about closure, all buttons were firing handle_click(8) no matter what
    # buttons[i].config(command=lambda: handle_click(i))  # i was always 8 at end of loop
    # FIX: used lambda i=i: handle_click(i) to capture value at that moment
    # took me forever to find this, stackoverflow explained it
    buttons[i].config(command=lambda i=i: handle_click(i))
    # stackoverflow saved me here

# scoreboard label
scr = Label(root, text="Arjun (X): 0  |  Sneha (O): 0  |  Draws: 0", fg="#a0a0b0", bg="#1a1a2e", font=("Arial", 11))
scr.pack(pady=(6,2))

# separator line 2
Frame(root, height=1, bg="#0f3460").pack(fill=X, padx=20, pady=4)

# move history listbox with scrollbar
hist_frame = Frame(root, bg="#1a1a2e")
hist_frame.pack(fill=X, padx=30, pady=4)

scroll = Scrollbar(hist_frame, bg="#1a1a2e", troughcolor="#16213e", relief=FLAT)
scroll.pack(side=RIGHT, fill=Y)

hist = Listbox(hist_frame, bg="#16213e", fg="#7a7a9a", font=("Arial", 9),
               height=4, relief=FLAT, borderwidth=0,
               selectbackground="#0f3460", highlightthickness=0,
               yscrollcommand=scroll.set)
hist.pack(side=LEFT, fill=X, expand=True)
scroll.config(command=hist.yview)

# new game button
new_game_btn = Button(root, text="New Game", font=("Arial", 12, "bold"), bg="#e94560", fg="white", activebackground="#c73652", cursor="hand2", command=new_game)
new_game_btn.pack(pady=14)

# idk why i put this here but dont remove it
root.update()

root.mainloop()

# ===== IDEAS FOR LATER (sameer's notes) =====
# add a timer per move?
# maybe animate the X and O when placed
# sound when someone wins -- winsound module maybe
# save high scores to a .txt file
# two player over LAN -- way too complex skip karo abhi
# add an AI opponent using minimax? seen it on youtube
