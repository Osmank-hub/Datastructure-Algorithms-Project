"""Interactive DSA studio. Python 3.10+, standard library only."""

from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from dataclasses import dataclass, field
from pathlib import Path
from typing import TypeAlias
from algorithms import (
    FREQ,
    EDGES1,
    EDGES2,
    hanoi,
    traverse,
    level_order,
    huffman,
    graph,
    dijkstra,
    path,
    prim,
)

BG, PANEL, FG, BLUE, GREEN = "#0b1220", "#142238", "#e2e8f0", "#38bdf8", "#34d399"
MUTED = "#94a3b8"
Edge: TypeAlias = tuple[str, str, int]
Pair: TypeAlias = tuple[str, str]


@dataclass
class Frame:
    message: str
    pegs: dict[str, list[int]] = field(default_factory=dict)
    visits: list[int] = field(default_factory=list)
    active: set[str] = field(default_factory=set)
    edges: set[Pair] = field(default_factory=set)
    merges: list[str] = field(default_factory=list)
    codes: dict[str, str] = field(default_factory=dict)
    stack: list[str] = field(default_factory=list)


MODULES = (
    "Overview",
    "Tower of Hanoi",
    "Stack Operations",
    "Binary Trees",
    "Huffman Coding",
    "Dijkstra",
    "Prim",
)
DESCRIPTIONS = (
    "Explore the assigned algorithms",
    "Recursive disk transfer • O(2ⁿ)",
    "Last in, first out • O(1) push/pop (amortized push)",
    "31 nodes • four traversal strategies",
    "Greedy prefix coding • priority queue",
    "Single-source shortest paths • nonnegative weights",
    "Minimum spanning tree • greedy edge selection",
)
ORDERS = {
    "Pre-order": "pre",
    "In-order": "in",
    "Post-order": "post",
    "Level-order": "level",
}


