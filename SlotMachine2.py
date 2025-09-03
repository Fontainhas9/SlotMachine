import tkinter as tk
from tkinter import Toplevel, Label, messagebox
import random
import os  # <-- import extra para gerir caminhos

MAX_LINES = 4
MAX_BET = 100
MIN_BET = 1

ROWS = 4
COLS = 4

SYMBOL_COUNT = {
    "A": 4,
    "B": 8,
    "C": 12,
    "D": 16
}

SYMBOL_VALUE = {
    "A": 5,
    "B": 4,
    "C": 3,
    "D": 2
}


def check_win(columns, lines, bet, values):
    winnings = 0
    winning_lines = []
    winning_symbols = []

    for line in range(lines):
        symbol = columns[0][line]
        for column in columns:
            symbol_to_check = column[line]
            if symbol != symbol_to_check:
                break
        else:
            winnings += values[symbol] * bet
            winning_lines.append(line + 1)
            winning_symbols.append(symbol)

    return winnings, winning_lines, winning_symbols


def get_slot_machine_spin(rows, cols, symbols):
    all_symbols = []
    for symbol, count in symbols.items():
        for _ in range(count):
            all_symbols.append(symbol)

    columns = []
    for _ in range(cols):
        column = []
        current_symbols = all_symbols[:]
        for _ in range(rows):
            value = random.choice(current_symbols)
            current_symbols.remove(value)
            column.append(value)

        columns.append(column)

    return columns


class SlotMachineApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Slot Machine")

        # Caminho base da pasta onde está o script
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        # Load images a partir da mesma pasta
        self.images = {
            "A": tk.PhotoImage(file=os.path.join(BASE_DIR, "A.png")),
            "B": tk.PhotoImage(file=os.path.join(BASE_DIR, "B.png")),
            "C": tk.PhotoImage(file=os.path.join(BASE_DIR, "C.png")),
            "D": tk.PhotoImage(file=os.path.join(BASE_DIR, "D.png"))
        }

        # Entry fields for deposit, bet, and lines
        self.deposit_label = tk.Label(root, text="Enter Deposit Amount (€):")
        self.deposit_label.grid(row=0, column=0, columnspan=2)
        self.deposit_entry = tk.Entry(root)
        self.deposit_entry.grid(row=0, column=2, columnspan=2)

        self.bet_label = tk.Label(root, text="Enter Bet per Line (€):")
        self.bet_label.grid(row=1, column=0, columnspan=2)
        self.bet_entry = tk.Entry(root)
        self.bet_entry.grid(row=1, column=2, columnspan=2)

        self.lines_label = tk.Label(root, text="Enter Number of Lines (1-4):")
        self.lines_label.grid(row=2, column=0, columnspan=2)
        self.lines_entry = tk.Entry(root)
        self.lines_entry.grid(row=2, column=2, columnspan=2)

        # Start game button
        self.start_button = tk.Button(
            root, text="Start Game", command=self.start_game)
        self.start_button.grid(row=3, column=0, columnspan=4)

        self.slot_labels = [[None for _ in range(COLS)] for _ in range(ROWS)]
        for r in range(ROWS):
            for c in range(COLS):
                label = tk.Label(
                    root, image=self.images["A"], width=50, height=50, borderwidth=2, relief="solid")
                label.grid(row=r + 4, column=c)
                self.slot_labels[r][c] = label

        self.spin_button = tk.Button(
            root, text="Spin", state=tk.DISABLED, command=self.spin)
        self.spin_button.grid(row=ROWS + 5, column=0, columnspan=COLS)

        self.balance_label = tk.Label(root, text="Balance: 0€")
        self.balance_label.grid(row=ROWS + 6, column=0, columnspan=COLS)

        # Exit button
        self.exit_button = tk.Button(root, text="Exit", command=self.exit_game)
        self.exit_button.grid(row=ROWS + 7, column=0, columnspan=COLS)

        # Handle window close button (X)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def start_game(self):
        try:
            self.balance = int(self.deposit_entry.get())
            self.bet = int(self.bet_entry.get())
            self.lines = int(self.lines_entry.get())

            if self.bet < MIN_BET or self.bet > MAX_BET:
                raise ValueError("Invalid bet amount")
            if self.lines < 1 or self.lines > MAX_LINES:
                raise ValueError("Invalid number of lines")
            if self.balance < self.bet * self.lines:
                raise ValueError(
                    "Deposit must be at least equal to the total bet")

            self.update_balance()
            self.spin_button.config(state=tk.NORMAL)
        except ValueError as e:
            print(f"Error: {e}")
            return

    def spin(self):
        if self.bet * self.lines > self.balance:
            print("Insufficient balance!")
            return

        self.balance -= self.bet * self.lines
        self.update_balance()

        slots = get_slot_machine_spin(ROWS, COLS, SYMBOL_COUNT)
        for r in range(ROWS):
            for c in range(COLS):
                symbol = slots[c][r]
                self.slot_labels[r][c].config(image=self.images[symbol])

        winnings, winning_lines, winning_symbols = check_win(
            slots, self.lines, self.bet, SYMBOL_VALUE)
        self.balance += winnings
        self.update_balance()

        if winnings > 0:
            self.show_winning_popup(winning_lines, winning_symbols, winnings)
        else:
            print("No winning lines!")

    def show_winning_popup(self, winning_lines, winning_symbols, winnings):
        popup = Toplevel(self.root)
        popup.title("Congratulations!")

        tk.Label(popup, text=f"You won {winnings}€", font=(
            "Arial", 16)).pack(pady=10)

        for line, symbol in zip(winning_lines, winning_symbols):
            tk.Label(popup, text=f"Line {line}:").pack()
            tk.Label(popup, image=self.images[symbol]).pack()

        tk.Button(popup, text="OK", command=popup.destroy).pack(pady=10)

    def update_balance(self):
        self.balance_label.config(text=f"Balance: {self.balance}€")

    def exit_game(self):
        final_balance = self.balance
        initial_balance = int(self.deposit_entry.get())
        profit_loss = final_balance - initial_balance
        result_message = (
            f"Game over!\nInitial Balance: {initial_balance}€\n"
            f"Final Balance: {final_balance}€\nProfit/Loss: {profit_loss}€"
        )
        messagebox.showinfo("Exit", result_message)
        self.root.destroy()

    def on_close(self):
        self.exit_game()


if __name__ == "__main__":
    root = tk.Tk()
    app = SlotMachineApp(root)
    root.mainloop()
