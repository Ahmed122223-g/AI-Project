import tkinter as tk
from tkinter import messagebox, ttk

from vacuum import benchmark_grid_sizes, create_room, simulate_agent

class VacuumGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Vacuum Cleaner Robot Agent (Project 06 - Team of 6)")
        self.size = 9
        self.room = create_room(self.size, self.size, seed=42)
        self.after_id = None

        self._build_ui()
        self.draw_state((0, 0), {(r, c) for r in range(self.size) for c in range(self.size) if self.room[r][c] == "D"})

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=6)
        top.pack(fill=tk.X)

        tk.Label(top, text="Agent:").pack(side=tk.LEFT)
        self.agent_var = tk.StringVar(value="A* Nearest")
        ttk.Combobox(
            top,
            textvariable=self.agent_var,
            values=["Random", "BFS Nearest", "A* Nearest", "A* Complete"],
            state="readonly",
            width=14,
        ).pack(side=tk.LEFT, padx=5)

        self.dynamic_var = tk.BooleanVar(value=False)
        tk.Checkbutton(top, text="Dynamic Re-Dirty", variable=self.dynamic_var).pack(side=tk.LEFT, padx=5)

        tk.Button(top, text="Run", command=self.run_sim, bg="#2ECC71", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="New Room", command=self.new_room).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Compare All", command=self.compare_all, bg="#6C5CE7", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Size Chart", command=lambda: benchmark_grid_sizes(True), bg="#E17055", fg="white").pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, width=450, height=450, bg="white")
        self.canvas.pack(padx=10, pady=8)

        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(self.root, textvariable=self.status_var, bg="#2D3436", fg="white", anchor="w", padx=10, pady=5).pack(fill=tk.X, side=tk.BOTTOM)

    def new_room(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.room = create_room(self.size, self.size)
        dirt = {(r, c) for r in range(self.size) for c in range(self.size) if self.room[r][c] == "D"}
        self.draw_state((0, 0), dirt)
        self.status_var.set("Generated new room.")

    def draw_state(self, robot_pos, dirt_set):
        self.canvas.delete("all")
        cell = 450 // self.size
        for r in range(self.size):
            for c in range(self.size):
                x1, y1, x2, y2 = c * cell, r * cell, (c + 1) * cell, (r + 1) * cell
                if self.room[r][c] == "#":
                    color = "#2C3E50"
                elif (r, c) == (0, 0):
                    color = "#55EFC4"
                elif (r, c) in dirt_set:
                    color = "#D35400"
                else:
                    color = "#FFFFFF"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#DFE6E9")

        rr, rc = robot_pos
        pad = 6
        self.canvas.create_oval(
            rc * cell + pad, rr * cell + pad, (rc + 1) * cell - pad, (rr + 1) * cell - pad,
            fill="#0984E3", outline="#2D3436", width=2
        )

    def run_sim(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        res = simulate_agent(self.room, agent_type=self.agent_var.get(), max_battery=25, dynamic_dirt=self.dynamic_var.get())
        hist = res["history"]

        def tick(i):
            if i >= len(hist):
                self.status_var.set(f"{res['agent']} | Steps={res['steps']} | Recharges={res['recharges']} | Expanded={res['expanded']}")
                return
            pos, dirt, bat = hist[i]
            self.draw_state(pos, dirt)
            self.status_var.set(f"{res['agent']} | Step {i}/{len(hist)-1} | Battery={bat} | Dirt left={len(dirt)}")
            self.after_id = self.root.after(70, lambda: tick(i + 1))

        tick(0)

    def compare_all(self):
        lines = ["Agent          | Steps | Recharges | Expanded | Cleaned", "-" * 58]
        for a in ["Random", "BFS Nearest", "A* Nearest", "A* Complete"]:
            r = simulate_agent(self.room, agent_type=a, max_battery=25)
            lines.append(f"{a:<14} | {r['steps']:>5} | {r['recharges']:>9} | {r['expanded']:>8} | {r['cleaned_all']}")
        messagebox.showinfo("Agent Comparison", "\n".join(lines))

def launch_gui():
    root = tk.Tk()
    VacuumGUI(root)
    root.mainloop()
