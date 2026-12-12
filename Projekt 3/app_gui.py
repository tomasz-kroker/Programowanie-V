import tkinter as tk
from tkinter import ttk, messagebox
from database.repository import NoteRepository

class NoteApp:

    def __init__(self, root: tk.Tk, repository: NoteRepository):
        self.root = root
        self.repository = repository
        self.current_note = None
        self.notes = []

        root.title("Inteligentny notatnik lokalny")
        root.geometry("900x550")
        root.minsize(650, 400)

        # Lewy panel
        left = ttk.Frame(root, padding=10)
        left.pack(side="left", fill="y")

        ttk.Label(left, text="Wyszukiwanie").pack(anchor="w")

        self.search_entry = ttk.Entry(left, width=30)
        self.search_entry.pack(fill="x", pady=5)

        ttk.Button(
            left, text="Szukaj", command=self.refresh_list
        ).pack(fill="x")

        ttk.Label(left, text="Lista notatek").pack(
            anchor="w", pady=5
        )

        self.note_list = tk.Listbox(left, width=30, exportselection=False)
        self.note_list.pack(fill="both", expand=True)

        ttk.Button(
            left, text="Otwórz", command=self.open_note
        ).pack(fill="x", pady=5)

        ttk.Button(
            left, text="Nowa notatka", command=self.new_note
        ).pack(fill="x")

        # Prawy panel
        right = ttk.Frame(root, padding=10)
        right.pack(side="right", fill="both", expand=True)

        ttk.Label(right, text="Tytuł").pack(anchor="w")

        self.title_entry = ttk.Entry(right)
        self.title_entry.pack(fill="x", pady=5)

        ttk.Label(right, text="Treść").pack(anchor="w")

        self.content_text = tk.Text(right, wrap="word")
        self.content_text.pack(fill="both", expand=True, pady=5)

        buttons = ttk.Frame(right)
        buttons.pack(fill="x", pady=5)

        ttk.Button(
            buttons, text="Zapisz", command=self.save_note
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Anuluj", command=self.cancel_edit
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Usuń", command=self.delete_note
        ).pack(side="left", padx=5)

        self.note_list.bind("<Double-1>", lambda event: self.open_note())
        self.search_entry.bind("<Return>", lambda event: self.refresh_list())
        root.protocol("WM_DELETE_WINDOW", self.close)

        self.refresh_list()

    def refresh_list(self):
        phrase = self.search_entry.get()
        self.notes = self.repository.search(phrase)

        self.note_list.delete(0, tk.END)

        for note in self.notes:
            self.note_list.insert(tk.END, note.title)

    def get_form(self):
        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", "end-1c").strip()
        return title, content

    def set_form(self, note=None):
        self.current_note = note

        self.title_entry.delete(0, tk.END)
        self.content_text.delete("1.0", tk.END)

        if note is not None:
            self.title_entry.insert(0, note.title)
            self.content_text.insert("1.0", note.content)

    def confirm_discard(self):
        title, content = self.get_form()

        if self.current_note is None:
            changed = bool(title or content)
        else:
            changed = (
                title != self.current_note.title
                or content != self.current_note.content
            )

        if changed:
            return messagebox.askyesno(
                "Niezapisane zmiany",
                "Czy odrzucić niezapisane zmiany?"
            )

        return True

    def new_note(self):
        if self.confirm_discard():
            self.set_form()
            self.note_list.selection_clear(0, tk.END)
            self.title_entry.focus()

    def open_note(self):
        selection = self.note_list.curselection()

        if not selection:
            return

        if not self.confirm_discard():
            return

        note_id = self.notes[selection[0]].id
        self.set_form(self.repository.get(note_id))

    def save_note(self):
        title, content = self.get_form()

        if not title or not content:
            messagebox.showwarning(
                "Błąd", "Tytuł i treść nie mogą być puste."
            )
            return

        if self.current_note is None:
            note_id = self.repository.add(title, content)
        else:
            note_id = self.current_note.id
            self.repository.update(note_id, title, content)

        self.set_form(self.repository.get(note_id))
        self.refresh_list()

        messagebox.showinfo("Informacja", "Notatka została zapisana.")

    def cancel_edit(self):
        if self.confirm_discard():
            self.set_form(self.current_note)

    def delete_note(self):
        if self.current_note is None:
            messagebox.showwarning(
                "Błąd", "Najpierw otwórz notatkę."
            )
            return

        confirmed = messagebox.askyesno(
            "Usuwanie",
            f"Czy usunąć notatkę '{self.current_note.title}'?"
        )

        if confirmed:
            self.repository.delete(self.current_note.id)
            self.set_form()
            self.refresh_list()

    def close(self):
        if self.confirm_discard():
            self.root.destroy()