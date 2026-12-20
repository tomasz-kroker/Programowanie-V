import queue
import threading
import tkinter as tk
from datetime import datetime, timezone
from tkinter import messagebox, ttk
from database.repository import NoteRepository
from services.llm_service import LocalNoteAssistant, format_tags

class NoteApp:
    operations = {
        "Streszczenie": "summary",
        "Tagi": "tags",
        "Najważniejsze informacje": "key_points"
    }

    def __init__(self, root: tk.Tk, repository: NoteRepository, assistant: LocalNoteAssistant):
        self.root = root
        self.repository = repository
        self.assistant = assistant
        self.current_note = None
        self.ai_queue = queue.Queue()
        self.ai_busy = False
        self.ai_data = None

        root.title("Inteligentny notatnik lokalny")
        root.geometry("1000x700")
        root.minsize(750, 600)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.build_list()
        self.build_editor()
        self.refresh_list()

    def build_list(self):
        left = ttk.Frame(self.root, padding=10)
        left.pack(side="left", fill="y")
        ttk.Label(left, text="Wyszukiwanie").pack(anchor="w")
        self.search_entry = ttk.Entry(left, width=30)
        self.search_entry.pack(fill="x", pady=5)
        self.search_entry.bind("<Return>", self.refresh_list)
        ttk.Button(left, text="Szukaj", command=self.refresh_list).pack(fill="x")

        ttk.Label(left, text="Lista notatek").pack(anchor="w", pady=5)
        self.note_list = tk.Listbox(left, width=30, exportselection=False)
        self.note_list.pack(fill="both", expand=True)
        self.note_list.bind("<Double-1>", self.open_note)
        ttk.Button(left, text="Otwórz", command=self.open_note).pack(fill="x", pady=5)
        ttk.Button(left, text="Nowa notatka", command=self.new_note).pack(fill="x")

    def build_editor(self):
        right = ttk.Frame(self.root, padding=10)
        right.pack(side="right", fill="both", expand=True)
        ttk.Label(right, text="Tytuł").pack(anchor="w")
        self.title_entry = ttk.Entry(right)
        self.title_entry.pack(fill="x", pady=5)
        ttk.Label(right, text="Treść").pack(anchor="w")
        self.content_text = tk.Text(right, wrap="word", height=10)
        self.content_text.pack(fill="both", expand=True, pady=5)

        buttons = ttk.Frame(right)
        buttons.pack(fill="x", pady=5)
        actions = [("Zapisz", self.save_note), ("Anuluj", self.cancel_edit), ("Usuń", self.delete_note)]
        for label, action in actions:
            ttk.Button(buttons, text=label, command=action).pack(side="left", padx=5)
        self.build_ai_panel(right)

    def build_ai_panel(self, parent):
        panel = ttk.LabelFrame(parent, text="Asystent AI", padding=10)
        panel.pack(fill="x", pady=10)
        self.ai_type = ttk.Combobox(panel, values=list(self.operations), state="readonly", width=28)
        self.ai_type.current(0)
        self.ai_type.pack(anchor="w", pady=5)
        self.ai_type.bind("<<ComboboxSelected>>", self.load_ai_result)
        self.generate_button = ttk.Button(panel, text="Generuj", command=self.generate_ai)
        self.generate_button.pack(anchor="w", pady=5)

        ttk.Label(panel, text="Wynik wygenerowany automatycznie (edytowalny)").pack(anchor="w")
        self.ai_text = tk.Text(panel, height=6, wrap="word")
        self.ai_text.pack(fill="x", pady=5)
        self.ai_info = ttk.Label(panel, text="")
        self.ai_info.pack(anchor="w")
        self.ai_save_button = ttk.Button(panel, text="Zapisz wynik AI", command=self.save_ai_result)
        self.ai_save_button.pack(anchor="w", pady=5)
        self.ai_status = ttk.Label(panel, text="Gotowy")
        self.ai_status.pack(anchor="w")

    def refresh_list(self, event=None):
        self.notes = self.repository.search(self.search_entry.get())
        self.note_list.delete(0, tk.END)
        for note in self.notes:
            self.note_list.insert(tk.END, note.title)

    def get_form(self):
        return self.title_entry.get().strip(), self.content_text.get("1.0", "end-1c").strip()

    def set_form(self, note=None):
        self.current_note = note
        self.title_entry.delete(0, tk.END)
        self.content_text.delete("1.0", tk.END)
        if note:
            self.title_entry.insert(0, note.title)
            self.content_text.insert("1.0", note.content)
        self.load_ai_result()

    def has_changes(self):
        note = self.current_note
        saved = (note.title, note.content) if note else ("", "")
        return self.get_form() != saved

    def confirm_discard(self):
        return not self.has_changes() or messagebox.askyesno(
            "Niezapisane zmiany", "Czy odrzucić niezapisane zmiany?"
        )

    def new_note(self):
        if self.confirm_discard():
            self.set_form()
            self.note_list.selection_clear(0, tk.END)
            self.title_entry.focus()

    def open_note(self, event=None):
        selection = self.note_list.curselection()
        if selection and self.confirm_discard():
            note_id = self.notes[selection[0]].id
            self.set_form(self.repository.get(note_id))

    def save_note(self):
        title, content = self.get_form()
        if not title or not content:
            messagebox.showwarning("Błąd", "Tytuł i treść nie mogą być puste.")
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
        note = self.current_note
        if note is None:
            messagebox.showwarning("Błąd", "Najpierw otwórz notatkę.")
        elif messagebox.askyesno("Usuwanie", f"Czy usunąć notatkę '{note.title}'?"):
            self.repository.delete(note.id)
            self.set_form()
            self.refresh_list()

    def close(self):
        if self.confirm_discard():
            self.root.destroy()

    def get_operation(self):
        return self.operations[self.ai_type.get()]

    def display_ai_result(self, data):
        self.ai_data = data
        self.ai_text.delete("1.0", tk.END)
        self.ai_info.config(text="")
        if data:
            self.ai_text.insert("1.0", data["result"])
            self.ai_info.config(text=f"Model: {data['model']} | Data UTC: {data['generated_at']}")

    def load_ai_result(self, event=None):
        data = None
        if self.current_note:
            data = self.repository.get_ai_result(self.current_note.id, self.get_operation())
        self.display_ai_result(data)

    def set_busy(self, busy: bool):
        self.ai_busy = busy
        state = "disabled" if busy else "normal"
        self.generate_button.config(state=state)
        self.ai_save_button.config(state=state)
        self.ai_type.config(state="disabled" if busy else "readonly")
        self.ai_status.config(text="Przetwarzanie..." if busy else "Gotowy")

    def generate_ai(self):
        if self.ai_busy:
            return
        note = self.current_note
        if note is None:
            messagebox.showwarning("Błąd", "Najpierw zapisz lub otwórz notatkę.")
            return
        if self.has_changes():
            messagebox.showwarning("Błąd", "Najpierw zapisz zmiany w notatce.")
            return

        self.set_busy(True)
        threading.Thread(
            target=self.ai_worker, args=(note.content, self.get_operation()), daemon=True
        ).start()
        self.root.after(100, self.check_ai_result, note)

    def ai_worker(self, content, operation):
        try:
            result = self.assistant.generate(content, operation)
            data = {
                "result": result,
                "model": self.assistant.model,
                "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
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

        self.set_busy(False)
        if error is not None:
            messagebox.showerror("Błąd AI", error)
        elif self.current_note is not note or self.has_changes():
            self.ai_status.config(text="Wynik pominięty: zmieniono notatkę.")
        else:
            self.display_ai_result(data)

    def save_ai_result(self):
        if self.current_note is None or self.ai_data is None:
            messagebox.showwarning("Błąd", "Najpierw wygeneruj lub wczytaj wynik AI.")
            return
        if self.has_changes():
            messagebox.showwarning("Błąd", "Najpierw zapisz zmiany w notatce.")
            return

        result = self.ai_text.get("1.0", "end-1c").strip()
        operation = self.get_operation()
        if not result:
            messagebox.showwarning("Błąd", "Wynik AI jest pusty.")
            return
        if operation == "tags":
            try:
                result = format_tags(result.split(","))
            except ValueError:
                messagebox.showwarning("Błąd", "Podaj od 3 do 5 tagów oddzielonych przecinkami.")
                return

        self.repository.save_ai_result(
            self.current_note.id, operation, result,
            self.ai_data["model"], self.ai_data["generated_at"]
        )
        self.load_ai_result()
        messagebox.showinfo("Informacja", "Wynik AI został zapisany.")