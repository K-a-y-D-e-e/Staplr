import os
import queue
import threading
import customtkinter as ctk
from tkinter import filedialog
from staplr import EXIT_MESSAGE, is_eda_query, process_staplr_query, start_reminder_thread  # Handles user queries
from file_handler import process_file  # Extracts file content
from logger import setup_logger
from text_to_speech import speak_text, stop_speaking  # Reads text aloud

# Set UI Theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

MAX_PREVIEW_CHARS = 5000  # Keeps big attachments from flooding the window

class StaplrUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.last_file_content = None  # Store last attached file content
        self.file_path = None  # Store file path for reference
        self.messages = queue.Queue()  # Text from background threads, shown by the UI thread
        self.busy = False

        self.title("Staplr Assistant")
        self.geometry("760x520")
        self.minsize(620, 400)

        # Input Field
        self.input_box = ctk.CTkEntry(self, placeholder_text="Ask Staplr...")
        self.input_box.pack(pady=10, fill="x", padx=20)
        self.input_box.bind("<Return>", lambda event: self.process_input())  # Bind Enter key

        # Output Display (fixed-width font so EDA tables line up)
        self.output_box = ctk.CTkTextbox(self, height=200, wrap="word", font=("Consolas", 13))
        self.output_box.pack(pady=10, fill="both", expand=True, padx=20)

        # Button Frame
        self.button_frame = ctk.CTkFrame(self)
        self.button_frame.pack(pady=10, fill="x", padx=20)

        # Buttons share the width equally so none is pushed off the window
        self.submit_btn = self.add_button(0, "Send", self.process_input)
        self.attach_btn = self.add_button(1, "Attach File", self.attach_file)
        self.read_btn = self.add_button(2, "Read Aloud", self.read_aloud)
        self.stop_btn = self.add_button(3, "Stop", stop_speaking)
        self.clear_btn = self.add_button(4, "Clear", self.clear_output)
        self.help_btn = self.add_button(5, "Help", self.show_help)

        # File Label
        self.file_label = ctk.CTkLabel(self, text="No file selected", text_color="lightgray")
        self.file_label.pack(pady=5)

        start_reminder_thread(on_reminder=lambda message: self.messages.put(("reminder", message)))
        self.poll_messages()

    def add_button(self, column, text, command):
        button = ctk.CTkButton(self.button_frame, text=text, command=command, width=80)
        button.grid(row=0, column=column, padx=5, pady=5, sticky="ew")
        self.button_frame.grid_columnconfigure(column, weight=1, uniform="buttons")
        return button

    def poll_messages(self):
        """Shows results from background threads (Tkinter may only be used from this thread)."""
        while not self.messages.empty():
            kind, text = self.messages.get()
            if kind == "reminder":
                self.display_output(f"⏰ {text}\n")
            else:
                self.display_output(f"Staplr: {text}\n")
                self.set_busy(False)
                if text == EXIT_MESSAGE:
                    self.destroy()
                    return
        self.after(100, self.poll_messages)

    def set_busy(self, busy):
        self.busy = busy
        self.submit_btn.configure(state="disabled" if busy else "normal", text="Thinking..." if busy else "Send")

    def attach_file(self):
        """Opens file dialog to select a Word or CSV file and stores the content."""
        file_path = filedialog.askopenfilename(
            parent=self,
            filetypes=[("Word and CSV files", "*.docx *.csv"), ("Word Documents", "*.docx"), ("CSV Files", "*.csv")],
        )
        if file_path:
            self.load_file(file_path)

    def load_file(self, file_path):
        content = process_file(file_path)
        if content.startswith("⚠️"):  # Couldn't be read; keep the previous attachment
            self.display_output(f"{content}\n")
            return

        file_name = os.path.basename(file_path)
        self.file_path = file_path
        self.last_file_content = content
        self.file_label.configure(text=f"Selected: {file_name}")
        preview = content
        if len(content) > MAX_PREVIEW_CHARS:
            preview = content[:MAX_PREVIEW_CHARS] + "\n... (preview shortened)"
        self.display_output(f"📂 File Attached: {file_name}\n\n{preview}\n")

    def start_reading(self):
        """Starts reading the attached file and returns the message to show."""
        if not self.last_file_content:
            return "⚠️ No file attached. Please attach a file first."
        stop_speaking()  # Pressing it twice restarts instead of reading twice
        speak_text(self.last_file_content)
        return "📖 Reading the attached file..."

    def read_aloud(self):
        """Uses TTS to read the attached file out loud."""
        self.display_output(self.start_reading())

    def choose_csv(self):
        """Uses the attached CSV if there is one, otherwise asks for a file."""
        if self.file_path and self.file_path.lower().endswith(".csv"):
            return self.file_path
        return filedialog.askopenfilename(parent=self, filetypes=[("CSV Files", "*.csv")])

    def process_input(self):
        """Handles user queries."""
        user_input = self.input_box.get().strip()
        if not user_input or self.busy:
            return

        self.input_box.delete(0, "end")
        self.display_output(f"You: {user_input}")

        if user_input.lower() in ["read this file", "read this file for me", "read it aloud"]:
            self.display_output(f"Staplr: {self.start_reading()}\n")
            return

        csv_path = None
        if is_eda_query(user_input):
            csv_path = self.choose_csv()
            if not csv_path:
                self.display_output("Staplr: ⚠️ No file selected.\n")
                return

        # Run in the background so the window never freezes
        self.set_busy(True)
        threading.Thread(target=self.answer, args=(user_input, csv_path), daemon=True).start()

    def answer(self, user_input, csv_path):
        self.messages.put(("answer", process_staplr_query(user_input, csv_path)))

    def clear_output(self):
        """Clears the output display."""
        self.output_box.delete("1.0", "end")

    def display_output(self, text):
        """Utility function to insert text into the output box."""
        self.output_box.insert("end", text + "\n")
        self.output_box.see("end")  # Auto-scroll to the latest entry

    def show_help(self):
        """Displays the available features and how to use them."""
        help_text = (
            "📌 Staplr Features and what to type:\n"
            "- 🔊 Read a document: attach a .docx or .csv, then 'Read this file'. Stop ends it after the current sentence.\n"
            "- 🎤 Speak text: 'Speak <text>' or 'Repeat after me <text>'\n"
            "- ⏰ Reminder: 'Remind me of <event> at <HH:MM>' (5:30 pm works too; keep Staplr open)\n"
            "- 📅 Event: 'Add event <description> at <HH:MM>'\n"
            "- ✉️ Email template: 'Write a leave request email'\n"
            "- ✍️ Finish a phrase: 'Complete please find attached'\n"
            "- 📊 Analyse a CSV: 'Perform EDA on this file'\n"
            "- 💬 Anything else is answered by the AI (needs Ollama running)\n"
        )
        self.display_output(help_text)

# Run UI
if __name__ == "__main__":
    setup_logger()
    app = StaplrUI()
    app.mainloop()
