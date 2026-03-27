import tkinter as tk
from tkinter import simpledialog
import webbrowser

class OverlayDraw:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Soccer Tactical Overlay")

        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)

        self.root.configure(bg="black")
        self.root.attributes("-alpha", 0.3)

        self.canvas = tk.Canvas(self.root, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # ===== STATE =====
        self.current_tool = "draw"
        self.start_x = None
        self.start_y = None
        self.overlay_visible = True

        # ===== TOOLBAR =====
        toolbar = tk.Frame(self.root, bg="gray")
        toolbar.place(relx=0.5, rely=0.95, anchor="center")

        tools = [
            ("Draw", "draw"),
            ("Arrow", "arrow"),
            ("Pressure", "pressure"),
            ("Ball", "ball"),
            ("Square", "square"),
            ("Eraser", "erase")
        ]

        for text, tool in tools:
            tk.Button(toolbar, text=text,
                      command=lambda t=tool: self.set_tool(t)).pack(side="left", padx=4)

        tk.Button(toolbar, text="Field", command=self.draw_field).pack(side="left", padx=4)
        tk.Button(toolbar, text="22 Players", command=self.add_players).pack(side="left", padx=4)
        tk.Button(toolbar, text="Open Link", command=self.open_link).pack(side="left", padx=4)
        tk.Button(toolbar, text="Clear", command=self.clear).pack(side="left", padx=4)
        tk.Button(toolbar, text="Hide/Show", command=self.toggle_overlay).pack(side="left", padx=4)
        tk.Button(toolbar, text="EXIT", command=self.root.destroy).pack(side="left", padx=4)

        # Bind mouse
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        self.root.mainloop()

    # ===== TOOLS =====
    def set_tool(self, tool):
        self.current_tool = tool

    def clear(self):
        self.canvas.delete("all")

    def toggle_overlay(self):
        if self.overlay_visible:
            self.root.attributes("-alpha", 0.05)
        else:
            self.root.attributes("-alpha", 0.3)
        self.overlay_visible = not self.overlay_visible

    def open_link(self):
        link = simpledialog.askstring("Open Link", "Enter URL:")
        if link:
            webbrowser.open(link)

    # ===== FIELD =====
    def draw_field(self):
        self.canvas.delete("field")

        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()

        margin = 50

        # Outer
        self.canvas.create_rectangle(margin, margin, w-margin, h-margin,
                                     outline="white", width=3, tags="field")

        # Mid line
        self.canvas.create_line(w/2, margin, w/2, h-margin,
                                fill="white", width=2, tags="field")

        # Center circle
        self.canvas.create_oval(w/2-80, h/2-80, w/2+80, h/2+80,
                                outline="white", width=2, tags="field")

    # ===== PLAYERS =====
    def add_players(self):
        r = 12

        # LEFT TEAM (blue)
        for i in range(11):
            x = 150
            y = 100 + i * 50
            self.create_player(x, y, "blue")

        # RIGHT TEAM (red)
        for i in range(11):
            x = self.canvas.winfo_width() - 150
            y = 100 + i * 50
            self.create_player(x, y, "red")

    def create_player(self, x, y, color):
        r = 12
        player = self.canvas.create_oval(
            x-r, y-r, x+r, y+r,
            fill=color, outline="white", width=2
        )
        self.make_draggable(player)

    def make_draggable(self, item):
        def start_drag(event):
            self.drag_data = (event.x, event.y)

        def drag(event):
            dx = event.x - self.drag_data[0]
            dy = event.y - self.drag_data[1]
            self.canvas.move(item, dx, dy)
            self.drag_data = (event.x, event.y)

        self.canvas.tag_bind(item, "<Button-1>", start_drag)
        self.canvas.tag_bind(item, "<B1-Motion>", drag)

    # ===== MOUSE =====
    def on_click(self, event):
        self.start_x = event.x
        self.start_y = event.y

        if self.current_tool == "ball":
            r = 10
            self.canvas.create_oval(
                event.x-r, event.y-r,
                event.x+r, event.y+r,
                fill="white", outline="black", width=2
            )

        elif self.current_tool == "erase":
            items = self.canvas.find_overlapping(
                event.x-5, event.y-5, event.x+5, event.y+5
            )
            for item in items:
                self.canvas.delete(item)

    def on_drag(self, event):
        if self.current_tool == "draw":
            self.canvas.create_line(
                self.start_x, self.start_y,
                event.x, event.y,
                fill="red", width=3
            )
            self.start_x = event.x
            self.start_y = event.y

        elif self.current_tool == "arrow":
            self.canvas.delete("preview")
            self.canvas.create_line(
                self.start_x, self.start_y,
                event.x, event.y,
                arrow=tk.LAST,
                fill="yellow", width=3,
                tags="preview"
            )

        elif self.current_tool == "square":
            self.canvas.delete("preview")
            self.canvas.create_rectangle(
                self.start_x, self.start_y,
                event.x, event.y,
                outline="white", width=2,
                tags="preview"
            )

        elif self.current_tool == "erase":
            items = self.canvas.find_overlapping(
                event.x-5, event.y-5, event.x+5, event.y+5
            )
            for item in items:
                self.canvas.delete(item)

    def on_release(self, event):
        if self.current_tool == "arrow":
            self.canvas.delete("preview")
            self.canvas.create_line(
                self.start_x, self.start_y,
                event.x, event.y,
                arrow=tk.LAST,
                fill="yellow", width=3
            )

        elif self.current_tool == "pressure":
            r = 30
            self.canvas.create_oval(
                event.x-r, event.y-r,
                event.x+r, event.y+r,
                outline="red", width=3
            )

        elif self.current_tool == "square":
            self.canvas.delete("preview")
            self.canvas.create_rectangle(
                self.start_x, self.start_y,
                event.x, event.y,
                outline="white", width=2
            )


# RUN
OverlayDraw()