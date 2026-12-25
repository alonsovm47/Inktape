import hashlib
import json
import os
import re
import textwrap
import time
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk


class BookmarkTooltip:
    """Lightweight hovering label for full chapter names and word counts."""

    def __init__(self, parent: tk.Misc):
        self.parent = parent
        self.win = None
        self.label = None
        self.bg = "#FFFDF5"
        self.fg = "#1A1A1A"
        self.border = "#8D867B"

    def set_theme(self, bg: str, fg: str, border: str):
        self.bg = bg
        self.fg = fg
        self.border = border
        if self.label is not None and self.label.winfo_exists():
            self.label.configure(bg=bg, fg=fg)
        if self.win is not None and self.win.winfo_exists():
            self.win.configure(bg=border)

    def show(self, text: str, x: int, y: int):
        if not text:
            self.hide()
            return

        if self.win is None or not self.win.winfo_exists():
            self.win = tk.Toplevel(self.parent)
            self.win.wm_overrideredirect(True)
            self.win.configure(bg=self.border)
            self.label = tk.Label(
                self.win,
                text=text,
                font=("Courier New", 10),
                bg=self.bg,
                fg=self.fg,
                justify=tk.LEFT,
                padx=8,
                pady=4,
            )
            self.label.pack(padx=1, pady=1)
        else:
            self.label.configure(text=text, bg=self.bg, fg=self.fg)
            self.win.configure(bg=self.border)

        self.win.wm_geometry(f"+{x + 14}+{y + 12}")
        self.win.lift()

    def hide(self):
        if self.win is not None and self.win.winfo_exists():
            self.win.destroy()
        self.win = None
        self.label = None


class ProjectPickerDialog(tk.Toplevel):
    """Modal dialog shown on startup to create or open an .inkt project."""

    def __init__(self, parent: tk.Tk, default_dir: str):
        super().__init__(parent)
        self.title("Inktape — Select Project")
        self.geometry("430x215")
        self.resizable(False, False)

        self.default_dir = default_dir
        self.selected_path = None

        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.lift()
        self.focus_force()

        container = tk.Frame(self, padx=20, pady=18)
        container.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            container,
            text="Inktape",
            font=("Courier New", 18, "bold"),
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            container,
            text="Say no to slop.",
            font=("Courier New", 10, "bold"),
            fg="#2D6A4F",
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 2))

        tk.Label(
            container,
            text="Offline first-draft recorder with chained keystroke proof.",
            fg="#555555",
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 14))

        btn_row = tk.Frame(container)
        btn_row.pack(fill=tk.X, pady=(4, 12))

        tk.Button(
            btn_row,
            text="New .inkt Project",
            width=18,
            command=self._new_project,
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            btn_row,
            text="Open Existing Project",
            width=18,
            command=self._open_project,
        ).pack(side=tk.LEFT)

        tk.Button(
            container,
            text="Cancel",
            command=self._on_cancel,
        ).pack(anchor="e", pady=(10, 0))

    def _sanitize_name(self, name: str) -> str:
        cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip()).strip("_")
        return cleaned or "first_draft"

    def _new_project(self):
        name = simpledialog.askstring(
            "New Project",
            "Project name:",
            parent=self,
        )
        if not name:
            return

        safe_name = self._sanitize_name(name)
        initial_path = os.path.join(self.default_dir, f"{safe_name}.inkt")
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Save New Inktape Project",
            initialdir=self.default_dir,
            initialfile=os.path.basename(initial_path),
            defaultextension=".inkt",
            filetypes=[("Inktape Project", "*.inkt"), ("All Files", "*.*")],
        )
        if not path:
            return

        if not path.lower().endswith(".inkt"):
            path = f"{path}.inkt"

        self.selected_path = path
        self.destroy()

    def _open_project(self):
        path = filedialog.askopenfilename(
            parent=self,
            title="Open Inktape Project",
            initialdir=self.default_dir,
            filetypes=[
                ("Inktape Project", "*.inkt"),
                ("Legacy Inktape Log", "*.inkt.jsonl"),
                ("All Files", "*.*"),
            ],
        )
        if not path:
            return

        self.selected_path = path
        self.destroy()

    def _on_cancel(self):
        self.selected_path = None
        self.destroy()