class Studio(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("DSA Studio 3.0 | Algorithm Visualisation")
        self.geometry("1250x820")
        self.minsize(950, 650)
        self.configure(bg=BG)
        self.mode = "Overview"
        self.step = 0
        self.frames: list[Frame] = []
        self.job: str | None = None
        self.stack: list[str] = []
        self.edges: list[Edge] = []
        self.option = tk.StringVar()
        self.speed = tk.DoubleVar(value=550)
        self.entry_value = tk.StringVar()
        self.nav: dict[str, tk.Button] = {}
        self.protocol("WM_DELETE_WINDOW", self.close)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TCombobox", padding=5)
        style.configure("Horizontal.TProgressbar", background=GREEN, troughcolor=PANEL)
        side = tk.Frame(self, bg=PANEL, width=215)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(
            side, text="DSA STUDIO", font=("Segoe UI", 21, "bold"), bg=PANEL, fg=BLUE
        ).pack(pady=(25, 0))
        tk.Label(side, text="ALGORITHM LAB / 3.0", bg=PANEL, fg=MUTED).pack(
            pady=(0, 24)
        )
        for name in MODULES:
            b = tk.Button(
                side,
                text=name,
                anchor="w",
                bg=PANEL,
                fg=FG,
                activebackground="#2563eb",
                activeforeground="white",
                relief="flat",
                font=("Segoe UI", 11),
                padx=14,
                pady=10,
                command=lambda n=name: self.select(n),
            )
            b.pack(fill="x", padx=10, pady=3)
            self.nav[name] = b
        tk.Label(side, text="PYTHON  /  DSA PROJECT", bg=PANEL, fg=MUTED).pack(
            side="bottom", pady=20
        )
        main = tk.Frame(self, bg=BG)
        main.pack(side="left", fill="both", expand=True, padx=22, pady=18)
        self.title_label = tk.Label(main, bg=BG, fg=FG, font=("Segoe UI", 25, "bold"))
        self.title_label.pack(anchor="w")
        self.subtitle = tk.Label(main, bg=BG, fg=MUTED, font=("Segoe UI", 11))
        self.subtitle.pack(anchor="w")
        self.controls = tk.Frame(main, bg=BG)
        self.controls.pack(fill="x", pady=12)
        self.canvas = tk.Canvas(main, bg=PANEL, highlightthickness=0, height=350)
        self.canvas.pack(fill="both", expand=True)
        bar = tk.Frame(main, bg=BG)
        bar.pack(fill="x", pady=8)
        for label, fn in [
            ("Run", self.run),
            ("Previous", lambda: self.manual(-1)),
            ("Next", lambda: self.manual(1)),
            ("Play", self.play),
            ("Pause", self.pause),
            ("Reset", self.reset),
            ("Export log", self.export),
        ]:
            tk.Button(
                bar,
                text=label,
                command=fn,
                bg="#1d4ed8" if label in ("Run", "Play") else PANEL,
                fg="white",
                relief="flat",
                padx=9,
                pady=7,
            ).pack(side="left", padx=2)
        tk.Label(bar, text="Delay (ms)", bg=BG, fg=MUTED).pack(
            side="left", padx=(10, 2)
        )
        ttk.Scale(bar, from_=100, to=1500, variable=self.speed, length=100).pack(
            side="left"
        )
        self.progress = ttk.Progressbar(main, maximum=100)
        self.progress.pack(fill="x")
        self.status = tk.Label(
            main, bg=BG, fg=GREEN, anchor="w", justify="left", wraplength=850
        )
        self.status.pack(fill="x", pady=5)
        logbox = tk.Frame(main, bg=PANEL)
        logbox.pack(fill="x")
        self.log = tk.Text(
            logbox,
            height=8,
            bg=PANEL,
            fg=FG,
            font=("Consolas", 10),
            wrap="word",
            state="disabled",
            relief="flat",
        )
        scroll = ttk.Scrollbar(logbox, command=self.log.yview)
        self.log.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.log.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw())
        self.select("Overview")

    def select(self, name: str) -> None:
        self.pause()
        self.mode = name
        self.title_label.configure(text=name)
        self.subtitle.configure(text=DESCRIPTIONS[MODULES.index(name)])
        for key, button in self.nav.items():
            button.configure(bg="#1d4ed8" if key == name else PANEL)
        for widget in self.controls.winfo_children():
            widget.destroy()
        choices = {
            "Tower of Hanoi": [str(i) for i in range(1, 9)],
            "Binary Trees": list(ORDERS),
            "Dijkstra": ["Figure 1", "Figure 2"],
            "Prim": ["Figure 1", "Figure 2"],
        }
        if name in choices:
            self.option.set("3" if name == "Tower of Hanoi" else choices[name][0])
            box = ttk.Combobox(
                self.controls,
                textvariable=self.option,
                values=choices[name],
                state="readonly",
                width=18,
            )
            box.pack(side="left")
            box.bind("<<ComboboxSelected>>", lambda event: self.run())
        if name == "Stack Operations":
            self.entry_value.set("")
            entry = ttk.Entry(self.controls, textvariable=self.entry_value)
            entry.pack(side="left")
            entry.bind("<Return>", lambda event: self.push())
            for label, fn in [
                ("Push", self.push),
                ("Pop", self.pop),
                ("Peek", self.peek),
                ("Clear", self.clear_stack),
            ]:
                ttk.Button(self.controls, text=label, command=fn).pack(
                    side="left", padx=4
                )
        self.run()

    def stack_frame(self, message: str) -> None:
        self.pause()
        self.frames.append(Frame(message, stack=self.stack.copy()))
        self.step = len(self.frames) - 1
        self.draw()

    def push(self) -> None:
        value = self.entry_value.get().strip()
        if not value:
            messagebox.showwarning("Stack", "Enter a value.", parent=self)
            return
        self.stack.append(value)
        self.entry_value.set("")
        self.stack_frame(f"Push {value} | size {len(self.stack)}")

    def pop(self) -> None:
        if not self.stack:
            self.stack_frame("Stack underflow: empty stack")
            return
        self.stack_frame(f"Pop {self.stack.pop()} | size {len(self.stack)}")

    def peek(self) -> None:
        self.stack_frame(f"Top: {self.stack[-1]}" if self.stack else "Stack is empty")

    def clear_stack(self) -> None:
        self.stack.clear()
        self.stack_frame("Stack cleared")

    def run(self) -> None:
        self.pause()
        try:
            frames = self.build_frames()
        except (ValueError, KeyError, TypeError) as exc:
            messagebox.showerror("Execution error", str(exc), parent=self)
            return
        self.frames = frames
        self.step = 0
        self.draw()

    def build_frames(self) -> list[Frame]:
        m = self.mode
        if m == "Tower of Hanoi":
            n = int(self.option.get())
            if not 1 <= n <= 8:
                raise ValueError("Choose 1–8 disks")
            pegs: dict[str, list[int]] = {"A": list(range(n, 0, -1)), "B": [], "C": []}
            frames = [
                Frame(
                    f"Initial state | minimum moves: {2**n-1}",
                    pegs={k: v.copy() for k, v in pegs.items()},
                )
            ]
            for i, (disk, a, b) in enumerate(hanoi(n), 1):
                pegs[a].pop()
                pegs[b].append(disk)
                frames.append(
                    Frame(
                        f"Move {i}: disk {disk}, {a} → {b}",
                        pegs={k: v.copy() for k, v in pegs.items()},
                    )
                )
            return frames
        if m == "Binary Trees":
            order = ORDERS[self.option.get()]
            seq = list(level_order() if order == "level" else traverse(1, order))
            return [Frame("Start traversal")] + [
                Frame(f"Visit {v} | order: {seq[:i+1]}", visits=seq[: i + 1])
                for i, v in enumerate(seq)
            ]
        if m == "Huffman Coding":
            codes, merges = huffman(FREQ)
            bits = sum(FREQ[s] * len(code) for s, code in codes.items())
            lines = [f"{a} + {b} = {weight}" for a, b, weight in merges]
            return (
                [Frame("Initial frequencies")]
                + [
                    Frame(f"Merge {line}", merges=lines[: i + 1])
                    for i, line in enumerate(lines)
                ]
                + [
                    Frame(
                        f"Final codes | {bits} bits | {sum(FREQ.values())} symbols",
                        codes=codes,
                    )
                ]
            )
        if m in ("Dijkstra", "Prim"):
            self.edges = list(EDGES1 if self.option.get() == "Figure 1" else EDGES2)
            g = graph(self.edges)
            frames = [Frame("Start at A", active={"A"})]
            if m == "Dijkstra":
                dist, prev, trace = dijkstra(g, "A")
                settled: set[str] = set()
                parents: dict[str, str] = {}
                for u, d, changes in trace:
                    settled.add(u)
                    for v, _ in changes:
                        parents[v] = u
                    frames.append(
                        Frame(
                            f"Settle {u}: {d}; updates {changes}",
                            active=settled.copy(),
                            edges={(a, b) for b, a in parents.items()},
                        )
                    )
                target = "L" if "L" in g else "J"
                route = path(prev, target)
                details = "\n".join(
                    f'A → {v}: {dist[v]} | {" → ".join(path(prev,v))}'
                    for v in sorted(g)
                )
                frames.append(
                    Frame(
                        f'Final path: {" → ".join(route)} | cost {dist[target]}\n{details}',
                        active=set(route),
                        edges=set(zip(route, route[1:])),
                    )
                )
            else:
                active = {"A"}
                selected: set[Pair] = set()
                total = 0
                for a, b, weight in prim(g, "A"):
                    active.update((a, b))
                    selected.add((a, b))
                    total += weight
                    frames.append(
                        Frame(
                            f"Add {a}–{b}: {weight} | total {total}",
                            active=active.copy(),
                            edges=selected.copy(),
                        )
                    )
            return frames
        if m == "Stack Operations":
            return [Frame("LIFO stack | top at right", stack=self.stack.copy())]
        return [Frame("Select an algorithm to begin")]

    def advance(self, delta: int) -> None:
        self.step = max(0, min(len(self.frames) - 1, self.step + delta))
        self.draw()

    def manual(self, delta: int) -> None:
        self.pause()
        self.advance(delta)

    def reset(self) -> None:
        self.pause()
        self.step = 0
        self.draw()

    def pause(self) -> None:
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None

    def play(self) -> None:
        self.pause()
        if self.step == len(self.frames) - 1:
            self.step = 0
            self.draw()

        def tick() -> None:
            self.job = None
            if self.step < len(self.frames) - 1:
                self.advance(1)
            if self.step < len(self.frames) - 1:
                self.job = self.after(int(self.speed.get()), tick)

        if len(self.frames) > 1:
            self.job = self.after(int(self.speed.get()), tick)

    def close(self) -> None:
        self.pause()
        self.destroy()

    def export(self) -> None:
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=".txt", filetypes=[("Text report", "*.txt")]
        )
        if filename:
            try:
                Path(filename).write_text(
                    f"DSA Studio 3.0 | {self.mode}\n\n"
                    + "\n".join(f.message for f in self.frames),
                    encoding="utf-8",
                )
            except OSError as exc:
                messagebox.showerror("Export failed", str(exc), parent=self)

    def draw(self) -> None:
        if not self.frames:
            return
        c = self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 1)
        h = max(c.winfo_height(), 1)
        if w < 100 or h < 100:
            return
        f = self.frames[self.step]
        m = self.mode

        def text(
            x: float, y: float, value: object, size: int = 13, color: str = FG
        ) -> None:
            c.create_text(
                x, y, text=str(value), fill=color, font=("Segoe UI", size, "bold")
            )

        def node(
            x: float, y: float, value: object, active: bool = False, r: float = 17
        ) -> None:
            c.create_oval(
                x - r,
                y - r,
                x + r,
                y + r,
                fill="#047857" if active else "#243b55",
                outline=BLUE,
            )
            text(x, y, value, 10)

        if m == "Tower of Hanoi":
            height = min(30, (h - 75) / 9)
            colors = ["#2563eb", "#0d9488", "#7c3aed", "#d97706"]
            for i, (peg, disks) in enumerate(f.pegs.items()):
                x = w * (i + 1) / 4
                base = h - 40
                c.create_line(x, 25, x, base, fill=MUTED, width=4)
                c.create_line(x - w / 10, base, x + w / 10, base, fill=MUTED, width=3)
                text(x, h - 19, peg)
                for j, d in enumerate(disks):
                    half = (0.035 + d * 0.009) * w
                    y = base - j * height
                    c.create_rectangle(
                        x - half,
                        y - height + 3,
                        x + half,
                        y,
                        fill=colors[d % 4],
                        outline="",
                    )
                    text(x, y - height / 2, d, 10)
        elif m == "Binary Trees":
            pos = {
                n: (
                    (n - 2 ** (n.bit_length() - 1) + 0.5)
                    * w
                    / 2 ** (n.bit_length() - 1),
                    30 + (n.bit_length() - 1) * (h - 70) / 4,
                )
                for n in range(1, 32)
            }
            for n in range(2, 32):
                c.create_line(*pos[n // 2], *pos[n], fill=MUTED)
            rank = {v: i + 1 for i, v in enumerate(f.visits)}
            r = min(15, w / 40)
            for n, (x, y) in pos.items():
                node(x, y, n, n in rank, r)
                if n in rank:
                    text(x, y + r + 8, rank[n], 8, GREEN)
        elif m in ("Dijkstra", "Prim"):
            layout1 = {
                "A": (0.12, 0.12),
                "B": (0.47, 0.12),
                "C": (0.88, 0.12),
                "D": (0.32, 0.40),
                "E": (0.65, 0.40),
                "F": (0.06, 0.65),
                "G": (0.22, 0.65),
                "H": (0.46, 0.65),
                "I": (0.65, 0.65),
                "J": (0.88, 0.65),
                "K": (0.32, 0.90),
                "L": (0.88, 0.90),
            }
            layout2 = {
                "A": (0.12, 0.12),
                "B": (0.40, 0.12),
                "C": (0.72, 0.12),
                "D": (0.27, 0.38),
                "E": (0.49, 0.40),
                "F": (0.88, 0.40),
                "G": (0.49, 0.66),
                "H": (0.72, 0.66),
                "I": (0.27, 0.90),
                "J": (0.76, 0.90),
            }
            layout = layout1 if self.option.get() == "Figure 1" else layout2
            pos = {v: (x * w, y * h) for v, (x, y) in layout.items()}
            for a, b, k in self.edges:
                x, y = pos[a]
                xx, yy = pos[b]
                on = (a, b) in f.edges or (b, a) in f.edges
                c.create_line(
                    x, y, xx, yy, fill=GREEN if on else "#64748b", width=4 if on else 1
                )
                mx, my = (x + xx) / 2, (y + yy) / 2
                c.create_rectangle(
                    mx - 10, my - 9, mx + 10, my + 9, fill=PANEL, outline=""
                )
                text(mx, my, k, 10, BLUE)
            for v, (x, y) in pos.items():
                node(x, y, v, v in f.active)
        elif m == "Huffman Coding":
            if f.codes:
                text(w / 2, 25, "Symbol     Frequency     Prefix code", 14, BLUE)
                for i, (s, code) in enumerate(sorted(f.codes.items())):
                    text(
                        w / 2,
                        55 + i * (h - 65) / 5,
                        f"{s}           {FREQ[s]}           {code}",
                        15,
                    )
            else:
                for i, (s, frequency) in enumerate(FREQ.items()):
                    node(w * (i + 1) / 6, 35, f"{s}:{frequency}", True, 22)
                for i, line in enumerate(f.merges):
                    text(w / 2, 80 + i * (h - 90) / 4, line, 12)
        elif m == "Stack Operations":
            visible = f.stack[-12:]
            text(
                w / 2,
                30,
                f"Stack size: {len(f.stack)} | showing last {len(visible)}",
                14,
                BLUE,
            )
            if not visible:
                text(w / 2, h / 2, "Empty stack", 20)
            for i, value in enumerate(visible):
                x = (i + 0.5) * w / max(1, len(visible))
                r = min(25, w / (2 * max(1, len(visible))) - 3)
                node(x, h / 2, value if len(value) <= 6 else value[:5] + "…", True, r)
                if i == len(visible) - 1:
                    text(x, h / 2 + r + 20, "TOP", 10, GREEN)
        else:
            text(w / 2, 35, "Interactive Algorithm Lab", 23, BLUE)
            for i, name in enumerate(MODULES[1:]):
                col, row = i % 2, i // 2
                x0 = 15 + col * w / 2
                y0 = 65 + row * (h - 75) / 3
                x1 = x0 + w / 2 - 30
                y1 = y0 + (h - 75) / 3 - 10
                tag = f"module{i}"
                c.create_rectangle(
                    x0, y0, x1, y1, fill="#1c304a", outline="#34516c", tags=tag
                )
                c.create_text(
                    (x0 + x1) / 2,
                    (y0 + y1) / 2,
                    text=name,
                    fill=FG,
                    font=("Segoe UI", 14, "bold"),
                    tags=tag,
                )
                c.tag_bind(tag, "<Button-1>", lambda event, n=name: self.select(n))
        self.progress.configure(value=100 * self.step / max(1, len(self.frames) - 1))
        self.status.configure(
            text=f"Step {self.step} / {len(self.frames)-1}  |  {f.message.splitlines()[0]}"
        )
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.insert(
            "end", "\n".join(frame.message for frame in self.frames[: self.step + 1])
        )
        self.log.see("end")
        self.log.configure(state="disabled")


if __name__ == "__main__":
    Studio().mainloop()
