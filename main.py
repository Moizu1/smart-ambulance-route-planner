"""
AI-Based Smart Ambulance Route Planner Using BFS and A* Search
CSC-411 Artificial Intelligence CEP Project

Modern Tkinter UI version
Run:
    python main.py
"""

import heapq
import time
import tkinter as tk
from collections import deque
from tkinter import messagebox, ttk

CELL_SIZE = 44
ROWS = 12
COLS = 16

EMPTY = "."
BLOCKED = "#"
NORMAL = "N"
MEDIUM = "M"
HEAVY = "H"
START = "S"
GOAL = "G"
PATH = "P"
VISITED = "V"

TERRAIN_COST = {
    EMPTY: 1,
    NORMAL: 1,
    MEDIUM: 3,
    HEAVY: 5,
}

THEME = {
    "bg": "#0f172a",
    "panel": "#111827",
    "panel_2": "#1e293b",
    "card": "#172033",
    "muted": "#94a3b8",
    "text": "#e5e7eb",
    "accent": "#38bdf8",
    "accent_2": "#22c55e",
    "danger": "#fb7185",
    "warning": "#facc15",
    "border": "#334155",
}

COLORS = {
    EMPTY: "#0b1220",
    NORMAL: "#123524",
    MEDIUM: "#614a12",
    HEAVY: "#6b211e",
    BLOCKED: "#020617",
    START: "#0284c7",
    GOAL: "#e11d48",
    PATH: "#22c55e",
    VISITED: "#1e3a8a",
}

LABELS = {
    EMPTY: "",
    NORMAL: "",
    MEDIUM: "M",
    HEAVY: "H",
    BLOCKED: "✕",
    START: "🚑",
    GOAL: "🏥",
    PATH: "●",
    VISITED: "",
}

TOOL_INFO = {
    "start": ("🚑", "Set Ambulance"),
    "goal": ("🏥", "Set Hospital"),
    "blocked": ("⛔", "Block Road"),
    "normal": ("🟢", "Normal Road"),
    "medium": ("🟡", "Medium Traffic"),
    "heavy": ("🔴", "Heavy Traffic"),
    "clear": ("🧹", "Clear Cell"),
}


class AmbulanceRoutePlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Smart Ambulance Route Planner • BFS vs A*")
        self.root.geometry("1240x760")
        self.root.minsize(1120, 700)
        self.root.configure(bg=THEME["bg"])

        self.grid = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
        self.start = (0, 0)
        self.goal = (ROWS - 1, COLS - 1)
        self.grid[self.start[0]][self.start[1]] = START
        self.grid[self.goal[0]][self.goal[1]] = GOAL

        self.selected_tool = tk.StringVar(value="blocked")
        self.rectangles = {}
        self.texts = {}
        self.last_path = []
        self.last_visited = []
        self.tool_buttons = {}
        self.stats_labels = {}

        self.configure_styles()
        self.build_ui()
        self.draw_grid()
        self.set_status("Ready. Design the city map, then run BFS or A*.")

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=THEME["bg"])
        style.configure("Panel.TFrame", background=THEME["panel"])
        style.configure("Card.TFrame", background=THEME["card"])
        style.configure("TLabel", background=THEME["bg"], foreground=THEME["text"], font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=THEME["bg"], foreground=THEME["muted"], font=("Segoe UI", 9))
        style.configure("Panel.TLabel", background=THEME["panel"], foreground=THEME["text"], font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=THEME["bg"], foreground="white", font=("Segoe UI", 23, "bold"))
        style.configure("Subtitle.TLabel", background=THEME["bg"], foreground=THEME["muted"], font=("Segoe UI", 10))
        style.configure("Section.TLabel", background=THEME["panel"], foreground="white", font=("Segoe UI", 12, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=9, background=THEME["accent"], foreground="#02111f", borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#7dd3fc")])
        style.configure("Success.TButton", font=("Segoe UI", 10, "bold"), padding=9, background=THEME["accent_2"], foreground="#04130a", borderwidth=0)
        style.map("Success.TButton", background=[("active", "#86efac")])
        style.configure("Dark.TButton", font=("Segoe UI", 10, "bold"), padding=9, background=THEME["panel_2"], foreground=THEME["text"], borderwidth=0)
        style.map("Dark.TButton", background=[("active", "#334155")])
        style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), padding=9, background="#be123c", foreground="white", borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#fb7185")])

    def build_ui(self):
        shell = tk.Frame(self.root, bg=THEME["bg"])
        shell.pack(fill=tk.BOTH, expand=True, padx=18, pady=16)

        header = tk.Frame(shell, bg=THEME["bg"])
        header.pack(fill=tk.X, pady=(0, 14))

        title_box = tk.Frame(header, bg=THEME["bg"])
        title_box.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(title_box, text="🚑 Smart Ambulance Route Planner", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            title_box,
            text="AI pathfinding simulator with BFS, A* search, Manhattan heuristic, traffic costs, and CRUD map editing.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        self.status_pill = tk.Label(
            header,
            text="READY",
            bg="#064e3b",
            fg="#bbf7d0",
            padx=18,
            pady=8,
            font=("Segoe UI", 10, "bold"),
        )
        self.status_pill.pack(side=tk.RIGHT, padx=(12, 0))

        content = tk.Frame(shell, bg=THEME["bg"])
        content.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(content, bg=THEME["bg"])
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        canvas_card = tk.Frame(left, bg=THEME["panel_2"], highlightthickness=1, highlightbackground=THEME["border"])
        canvas_card.pack(fill=tk.BOTH, expand=True)

        top_bar = tk.Frame(canvas_card, bg=THEME["panel_2"])
        top_bar.pack(fill=tk.X, padx=14, pady=10)
        self.active_tool_label = tk.Label(
            top_bar,
            text="Active Tool: ⛔ Block Road",
            bg=THEME["panel_2"],
            fg=THEME["text"],
            font=("Segoe UI", 11, "bold"),
        )
        self.active_tool_label.pack(side=tk.LEFT)
        tk.Label(
            top_bar,
            text="Tip: click cells to paint roads, traffic, ambulance, or hospital",
            bg=THEME["panel_2"],
            fg=THEME["muted"],
            font=("Segoe UI", 9),
        ).pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(
            canvas_card,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg="#020617",
            highlightthickness=0,
        )
        self.canvas.pack(padx=14, pady=(0, 14))
        self.canvas.bind("<Button-1>", self.on_cell_click)
        self.canvas.bind("<Motion>", self.on_hover)

        self.status = tk.Label(
            left,
            text="",
            bg=THEME["bg"],
            fg=THEME["muted"],
            anchor="w",
            font=("Segoe UI", 9),
        )
        self.status.pack(fill=tk.X, pady=(8, 0))

        right = tk.Frame(content, bg=THEME["panel"], width=380, highlightthickness=1, highlightbackground=THEME["border"])
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(16, 0))
        right.pack_propagate(False)

        self.make_sidebar(right)

    def make_sidebar(self, parent):
        tk.Label(parent, text="Map Editing", bg=THEME["panel"], fg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        tools_wrap = tk.Frame(parent, bg=THEME["panel"])
        tools_wrap.pack(fill=tk.X, padx=14)

        for i, (value, (icon, label)) in enumerate(TOOL_INFO.items()):
            btn = tk.Label(
                tools_wrap,
                text=f"{icon}  {label}",
                bg=THEME["card"],
                fg=THEME["text"],
                padx=10,
                pady=9,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
                highlightthickness=1,
                highlightbackground=THEME["border"],
            )
            btn.grid(row=i // 2, column=i % 2, sticky="ew", padx=4, pady=4)
            btn.bind("<Button-1>", lambda e, v=value: self.select_tool(v))
            self.tool_buttons[value] = btn
        tools_wrap.grid_columnconfigure(0, weight=1)
        tools_wrap.grid_columnconfigure(1, weight=1)
        self.refresh_tool_buttons()

        tk.Frame(parent, height=1, bg=THEME["border"]).pack(fill=tk.X, padx=16, pady=14)

        tk.Label(parent, text="Algorithms", bg=THEME["panel"], fg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=16, pady=(0, 8))
        buttons = tk.Frame(parent, bg=THEME["panel"])
        buttons.pack(fill=tk.X, padx=16)
        ttk.Button(buttons, text="Run BFS", style="Accent.TButton", command=self.run_bfs).pack(fill=tk.X, pady=4)
        ttk.Button(buttons, text="Run A*", style="Success.TButton", command=self.run_astar).pack(fill=tk.X, pady=4)
        ttk.Button(buttons, text="Compare BFS vs A*", style="Dark.TButton", command=self.compare_algorithms).pack(fill=tk.X, pady=4)
        ttk.Button(buttons, text="Clear Path", style="Dark.TButton", command=self.clear_path).pack(fill=tk.X, pady=4)
        ttk.Button(buttons, text="Reset Map", style="Danger.TButton", command=self.reset_map).pack(fill=tk.X, pady=4)

        tk.Frame(parent, height=1, bg=THEME["border"]).pack(fill=tk.X, padx=16, pady=14)

        tk.Label(parent, text="Live Metrics", bg=THEME["panel"], fg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=16, pady=(0, 8))
        stats = tk.Frame(parent, bg=THEME["panel"])
        stats.pack(fill=tk.X, padx=16)
        for i, metric in enumerate(["Algorithm", "Path Length", "Path Cost", "Nodes", "Time"]):
            card = tk.Frame(stats, bg=THEME["card"], highlightthickness=1, highlightbackground=THEME["border"])
            card.grid(row=i // 2, column=i % 2, sticky="ew", padx=4, pady=4)
            tk.Label(card, text=metric, bg=THEME["card"], fg=THEME["muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=10, pady=(8, 0))
            val = tk.Label(card, text="—", bg=THEME["card"], fg="white", font=("Segoe UI", 13, "bold"))
            val.pack(anchor="w", padx=10, pady=(0, 8))
            self.stats_labels[metric] = val
        stats.grid_columnconfigure(0, weight=1)
        stats.grid_columnconfigure(1, weight=1)

        tk.Frame(parent, height=1, bg=THEME["border"]).pack(fill=tk.X, padx=16, pady=14)

        tk.Label(parent, text="Results Console", bg=THEME["panel"], fg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=16, pady=(0, 8))
        self.output = tk.Text(
            parent,
            height=10,
            wrap=tk.WORD,
            bg="#020617",
            fg="#dbeafe",
            insertbackground="white",
            relief=tk.FLAT,
            padx=10,
            pady=10,
            font=("Consolas", 9),
        )
        self.output.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 12))
        self.output.insert(tk.END, "Welcome! Build a map and run BFS or A*.\n")

        legend = tk.Frame(parent, bg=THEME["panel"])
        legend.pack(fill=tk.X, padx=16, pady=(0, 14))
        for symbol, desc in [("🚑", "Ambulance"), ("🏥", "Hospital"), ("✕", "Blocked"), ("M", "Traffic 3"), ("H", "Traffic 5"), ("●", "Route")]:
            tk.Label(legend, text=f"{symbol} {desc}", bg=THEME["panel"], fg=THEME["muted"], font=("Segoe UI", 8, "bold")).pack(side=tk.LEFT, padx=(0, 8))

    def select_tool(self, tool):
        self.selected_tool.set(tool)
        self.refresh_tool_buttons()
        icon, label = TOOL_INFO[tool]
        self.active_tool_label.config(text=f"Active Tool: {icon} {label}")
        self.set_status(f"Selected: {label}")

    def refresh_tool_buttons(self):
        active = self.selected_tool.get()
        for tool, btn in self.tool_buttons.items():
            if tool == active:
                btn.config(bg=THEME["accent"], fg="#00111f", highlightbackground="#7dd3fc")
            else:
                btn.config(bg=THEME["card"], fg=THEME["text"], highlightbackground=THEME["border"])

    def set_status(self, text):
        self.status.config(text=text)

    def draw_grid(self):
        self.canvas.delete("all")
        self.rectangles.clear()
        self.texts.clear()
        for r in range(ROWS):
            for c in range(COLS):
                x1 = c * CELL_SIZE + 2
                y1 = r * CELL_SIZE + 2
                x2 = x1 + CELL_SIZE - 4
                y2 = y1 + CELL_SIZE - 4
                value = self.grid[r][c]
                fill = COLORS.get(value, COLORS[EMPTY])
                outline = "#1f2937"
                if (r, c) == self.start:
                    outline = "#7dd3fc"
                elif (r, c) == self.goal:
                    outline = "#fda4af"
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline, width=2)
                text = self.canvas.create_text(
                    x1 + (CELL_SIZE - 4) / 2,
                    y1 + (CELL_SIZE - 4) / 2,
                    text=LABELS.get(value, ""),
                    font=("Segoe UI Emoji", 13, "bold"),
                    fill="white" if value != MEDIUM else "#fff7ed",
                )
                self.rectangles[(r, c)] = rect
                self.texts[(r, c)] = text

    def on_hover(self, event):
        r = event.y // CELL_SIZE
        c = event.x // CELL_SIZE
        if 0 <= r < ROWS and 0 <= c < COLS:
            self.set_status(f"Cell ({r}, {c}) • Value: {self.grid[r][c]} • Tool: {TOOL_INFO[self.selected_tool.get()][1]}")

    def on_cell_click(self, event):
        r = event.y // CELL_SIZE
        c = event.x // CELL_SIZE
        if not (0 <= r < ROWS and 0 <= c < COLS):
            return
        self.clear_path(silent=True)
        tool = self.selected_tool.get()
        pos = (r, c)
        if tool == "start":
            if self.start:
                self.grid[self.start[0]][self.start[1]] = EMPTY
            self.start = pos
            if pos == self.goal:
                self.goal = None
            self.grid[r][c] = START
        elif tool == "goal":
            if self.goal:
                self.grid[self.goal[0]][self.goal[1]] = EMPTY
            self.goal = pos
            if pos == self.start:
                self.start = None
            self.grid[r][c] = GOAL
        elif tool == "blocked":
            if pos not in [self.start, self.goal]:
                self.grid[r][c] = BLOCKED
        elif tool == "normal":
            if pos not in [self.start, self.goal]:
                self.grid[r][c] = NORMAL
        elif tool == "medium":
            if pos not in [self.start, self.goal]:
                self.grid[r][c] = MEDIUM
        elif tool == "heavy":
            if pos not in [self.start, self.goal]:
                self.grid[r][c] = HEAVY
        elif tool == "clear":
            if pos == self.start:
                messagebox.showwarning("Warning", "Start cannot be deleted. Move it instead.")
            elif pos == self.goal:
                messagebox.showwarning("Warning", "Goal cannot be deleted. Move it instead.")
            else:
                self.grid[r][c] = EMPTY
        self.draw_grid()

    def clear_path(self, silent=False):
        for r, c in self.last_path + self.last_visited:
            if (r, c) not in [self.start, self.goal] and self.grid[r][c] in [PATH, VISITED]:
                self.grid[r][c] = EMPTY
        self.last_path = []
        self.last_visited = []
        self.draw_grid()
        if not silent:
            self.set_status("Path cleared.")

    def reset_map(self):
        self.grid = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
        self.start = (0, 0)
        self.goal = (ROWS - 1, COLS - 1)
        self.grid[self.start[0]][self.start[1]] = START
        self.grid[self.goal[0]][self.goal[1]] = GOAL
        self.last_path = []
        self.last_visited = []
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, "Map reset.\n")
        self.update_stats("—", "—", "—", "—", "—")
        self.draw_grid()
        self.set_status("Map reset to default start and hospital.")

    def valid_neighbors(self, node):
        r, c = node
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] != BLOCKED:
                yield (nr, nc)

    def cell_cost(self, pos):
        r, c = pos
        return TERRAIN_COST.get(self.grid[r][c], 1)

    def bfs(self):
        if self.start is None or self.goal is None:
            return None, 0, 0, []
        queue = deque([(self.start, [self.start])])
        visited = {self.start}
        explored_order = []
        nodes_explored = 0
        while queue:
            current, path = queue.popleft()
            explored_order.append(current)
            nodes_explored += 1
            if current == self.goal:
                return path, nodes_explored, len(path) - 1, explored_order
            for neighbor in self.valid_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        return None, nodes_explored, 0, explored_order

    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def astar(self):
        if self.start is None or self.goal is None:
            return None, 0, 0, []
        open_list = []
        heapq.heappush(open_list, (0, 0, self.start, [self.start]))
        g_cost = {self.start: 0}
        visited = set()
        explored_order = []
        nodes_explored = 0
        while open_list:
            f, current_g, current, path = heapq.heappop(open_list)
            if current in visited:
                continue
            visited.add(current)
            explored_order.append(current)
            nodes_explored += 1
            if current == self.goal:
                return path, nodes_explored, current_g, explored_order
            for neighbor in self.valid_neighbors(current):
                new_g = current_g + self.cell_cost(neighbor)
                if neighbor not in g_cost or new_g < g_cost[neighbor]:
                    g_cost[neighbor] = new_g
                    h = self.heuristic(neighbor, self.goal)
                    heapq.heappush(open_list, (new_g + h, new_g, neighbor, path + [neighbor]))
        return None, nodes_explored, 0, explored_order

    def show_path(self, path, visited=None):
        self.clear_path(silent=True)
        self.last_visited = []
        if visited:
            for r, c in visited:
                if (r, c) not in [self.start, self.goal] and self.grid[r][c] == EMPTY:
                    self.grid[r][c] = VISITED
                    self.last_visited.append((r, c))
        self.last_path = []
        if path:
            for r, c in path:
                if (r, c) not in [self.start, self.goal]:
                    self.grid[r][c] = PATH
                    self.last_path.append((r, c))
        self.draw_grid()

    def run_bfs(self):
        start_time = time.perf_counter()
        path, explored, cost, visited = self.bfs()
        elapsed = (time.perf_counter() - start_time) * 1000
        self.display_result("BFS", path, explored, cost, elapsed)
        self.show_path(path, visited)

    def run_astar(self):
        start_time = time.perf_counter()
        path, explored, cost, visited = self.astar()
        elapsed = (time.perf_counter() - start_time) * 1000
        self.display_result("A*", path, explored, cost, elapsed)
        self.show_path(path, visited)

    def compare_algorithms(self):
        t1 = time.perf_counter()
        bfs_path, bfs_explored, bfs_cost, _ = self.bfs()
        bfs_time = (time.perf_counter() - t1) * 1000

        t2 = time.perf_counter()
        astar_path, astar_explored, astar_cost, astar_visited = self.astar()
        astar_time = (time.perf_counter() - t2) * 1000

        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, "BFS vs A* Comparison\n")
        self.output.insert(tk.END, "=" * 38 + "\n")
        self.output.insert(tk.END, f"BFS Found: {'Yes' if bfs_path else 'No'}\n")
        self.output.insert(tk.END, f"BFS Length: {len(bfs_path) - 1 if bfs_path else 0}\n")
        self.output.insert(tk.END, f"BFS Cost: {bfs_cost}\n")
        self.output.insert(tk.END, f"BFS Nodes: {bfs_explored}\n")
        self.output.insert(tk.END, f"BFS Time: {bfs_time:.4f} ms\n\n")
        self.output.insert(tk.END, f"A* Found: {'Yes' if astar_path else 'No'}\n")
        self.output.insert(tk.END, f"A* Length: {len(astar_path) - 1 if astar_path else 0}\n")
        self.output.insert(tk.END, f"A* Cost: {astar_cost}\n")
        self.output.insert(tk.END, f"A* Nodes: {astar_explored}\n")
        self.output.insert(tk.END, f"A* Time: {astar_time:.4f} ms\n\n")
        better = "A* explored fewer or equal nodes." if astar_explored <= bfs_explored else "BFS explored fewer nodes in this map."
        self.output.insert(tk.END, "Conclusion:\n")
        self.output.insert(tk.END, f"{better}\nA* uses Manhattan heuristic for goal-directed search.\n")
        self.update_stats("Compare", len(astar_path) - 1 if astar_path else 0, astar_cost, astar_explored, f"{astar_time:.3f}ms")
        self.show_path(astar_path, astar_visited)
        self.set_status("Comparison complete. Showing A* route on the map.")

    def update_stats(self, algorithm, length, cost, nodes, elapsed):
        values = {
            "Algorithm": algorithm,
            "Path Length": str(length),
            "Path Cost": str(cost),
            "Nodes": str(nodes),
            "Time": str(elapsed),
        }
        for key, value in values.items():
            self.stats_labels[key].config(text=value)

    def display_result(self, algorithm, path, explored, cost, elapsed):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, f"Algorithm: {algorithm}\n")
        self.output.insert(tk.END, "=" * 38 + "\n")
        if path:
            self.output.insert(tk.END, "Path Found: Yes\n")
            self.output.insert(tk.END, f"Path Length: {len(path) - 1}\n")
            self.output.insert(tk.END, f"Path Cost: {cost}\n")
            self.output.insert(tk.END, f"Nodes Explored: {explored}\n")
            self.output.insert(tk.END, f"Execution Time: {elapsed:.4f} ms\n")
            self.output.insert(tk.END, f"Route:\n{path}\n")
            self.status_pill.config(text="PATH FOUND", bg="#064e3b", fg="#bbf7d0")
            self.set_status(f"{algorithm} completed successfully.")
            self.update_stats(algorithm, len(path) - 1, cost, explored, f"{elapsed:.3f}ms")
        else:
            self.output.insert(tk.END, "Path Found: No\n")
            self.output.insert(tk.END, f"Nodes Explored: {explored}\n")
            self.output.insert(tk.END, f"Execution Time: {elapsed:.4f} ms\n")
            self.status_pill.config(text="NO ROUTE", bg="#7f1d1d", fg="#fecaca")
            self.set_status("No valid route found. Remove obstacles or move the hospital.")
            self.update_stats(algorithm, 0, 0, explored, f"{elapsed:.3f}ms")


if __name__ == "__main__":
    root = tk.Tk()
    app = AmbulanceRoutePlanner(root)
    root.mainloop()