class TargetsDialog(tk.Toplevel):
    """Modal dialog to edit both manuscript and session word count goals."""

    def __init__(self, parent: tk.Tk, manuscript_target: int, session_goal: int):
        super().__init__(parent)
        self.title("Targets & Goals")
        self.geometry("330x195")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.result = None
        self.protocol("WM_DELETE_WINDOW", self._cancel)

        frame = tk.Frame(self, padx=18, pady=16)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text="Manuscript word goal:", anchor="w").pack(fill=tk.X)
        self.book_var = tk.StringVar(value=str(manuscript_target))
        book_entry = tk.Entry(frame, textvariable=self.book_var)
        book_entry.pack(fill=tk.X, pady=(2, 10))

        tk.Label(frame, text="Session word goal:", anchor="w").pack(fill=tk.X)
        self.session_var = tk.StringVar(value=str(session_goal))
        session_entry = tk.Entry(frame, textvariable=self.session_var)
        session_entry.pack(fill=tk.X, pady=(2, 14))

        btns = tk.Frame(frame)
        btns.pack(fill=tk.X)

        tk.Button(btns, text="Save", width=10, command=self._save).pack(side=tk.RIGHT)
        tk.Button(btns, text="Cancel", width=10, command=self._cancel).pack(
            side=tk.RIGHT, padx=(0, 8)
        )

        book_entry.focus_set()
        book_entry.select_range(0, tk.END)
        self.bind("<Return>", lambda _e: self._save())
        self.bind("<Escape>", lambda _e: self._cancel())

    def _save(self):
        try:
            book_val = int(self.book_var.get().strip())
            session_val = int(self.session_var.get().strip())
        except ValueError:
            messagebox.showwarning("Invalid Input", "Enter whole numbers for both goals.", parent=self)
            return

        if book_val < 1 or book_val > 2000000 or session_val < 1 or session_val > 100000:
            messagebox.showwarning(
                "Out of Range",
                "Manuscript goal must be 1–2,000,000 and session goal 1–100,000.",
                parent=self,
            )
            return

        self.result = (book_val, session_val)
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()


