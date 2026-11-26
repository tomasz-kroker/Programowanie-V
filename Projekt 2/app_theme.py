from tkinter import ttk

BG = "#F1F5F9"
NAVY = "#15283F"
TEAL = "#0F766E"
TEAL_HOVER = "#115E59"
WHITE = "#FFFFFF"
TEXT = "#243449"
MUTED = "#64748B"


def apply_theme(root):
    root.configure(bg=BG)

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "TFrame",
        background=BG
    )

    style.configure(
        "TLabel",
        background=BG,
        foreground=TEXT,
        font=("Segoe UI", 10)
    )

    style.configure(
        "Header.TFrame",
        background=NAVY
    )

    style.configure(
        "HeaderTitle.TLabel",
        background=NAVY,
        foreground=WHITE,
        font=("Segoe UI", 21, "bold")
    )

    style.configure(
        "HeaderSubtitle.TLabel",
        background=NAVY,
        foreground="#AFC6D8",
        font=("Segoe UI", 10)
    )

    style.configure(
        "TButton",
        background="#E2E8F0",
        foreground=TEXT,
        font=("Segoe UI", 10),
        padding=(12, 8),
        borderwidth=0
    )

    style.map(
        "TButton",
        background=[
            ("active", "#CBD5E1"),
            ("pressed", "#B8C6D5")
        ]
    )

    style.configure(
        "Accent.TButton",
        background=TEAL,
        foreground=WHITE,
        font=("Segoe UI", 10, "bold"),
        padding=(14, 8),
        borderwidth=0
    )

    style.map(
        "Accent.TButton",
        background=[
            ("disabled", "#A9C6C1"),
            ("pressed", TEAL_HOVER),
            ("active", TEAL_HOVER)
        ],
        foreground=[
            ("disabled", "#F5F5F5"),
            ("active", WHITE)
        ]
    )

    style.configure(
        "Info.TLabel",
        background="#DDF3EF",
        foreground=TEAL_HOVER,
        font=("Segoe UI", 10, "bold")
    )

    style.configure(
        "TNotebook",
        background=BG,
        borderwidth=0
    )

    style.configure(
        "TNotebook.Tab",
        background="#DBE5EF",
        foreground=TEXT,
        padding=(18, 11),
        font=("Segoe UI", 10)
    )

    style.map(
        "TNotebook.Tab",
        background=[
            ("selected", WHITE),
            ("active", "#C8EAE4")
        ],
        foreground=[
            ("selected", TEAL)
        ]
    )

    style.configure(
        "Treeview",
        background=WHITE,
        fieldbackground=WHITE,
        foreground=TEXT,
        font=("Segoe UI", 10),
        rowheight=29,
        borderwidth=0
    )

    style.configure(
        "Treeview.Heading",
        background="#DCE7F0",
        foreground=NAVY,
        font=("Segoe UI", 10, "bold"),
        padding=(8, 9)
    )

    style.map(
        "Treeview",
        background=[
            ("selected", "#BCE7DF")
        ],
        foreground=[
            ("selected", NAVY)
        ]
    )

    style.configure(
        "TLabelframe",
        background=BG,
        bordercolor="#CBD5E1"
    )

    style.configure(
        "TLabelframe.Label",
        background=BG,
        foreground=NAVY,
        font=("Segoe UI", 11, "bold")
    )

    style.configure(
        "TCombobox",
        padding=6,
        fieldbackground=WHITE,
        foreground=TEXT
    )

    style.map(
        "TCombobox",
        fieldbackground=[
            ("readonly", WHITE)
        ],
        foreground=[
            ("readonly", TEXT)
        ]
    )

    style.configure(
        "TEntry",
        padding=6,
        fieldbackground=WHITE
    )

    style.configure(
        "Footer.TLabel",
        background=NAVY,
        foreground=WHITE,
        font=("Segoe UI", 9)
    )