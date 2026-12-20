# Open the web lab before loading any desktop dependencies.
if __name__ == "__main__":
    import sys
    if "--cli" not in sys.argv:
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).resolve().parents[1] / "web_start.py"))["launch"](10)
        raise SystemExit

import argparse
import time
import tkinter as tk
from tkinter import messagebox

from nim import apply_move, benchmark_nim, minimax_nim, optimal_xor_move

class NimGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Nim Game AI (Project 10 - Team of 6)")
        self.root.geometry("680x500")
        self.piles = (3, 4, 5)
        self.turn = "Human"
        self._build_ui()
        self.draw_piles()

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill=tk.X)

        tk.Label(top, text="Piles:").pack(side=tk.LEFT)
        self.piles_entry = tk.Entry(top, width=12)
        self.piles_entry.insert(0, "3,4,5")
        self.piles_entry.pack(side=tk.LEFT, padx=4)

        self.misere_var = tk.BooleanVar(value=False)
        tk.Checkbutton(top, text="Last Stick Loses (Misere)", variable=self.misere_var).pack(side=tk.LEFT, padx=6)

        tk.Button(top, text="New Game", command=self.new_game, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Compare Chart", command=lambda: benchmark_nim(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=640, height=270, bg="white")
        self.canvas.pack(padx=10, pady=6)

        ctrl = tk.Frame(self.root, padx=10, pady=6)
        ctrl.pack(fill=tk.X)
        tk.Label(ctrl, text="Pile # (1-based):").pack(side=tk.LEFT)
        self.pile_idx = tk.IntVar(value=1)
        tk.Spinbox(ctrl, from_=1, to=10, textvariable=self.pile_idx, width=4).pack(side=tk.LEFT, padx=4)
        tk.Label(ctrl, text="Remove Sticks:").pack(side=tk.LEFT)
        self.remove_k = tk.IntVar(value=1)
        tk.Spinbox(ctrl, from_=1, to=20, textvariable=self.remove_k, width=4).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="Make Move", command=self.human_move, bg="#0984E3", fg="white").pack(side=tk.LEFT, padx=8)

        self.status = tk.StringVar(value="Your turn! Remove sticks from any pile.")
        tk.Label(self.root, textvariable=self.status, bg="#2D3436", fg="white", anchor="w", padx=10, pady=6).pack(fill=tk.X, side=tk.BOTTOM)

    def new_game(self):
        try:
            self.piles = tuple(int(x.strip()) for x in self.piles_entry.get().split(",") if x.strip())
            if not self.piles or any(p <= 0 for p in self.piles):
                raise ValueError
        except Exception:
            messagebox.showerror("Error", "Enter comma-separated positive integers (e.g. 3,4,5).")
            return
        self.draw_piles()
        self.status.set("New game started. Your turn!")

    def draw_piles(self):
        self.canvas.delete("all")
        n = len(self.piles)
        spacing = 640 // (n + 1)
        for i, count in enumerate(self.piles):
            cx = spacing * (i + 1)
            self.canvas.create_text(cx, 240, text=f"Pile {i+1} ({count})", font=("Arial", 10, "bold"))
            for s in range(count):
                x = cx - 25 + (s % 5) * 11
                y2 = 215 - (s // 5) * 35
                self.canvas.create_line(x, y2, x, y2 - 28, width=4, fill="#D35400")

    def human_move(self):
        idx = self.pile_idx.get() - 1
        k = self.remove_k.get()
        if not (0 <= idx < len(self.piles)) or k <= 0 or k > self.piles[idx]:
            messagebox.showwarning("Invalid Move", "Choose a valid pile and stick count.")
            return
        self.piles = apply_move(self.piles, (idx, k))
        self.draw_piles()
        if sum(self.piles) == 0:
            msg = "AI Wins! (Misere)" if self.misere_var.get() else "You Win!"
            self.status.set(msg)
            messagebox.showinfo("Game Over", msg)
            return

        stats = {"nodes": 0}
        _, ai_mv = minimax_nim(self.piles, 0, 6, True, self.misere_var.get(), use_ab=True, stats=stats)
        xor_mv = optimal_xor_move(self.piles, self.misere_var.get())
        self.piles = apply_move(self.piles, ai_mv)
        self.draw_piles()
        if sum(self.piles) == 0:
            msg = "You Win! (Misere)" if self.misere_var.get() else "AI Wins!"
            self.status.set(msg)
            messagebox.showinfo("Game Over", msg)
            return
        self.status.set(f"AI removed {ai_mv[1]} from Pile {ai_mv[0]+1} (nodes={stats['nodes']}, XOR optimal={xor_mv})")

def run_cli():
    piles = (3, 4, 5)
    print(f"=== Project 10: Nim Game AI (piles={piles}) ===")
    for label, use_ab, memo in [("Minimax", False, None), ("Minimax+Memo", False, {}), ("Alpha-Beta", True, None)]:
        t0 = time.perf_counter()
        st = {"nodes": 0}
        val, mv = minimax_nim(piles, 0, 7, True, False, use_ab, memo=memo, stats=st)
        ms = (time.perf_counter() - t0) * 1000
        print(f"{label:<14} | val={val:>4} | move={mv} | nodes={st['nodes']:>6} | {ms:.3f} ms")
    print("Mathematical XOR optimal move:", optimal_xor_move(piles, False))
    print("Saved chart:", benchmark_nim(show_plot=False))

def main():
    parser = argparse.ArgumentParser(description="Nim Game AI")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        root = tk.Tk()
        NimGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