class InktapeApp:
    ALIGN_MODES = ("center", "left", "right", "justify")
    BOOKMARK_RE = re.compile(r"^\s*~\s*(\S.*)$")

    def __init__(self, root: tk.Tk, project_path: str):
        self.root = root
        self.dark_mode = False
        self.hemingway_mode = True
        self.sidebar_visible = True
        self.align_index = 1  # Start on left; cycles center -> left -> right -> justify
        self.daily_goal = 1000
        self.manuscript_target = 50000
        self.session_start_words = 0

        self.bookmarks = []  # list of (line_num, label, word_count)
        self.project_path = ""
        self.prev_hash = "GENESIS"
        self.event_count = 0
        self.keystrokes = 0
        self.backspaces = 0
        self.overwrites = 0
        self.blocked_count = 0
        self.start_ts = time.time()
        self.last_ts = self.start_ts
        self._suppress_next_key = False
        self._refresh_job = None
        self._hover_index = None

        self._build_ui()
        self.bookmark_tooltip = BookmarkTooltip(self.root)
        self._configure_align_tags()
        self._bind_events()
        self._apply_theme()
        self._apply_alignment()
        self._load_project(project_path)

    def _build_ui(self):
        top = tk.Frame(self.root, padx=10, pady=6)
        top.pack(fill=tk.X)

        left_bar = tk.Frame(top)
        left_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(left_bar, text="New", command=self.new_project).pack(side=tk.LEFT, padx=(0, 4))
        tk.Button(left_bar, text="Open", command=self.open_project).pack(side=tk.LEFT, padx=(0, 8))

        self.status_var = tk.StringVar(value="Keys: 0 | Del: 0 | Chain: OK")
        self.status_label = tk.Label(left_bar, textvariable=self.status_var, anchor="w")
        self.status_label.pack(side=tk.LEFT, padx=(2, 0))

        right_bar = tk.Frame(top)
        right_bar.pack(side=tk.RIGHT)

        self.toc_btn = tk.Button(right_bar, text="Chapters", command=self.toggle_sidebar)
        self.toc_btn.pack(side=tk.LEFT, padx=(0, 4))
        tk.Button(right_bar, text="—", width=3, command=self.insert_em_dash).pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.align_btn = tk.Button(
            right_bar, text="Align: Left", command=self.toggle_alignment
        )
        self.align_btn.pack(side=tk.LEFT, padx=(0, 4))
        tk.Button(right_bar, text="Targets", command=self.set_targets).pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.hemingway_btn = tk.Button(
            right_bar, text="Hemingway: ON", command=self.toggle_hemingway
        )
        self.hemingway_btn.pack(side=tk.LEFT, padx=(0, 4))
        self.theme_btn = tk.Button(right_bar, text="Dark", command=self.toggle_theme)
        self.theme_btn.pack(side=tk.LEFT, padx=(0, 4))
        tk.Button(right_bar, text="Export", command=self.export_txt).pack(side=tk.LEFT)

        self.progress_frame = tk.Frame(self.root, padx=10, pady=3)
        self.progress_frame.pack(fill=tk.X)

        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")
        self.style.configure(
            "Book.Horizontal.TProgressbar",
            troughcolor="#DDD8CE",
            background="#2D6A4F",
            bordercolor="#C5BFB3",
            lightcolor="#2D6A4F",
            darkcolor="#2D6A4F",
            thickness=8,
        )
        self.style.configure(
            "Session.Horizontal.TProgressbar",
            troughcolor="#DDD8CE",
            background="#8D6E63",
            bordercolor="#C5BFB3",
            lightcolor="#8D6E63",
            darkcolor="#8D6E63",
            thickness=8,
        )

        book_box = tk.Frame(self.progress_frame)
        book_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))

        self.book_var = tk.StringVar(value="Book: 0/50,000 (0.0%)")
        self.book_label = tk.Label(
            book_box, textvariable=self.book_var, anchor="w", font=("TkDefaultFont", 8)
        )
        self.book_label.pack(side=tk.LEFT, padx=(0, 6))

        self.book_bar = ttk.Progressbar(
            book_box,
            style="Book.Horizontal.TProgressbar",
            orient=tk.HORIZONTAL,
            mode="determinate",
            maximum=100.0,
            value=0.0,
        )
        self.book_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)

        session_box = tk.Frame(self.progress_frame)
        session_box.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.session_var = tk.StringVar(value="Session: +0/1,000 (0.0%)")
        self.session_label = tk.Label(
            session_box, textvariable=self.session_var, anchor="w", font=("TkDefaultFont", 8)
        )
        self.session_label.pack(side=tk.LEFT, padx=(0, 6))

        self.session_bar = ttk.Progressbar(
            session_box,
            style="Session.Horizontal.TProgressbar",
            orient=tk.HORIZONTAL,
            mode="determinate",
            maximum=100.0,
            value=0.0,
        )
        self.session_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.workspace = tk.Frame(self.root)
        self.workspace.pack(fill=tk.BOTH, expand=True)

        self.sidebar = tk.Frame(self.workspace, width=260, padx=8, pady=10)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        self.sidebar_title = tk.Label(
            self.sidebar,
            text="CHAPTERS (~)",
            font=("Courier New", 9, "bold"),
            anchor="w",
        )
        self.sidebar_title.pack(fill=tk.X, pady=(0, 6))

        list_wrap = tk.Frame(self.sidebar)
        list_wrap.pack(fill=tk.BOTH, expand=True)

        self.bookmark_scroll = tk.Scrollbar(list_wrap, orient=tk.VERTICAL)
        self.bookmark_list = tk.Listbox(
            list_wrap,
            font=("Courier New", 10),
            activestyle="none",
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=0,
            yscrollcommand=self.bookmark_scroll.set,
        )
        self.bookmark_scroll.config(command=self.bookmark_list.yview)
        self.bookmark_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.bookmark_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.bookmark_list.bind("<<ListboxSelect>>", self._on_bookmark_select)
        self.bookmark_list.bind("<Motion>", self._on_bookmark_hover)
        self.bookmark_list.bind("<Leave>", self._on_bookmark_leave)

        self.text = scrolledtext.ScrolledText(
            self.workspace,
            wrap=tk.WORD,
            font=("Courier New", 12),
            undo=False,
            padx=28,
            pady=24,
            relief=tk.FLAT,
            borderwidth=0,
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _configure_align_tags(self):
        self.text.tag_configure("align_center", justify="center", lmargin1=28, lmargin2=28, rmargin=28)
        self.text.tag_configure("align_left", justify="left", lmargin1=28, lmargin2=28, rmargin=28)
        self.text.tag_configure("align_right", justify="right", lmargin1=28, lmargin2=28, rmargin=28)
        self.text.tag_configure("align_justify", justify="left", lmargin1=28, lmargin2=28, rmargin=56)

    def _current_align(self) -> str:
        return self.ALIGN_MODES[self.align_index]

    def _apply_alignment(self):
        mode = self._current_align()
        label_map = {
            "center": "Align: Center",
            "left": "Align: Left",
            "right": "Align: Right",
            "justify": "Align: Justify",
        }
        self.align_btn.configure(text=label_map[mode])

        for tag in ("align_center", "align_left", "align_right", "align_justify"):
            self.text.tag_remove(tag, "1.0", tk.END)
        self.text.tag_add(f"align_{mode}", "1.0", tk.END)

    def toggle_alignment(self):
        self.align_index = (self.align_index + 1) % len(self.ALIGN_MODES)
        self._apply_alignment()
        self.text.focus_set()

    def toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        if self.sidebar_visible:
            self.sidebar.pack(side=tk.LEFT, fill=tk.Y, before=self.text)
            self.sidebar.pack_propagate(False)
            self._refresh_bookmarks()
        else:
            self.bookmark_tooltip.hide()
            self._hover_index = None
            self.sidebar.pack_forget()
        self.text.focus_set()

    def _schedule_bookmark_refresh(self):
        if self._refresh_job is not None:
            self.root.after_cancel(self._refresh_job)
        self._refresh_job = self.root.after_idle(self._refresh_bookmarks)

    def _refresh_bookmarks(self):
        self._refresh_job = None
        content = self.text.get("1.0", "end-1c")
        lines = content.split("\n")

        self.bookmarks.clear()
        self.bookmark_list.delete(0, tk.END)
        self._hover_index = None
        self.bookmark_tooltip.hide()

        markers = []
        for idx, line in enumerate(lines, start=1):
            match = self.BOOKMARK_RE.match(line)
            if match:
                name = match.group(1).strip()
                markers.append((idx, name))

        for pos, (line_num, name) in enumerate(markers):
            next_line = markers[pos + 1][0] if pos + 1 < len(markers) else len(lines) + 1
            chapter_text = "\n".join(lines[line_num : next_line - 1])
            wc = len(chapter_text.split())
            self.bookmarks.append((line_num, name, wc))
            self.bookmark_list.insert(tk.END, f"L{line_num}: {name} ({wc:,}w)")

    def _on_bookmark_hover(self, event: tk.Event):
        if not self.sidebar_visible:
            return
        idx = self.bookmark_list.nearest(event.y)
        bbox = self.bookmark_list.bbox(idx)
        if not bbox or idx < 0 or idx >= len(self.bookmarks):
            self._on_bookmark_leave()
            return

        line_num, name, wc = self.bookmarks[idx]
        text = f"L{line_num}: {name}\nWords: {wc:,}"
        self._hover_index = idx
        self.bookmark_tooltip.show(text, event.x_root, event.y_root)

    def _on_bookmark_leave(self, _event=None):
        self._hover_index = None
        self.bookmark_tooltip.hide()

    def _on_bookmark_select(self, _event=None):
        selection = self.bookmark_list.curselection()
        if not selection:
            return
        line_num, _name, _wc = self.bookmarks[selection[0]]
        target = f"{line_num}.0"
        self.text.see(target)
        if not self.hemingway_mode:
            self.text.mark_set(tk.INSERT, target)
            self.text.focus_set()

    def _apply_theme(self):
        if self.dark_mode:
            bg, fg, bar_bg = "#141619", "#E6E8EB", "#1D2025"
            side_bg, select_bg, cursor = "#191C21", "#2D3643", "#F2C94C"
            btn_bg, trough = "#272B32", "#2A2F38"
            book_fill, session_fill = "#4EA8DE", "#E09F3E"
            tip_bg, tip_border = "#232830", "#5A6577"
            self.theme_btn.configure(text="Light")
        else:
            bg, fg, bar_bg = "#FAF9F6", "#1A1A1A", "#EFECE6"
            side_bg, select_bg, cursor = "#E8E4DC", "#D6CFC2", "#1A1A1A"
            btn_bg, trough = "#FFFFFF", "#DDD8CE"
            book_fill, session_fill = "#2D6A4F", "#8D6E63"
            tip_bg, tip_border = "#FFFDF5", "#8D867B"
            self.theme_btn.configure(text="Dark")

        if hasattr(self, "bookmark_tooltip"):
            self.bookmark_tooltip.set_theme(tip_bg, fg, tip_border)

        self.root.configure(bg=bar_bg)
        self.workspace.configure(bg=bg)
        self.sidebar.configure(bg=side_bg)
        self.sidebar_title.configure(bg=side_bg, fg=fg)
        self.bookmark_list.configure(
            bg=side_bg, fg=fg, selectbackground=select_bg, selectforeground=fg
        )
        self.progress_frame.configure(bg=bar_bg)
        self.book_label.configure(bg=bar_bg, fg=fg)
        self.session_label.configure(bg=bar_bg, fg=fg)
        self.style.configure(
            "Book.Horizontal.TProgressbar",
            troughcolor=trough, background=book_fill, bordercolor=bar_bg,
            lightcolor=book_fill, darkcolor=book_fill,
        )
        self.style.configure(
            "Session.Horizontal.TProgressbar",
            troughcolor=trough, background=session_fill, bordercolor=bar_bg,
            lightcolor=session_fill, darkcolor=session_fill,
        )

        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame) and widget is not self.workspace:
                widget.configure(bg=bar_bg)
                for child in widget.winfo_children():
                    if isinstance(child, tk.Frame):
                        child.configure(bg=bar_bg)
                        for sub in child.winfo_children():
                            if isinstance(sub, tk.Label):
                                sub.configure(bg=bar_bg, fg=fg)
                            if isinstance(sub, tk.Button):
                                sub.configure(
                                    bg=btn_bg, fg=fg, activebackground=bg, activeforeground=fg
                                )
                    if isinstance(child, tk.Label):
                        child.configure(bg=bar_bg, fg=fg)
                    if isinstance(child, tk.Button):
                        child.configure(bg=btn_bg, fg=fg, activebackground=bg, activeforeground=fg)

        self.status_label.configure(bg=bar_bg, fg=fg)
        self.text.configure(bg=bg, fg=fg, insertbackground=cursor)

    def _snap_to_end(self):
        if not self.hemingway_mode:
            return
        self.text.tag_remove(tk.SEL, "1.0", tk.END)
        self.text.mark_set(tk.INSERT, "end-1c")
        self.text.see(tk.INSERT)

    def _on_mouse_click(self, _event=None):
        if self.hemingway_mode:
            self.root.after_idle(self._snap_to_end)

    def _on_mouse_drag(self, _event=None):
        if self.hemingway_mode:
            self.text.tag_remove(tk.SEL, "1.0", tk.END)
            self.root.after_idle(self._snap_to_end)

    def _block_backspace_hemingway(self, _event=None):
        if not self.hemingway_mode:
            return None
        self._snap_to_end()
        return self._block_action()

    def _bind_events(self):
        blocked_sequences = (
            "<Control-v>",
            "<Control-V>",
            "<Control-Shift-V>",
            "<Control-c>",
            "<Control-C>",
            "<Control-x>",
            "<Control-X>",
            "<Shift-Insert>",
            "<Control-Insert>",
            "<<Paste>>",
            "<<Copy>>",
            "<<Cut>>",
        )
        for seq in blocked_sequences:
            self.text.bind(seq, self._block_action)

        for seq in ("<BackSpace>", "<Control-h>", "<Control-H>"):
            self.text.bind(seq, self._block_backspace_hemingway)

        self.text.bind("<Button-1>", self._on_mouse_click)
        self.text.bind("<B1-Motion>", self._on_mouse_drag)
        self.text.bind("<Double-Button-1>", self._on_mouse_click)
        self.text.bind("<Triple-Button-1>", self._on_mouse_click)

        self.text.bind("<Button-3>", self._block_action)
        self.text.bind("<Button-2>", self._block_action)

        self.text.bind("<Control-Shift-M>", self._hotkey_em_dash)
        self.text.bind("<Control-Shift-m>", self._hotkey_em_dash)
        self.text.bind("<Alt-minus>", self._hotkey_em_dash)

        self.text.bind("<KeyPress>", self._on_keypress)
        self.root.bind("<FocusOut>", lambda _e: self.bookmark_tooltip.hide())

    def _block_action(self, _event=None):
        self.root.bell()
        self.blocked_count += 1
        self._record_event("action_blocked", index=self._cursor_index(), char="")
        return "break"

    def _hotkey_em_dash(self, _event=None):
        self.insert_em_dash()
        self._suppress_next_key = True
        return "break"

    def insert_em_dash(self):
        if self.hemingway_mode:
            self._snap_to_end()
        idx = self._cursor_index()
        self.text.insert(tk.INSERT, "—")
        self._apply_alignment()
        self._schedule_bookmark_refresh()
        self.text.see(tk.INSERT)
        self._record_event("insert", index=idx, char="—")
        self.text.focus_set()

    def _cursor_index(self) -> int:
        return len(self.text.get("1.0", tk.INSERT))

    def _doc_length(self) -> int:
        return len(self.text.get("1.0", "end-1c"))

    def _compute_hash(self, payload: dict) -> str:
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def _record_event(self, op: str, index: int, char: str):
        now = time.time()
        dt_ms = max(0, int(round((now - self.last_ts) * 1000)))
        self.last_ts = now

        self.event_count += 1
        if op == "insert":
            self.keystrokes += 1
        elif op == "overwrite":
            self.overwrites += 1
        elif op in ("backspace", "delete"):
            self.backspaces += 1

        event = {
            "seq": self.event_count,
            "unix_ms": int(round(now * 1000)),
            "dt_ms": dt_ms,
            "op": op,
            "index": index,
            "char": char if op in ("insert", "overwrite") else "",
            "hemingway": self.hemingway_mode,
            "prev_hash": self.prev_hash,
        }
        event["hash"] = self._compute_hash(event)
        self.prev_hash = event["hash"]

        os.makedirs(os.path.dirname(os.path.abspath(self.project_path)), exist_ok=True)
        with open(self.project_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")

        self._update_status()

    def _on_keypress(self, event: tk.Event):
        if self._suppress_next_key:
            self._suppress_next_key = False
            return "break"

        if event.state & 0x4:  # Control key
            key = event.keysym.lower()
            if key in ("c", "v", "x"):
                return self._block_action()
            if key == "h" and self.hemingway_mode:
                return self._block_backspace_hemingway()
            if key == "a":
                if self.hemingway_mode:
                    self._snap_to_end()
                    return "break"
                return None
            return

        if event.state & 0x8:  # Alt key
            return

        if self.hemingway_mode:
            if event.keysym in (
                "Left",
                "Right",
                "Up",
                "Down",
                "Home",
                "End",
                "Prior",
                "Next",
                "Delete",
                "BackSpace",
            ):
                self._snap_to_end()
                if event.keysym == "BackSpace":
                    return self._block_action()
                return "break"

            self._snap_to_end()

            if event.keysym == "Return":
                idx = self._doc_length()
                self.text.insert("end-1c", "\n")
                self._snap_to_end()
                self._apply_alignment()
                self._schedule_bookmark_refresh()
                self._record_event("insert", index=idx, char="\n")
                return "break"

            if event.char and event.char.isprintable():
                idx = self._doc_length()
                self.text.insert("end-1c", event.char)
                self._snap_to_end()
                self._apply_alignment()
                self._schedule_bookmark_refresh()
                self._record_event("insert", index=idx, char=event.char)
                return "break"

            return

        idx = self._cursor_index()
        if event.keysym == "BackSpace":
            self._record_event("backspace", index=max(0, idx - 1), char="")
        elif event.keysym == "Delete":
            self._record_event("delete", index=idx, char="")
        elif event.keysym == "Return":
            self._record_event("insert", index=idx, char="\n")
        elif event.char and event.char.isprintable():
            self._record_event("insert", index=idx, char=event.char)
        self.root.after_idle(self._apply_alignment)
        self._schedule_bookmark_refresh()

    def _reset_state(self):
        self.prev_hash = "GENESIS"
        self.event_count = 0
        self.keystrokes = 0
        self.backspaces = 0
        self.overwrites = 0
        self.blocked_count = 0
        self.bookmarks.clear()
        self.bookmark_list.delete(0, tk.END)
        self._hover_index = None
        if hasattr(self, "bookmark_tooltip"):
            self.bookmark_tooltip.hide()
        now = time.time()
        self.start_ts = now
        self.last_ts = now
        self.text.delete("1.0", tk.END)

    def _load_project(self, path: str):
        self.project_path = os.path.abspath(path)
        self._reset_state()

        base_name = os.path.basename(self.project_path)
        self.root.title(f"Inktape — {base_name}")

        chain_ok = True
        buffer = []

        if os.path.exists(self.project_path):
            first_ts = None
            with open(self.project_path, "r", encoding="utf-8") as f:
                for line_num, raw_line in enumerate(f, start=1):
                    line = raw_line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        chain_ok = False
                        continue

                    stored_hash = rec.get("hash")
                    payload = {k: v for k, v in rec.items() if k != "hash"}
                    if (
                        payload.get("prev_hash") != self.prev_hash
                        or self._compute_hash(payload) != stored_hash
                    ):
                        chain_ok = False

                    self.prev_hash = stored_hash or "CORRUPT"
                    self.event_count = rec.get("seq", line_num)
                    ts_sec = rec.get("unix_ms", int(self.start_ts * 1000)) / 1000.0
                    if first_ts is None:
                        first_ts = ts_sec
                    self.last_ts = ts_sec

                    op = rec.get("op")
                    idx = rec.get("index", len(buffer))
                    idx = max(0, min(idx, len(buffer)))

                    if op == "insert":
                        self.keystrokes += 1
                        ch = rec.get("char", "")
                        buffer.insert(idx, ch)
                    elif op == "overwrite":
                        self.overwrites += 1
                        ch = rec.get("char", "")
                        if idx < len(buffer):
                            buffer[idx] = ch
                        else:
                            buffer.append(ch)
                    elif op == "backspace":
                        self.backspaces += 1
                        if buffer:
                            del buffer[idx]
                    elif op == "delete":
                        self.backspaces += 1
                        if idx < len(buffer):
                            del buffer[idx]
                    elif op == "action_blocked":
                        self.blocked_count += 1

            if first_ts is not None:
                self.start_ts = first_ts

        reconstructed_text = "".join(buffer)
        self.text.insert("1.0", reconstructed_text)
        self.text.mark_set(tk.INSERT, tk.END)
        self._apply_alignment()
        self._refresh_bookmarks()
        self.session_start_words = self._word_count()
        self._update_status(chain_ok=chain_ok)

        if not chain_ok:
            messagebox.showwarning(
                "Hash Chain Warning",
                "The .inkt log failed integrity verification. Some lines may have been altered.",
            )

    def new_project(self):
        start_dir = os.path.dirname(self.project_path) or os.getcwd()
        name = simpledialog.askstring("New Project", "Project name:", parent=self.root)
        if not name:
            return
        safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip()).strip("_") or "first_draft"
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Create Inktape Project",
            initialdir=start_dir,
            initialfile=f"{safe_name}.inkt",
            defaultextension=".inkt",
            filetypes=[("Inktape Project", "*.inkt"), ("All Files", "*.*")],
        )
        if not path:
            return
        if not path.lower().endswith(".inkt"):
            path = f"{path}.inkt"
        self._load_project(path)

    def open_project(self):
        start_dir = os.path.dirname(self.project_path) or os.getcwd()
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Open Inktape Project",
            initialdir=start_dir,
            filetypes=[
                ("Inktape Project", "*.inkt"),
                ("Legacy Inktape Log", "*.inkt.jsonl"),
                ("All Files", "*.*"),
            ],
        )
        if path:
            self._load_project(path)

    def set_targets(self):
        dlg = TargetsDialog(self.root, self.manuscript_target, self.daily_goal)
        self.root.wait_window(dlg)
        if dlg.result is not None:
            self.manuscript_target, self.daily_goal = dlg.result
            self._update_status()

    def toggle_hemingway(self):
        self.hemingway_mode = not self.hemingway_mode
        self.hemingway_btn.configure(
            text="Hemingway: ON" if self.hemingway_mode else "Hemingway: OFF"
        )
        if self.hemingway_mode:
            self._snap_to_end()
        self._update_status()

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self._apply_theme()

    def _word_count(self) -> int:
        content = self.text.get("1.0", tk.END).strip()
        return len(content.split()) if content else 0

    def _update_status(self, chain_ok: bool = True):
        words = self._word_count()
        session_delta = max(0, words - self.session_start_words)
        chain_label = "OK" if chain_ok else "BROKEN"

        self.status_var.set(
            f"Keys: {self.keystrokes} | Ovr: {self.overwrites} | Del: {self.backspaces} "
            f"| Blocked: {self.blocked_count} | Chain: {chain_label}"
        )

        book_target = max(1, self.manuscript_target)
        book_pct = (words / book_target) * 100.0
        self.book_bar["value"] = min(100.0, book_pct)
        self.book_var.set(f"Book: {words:,}/{book_target:,} ({book_pct:.1f}%)")

        session_target = max(1, self.daily_goal)
        session_pct = (session_delta / session_target) * 100.0
        self.session_bar["value"] = min(100.0, session_pct)
        self.session_var.set(f"Session: +{session_delta:,}/{session_target:,} ({session_pct:.1f}%)")

    def export_txt(self):
        raw_content = self.text.get("1.0", tk.END).rstrip()
        paragraphs = [
            re.sub(r"\s+", " ", p.strip())
            for p in re.split(r"\n\s*\n+", raw_content)
            if p.strip()
        ]
        wrapped_paragraphs = [
            textwrap.fill(p, width=78, break_long_words=False, break_on_hyphens=False)
            for p in paragraphs
        ]
        formatted = "\n\n".join(wrapped_paragraphs) + ("\n" if wrapped_paragraphs else "")

        base_no_ext = os.path.splitext(os.path.basename(self.project_path))[0]
        start_dir = os.path.dirname(self.project_path) or os.getcwd()

        out_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Formatted Draft (.txt)",
            initialdir=start_dir,
            initialfile=f"{base_no_ext}_draft.txt",
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt"), ("All Files", "*.*")],
        )
        if not out_path:
            return

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(formatted)

        messagebox.showinfo("Exported", f"Draft exported to:\n{out_path}")


def main():
    root = tk.Tk()
    root.geometry("960x700")
    root.withdraw()

    default_dir = os.getcwd()
    picker = ProjectPickerDialog(root, default_dir=default_dir)
    root.wait_window(picker)

    if not picker.selected_path:
        root.destroy()
        return

    root.deiconify()
    root.lift()
    root.focus_force()
    InktapeApp(root, project_path=picker.selected_path)
    root.mainloop()


if __name__ == "__main__":
    main()
