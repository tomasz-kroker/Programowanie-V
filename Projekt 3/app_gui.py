import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
from datetime import datetime, timezone

from database.repository import NoteRepository
from services.llm_service import LocalNoteAssistant


class NoteApp:

    def __init__(
        self, root: tk.Tk, repository: NoteRepository,
        assistant: LocalNoteAssistant
    ):
        self.root = root
        self.repository = repository
        self.assistant = assistant
        self.current_note = None
        self.notes = []

        self.ai_queue = queue.Queue()
        self.ai_busy = False
        self.ai_data = None

        self.operations = {
            "Streszczenie": "summary",
            "Tagi": "tags",
            "Najważniejsze informacje": "key_points"
        }

        root.title("Inteligentny notatnik lokalny")
        root.geometry("1000x700")
        root.minsize(750, 600)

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

        self.content_text = tk.Text(right, wrap="word", height=10)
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

        # Panel AI
        ai_frame = ttk.LabelFrame(right, text="Asystent AI", padding=10)
        ai_frame.pack(fill="x", pady=10)

        self.ai_type = ttk.Combobox(
            ai_frame,
            values=list(self.operations.keys()),
            state="readonly",
            width=28
        )
        self.ai_type.current(0)
        self.ai_type.pack(anchor="w", pady=5)

        self.ai_type.bind(
            "<<ComboboxSelected>>", self.load_ai_result
        )

        self.generate_button = ttk.Button(
            ai_frame, text="Generuj", command=self.generate_ai
        )
        self.generate_button.pack(anchor="w", pady=5)

        ttk.Label(
            ai_frame, text="Wynik wygenerowany automatycznie (edytowalny)"
        ).pack(anchor="w")

        self.ai_text = tk.Text(ai_frame, height=6, wrap="word")
        self.ai_text.pack(fill="x", pady=5)

        self.ai_info = ttk.Label(ai_frame, text="")
        self.ai_info.pack(anchor="w")

        self.ai_save_button = ttk.Button(
            ai_frame, text="Zapisz wynik AI",
            command=self.save_ai_result
        )
        self.ai_save_button.pack(anchor="w", pady=5)

        self.ai_status = ttk.Label(ai_frame, text="Gotowy")
        self.ai_status.pack(anchor="w")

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

        self.load_ai_result()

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

    def get_operation(self):
        return self.operations[self.ai_type.get()]

    def display_ai_result(self, data):
        self.ai_data = data
        self.ai_text.delete("1.0", tk.END)
        self.ai_info.config(text="")

        if data is not None:
            self.ai_text.insert("1.0", data["result"])
            self.ai_info.config(
                text=f"Model: {data['model']} | Data UTC: {data['generated_at']}"
            )

    def load_ai_result(self, event=None):
        data = None

        if self.current_note is not None:
            data = self.repository.get_ai_result(
                self.current_note.id, self.get_operation()
            )

        self.display_ai_result(data)

    def generate_ai(self):
        if self.ai_busy:
            return

        if self.current_note is None:
            messagebox.showwarning(
                "Błąd", "Najpierw zapisz lub otwórz notatkę."
            )
            return

        title, content = self.get_form()
        note = self.current_note

        if title != note.title or content != note.content:
            messagebox.showwarning(
                "Błąd", "Najpierw zapisz zmiany w notatce."
            )
            return

        operation = self.get_operation()

        self.ai_busy = True
        self.generate_button.config(state="disabled")
        self.ai_save_button.config(state="disabled")
        self.ai_type.config(state="disabled")
        self.ai_status.config(text="Przetwarzanie...")

        threading.Thread(
            target=self.ai_worker,
            args=(content, operation),
            daemon=True
        ).start()

        self.root.after(100, self.check_ai_result, note)

    def ai_worker(self, content, operation):
        try:
            result = self.assistant.generate(content, operation)
            generated_at = datetime.now(timezone.utc).strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            data = {
                "result": result,
                "model": self.assistant.model,
                "generated_at": generated_at
            }

            self.ai_queue.put((data, None))

        except (RuntimeError, ValueError) as error:
            self.ai_queue.put((None, str(error)))

        except Exception:
            self.ai_queue.put((None, "Nieoczekiwany błąd AI."))

    def check_ai_result(self, note):
        try:
            data, error = self.ai_queue.get_nowait()

        except queue.Empty:
            self.root.after(100, self.check_ai_result, note)
            return

        self.ai_busy = False
        self.generate_button.config(state="normal")
        self.ai_save_button.config(state="normal")
        self.ai_type.config(state="readonly")
        self.ai_status.config(text="Gotowy")

        if error is not None:
            messagebox.showerror("Błąd AI", error)
            return

        if (
            self.current_note is not note
            or self.get_form() != (note.title, note.content)
        ):
            self.ai_status.config(
                text="Wynik pominięty: zmieniono notatkę."
            )
            return

        self.display_ai_result(data)

    def save_ai_result(self):
        if self.current_note is None or self.ai_data is None:
            messagebox.showwarning(
                "Błąd", "Najpierw wygeneruj lub wczytaj wynik AI."
            )
            return

        if self.get_form() != (
            self.current_note.title, self.current_note.content
        ):
            messagebox.showwarning(
                "Błąd", "Najpierw zapisz zmiany w notatce."
            )
            return

        result = self.ai_text.get("1.0", "end-1c").strip()
        operation = self.get_operation()

        if not result:
            messagebox.showwarning("Błąd", "Wynik AI jest pusty.")
            return

        if operation == "tags":
            tags = [tag.strip() for tag in result.split(",")]

            if not 3 <= len(tags) <= 5 or not all(tags):
                messagebox.showwarning(
                    "Błąd", "Podaj od 3 do 5 tagów oddzielonych przecinkami."
                )
                return

            result = ", ".join(tags)

        self.repository.save_ai_result(
            self.current_note.id,
            operation,
            result,
            self.ai_data["model"],
            self.ai_data["generated_at"]
        )

        self.load_ai_result()
        messagebox.showinfo("Informacja", "Wynik AI został zapisany.")

    def close(self):
        if self.confirm_discard():
            self.root.destroy()