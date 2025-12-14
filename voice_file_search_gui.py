import tkinter as tk
from tkinter import filedialog, messagebox
import speech_recognition as sr
import sounddevice as sd
from scipy.io.wavfile import write
import tempfile
import os

selected_folder = ""

# ---------- Record Audio ----------
def record_audio(duration=5, fs=16000):
    status_label.config(text="🎙 Listening...")
    root.update()

    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    write(temp_file.name, fs, recording)
    return temp_file.name

# ---------- Select Folder ----------
def select_folder():
    global selected_folder
    selected_folder = filedialog.askdirectory()
    folder_label.config(
        text=selected_folder if selected_folder else "No folder selected"
    )

# ---------- Search Files (COMMON) ----------
def search_files(keyword):
    if not selected_folder:
        messagebox.showwarning("Folder Required", "Please select a folder first!")
        return

    result_list.delete(0, tk.END)
    found = False

    for root_dir, dirs, files in os.walk(selected_folder):
        for file in files:
            if keyword.lower() in file.lower():
                result_list.insert(tk.END, os.path.join(root_dir, file))
                found = True

    status_label.config(
        text="✅ Search Completed" if found else "❌ No file found"
    )

# ---------- Voice Search ----------
def start_voice_search():
    try:
        audio_file = record_audio()
        r = sr.Recognizer()

        with sr.AudioFile(audio_file) as source:
            audio = r.record(source)

        keyword = r.recognize_google(audio)
        spoken_text.set(keyword)

        status_label.config(text="🔍 Searching (Voice)...")
        search_files(keyword)

        os.remove(audio_file)

    except sr.UnknownValueError:
        status_label.config(text="❌ Voice not recognized")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ---------- Text Search ----------
def start_text_search():
    keyword = spoken_text.get().strip()
    if not keyword:
        messagebox.showwarning("Input Required", "Please type something to search!")
        return

    status_label.config(text="🔍 Searching (Text)...")
    search_files(keyword)


# ================= GUI =================

root = tk.Tk()
root.title("Voice & Text File Search")
root.geometry("740x560")
root.configure(bg="#0f172a")
root.resizable(False, False)

# ---------- Main Card ----------
card = tk.Frame(root, bg="#1e293b")
card.place(relx=0.5, rely=0.5, anchor="center", width=700, height=520)

# ---------- Header ----------
tk.Label(
    card,
    text="🎤⌨️ Voice & Text File Search System",
    font=("Segoe UI", 18, "bold"),
    bg="#1e293b",
    fg="#f8fafc"
).pack(pady=15)

# ---------- Folder ----------
tk.Button(
    card,
    text="📁 Select Folder",
    command=select_folder,
    bg="#2563eb",
    fg="white",
    font=("Segoe UI", 11),
    padx=15,
    pady=5
).pack()

folder_label = tk.Label(
    card,
    text="No folder selected",
    bg="#1e293b",
    fg="#cbd5f5",
    wraplength=650
)
folder_label.pack(pady=5)

# ---------- Search Input ----------
spoken_text = tk.StringVar()
tk.Entry(
    card,
    textvariable=spoken_text,
    font=("Segoe UI", 11),
    width=55,
    justify="center"
).pack(pady=10)

# ---------- Buttons ----------
btn_frame = tk.Frame(card, bg="#1e293b")
btn_frame.pack()

tk.Button(
    btn_frame,
    text="🎙 Voice Search",
    command=start_voice_search,
    bg="#22c55e",
    fg="black",
    font=("Segoe UI", 11, "bold"),
    padx=20,
    pady=8
).grid(row=0, column=0, padx=10)

tk.Button(
    btn_frame,
    text="⌨️ Text Search",
    command=start_text_search,
    bg="#facc15",
    fg="black",
    font=("Segoe UI", 11, "bold"),
    padx=20,
    pady=8
).grid(row=0, column=1, padx=10)

# ---------- Results ----------
result_frame = tk.Frame(card, bg="#1e293b")
result_frame.pack(pady=15)

scrollbar = tk.Scrollbar(result_frame)
scrollbar.pack(side="right", fill="y")

result_list = tk.Listbox(
    result_frame,
    width=90,
    height=11,
    yscrollcommand=scrollbar.set,
    bg="#020617",
    fg="#e5e7eb",
    font=("Consolas", 10),
    selectbackground="#2563eb"
)
result_list.pack()

scrollbar.config(command=result_list.yview)

# ---------- Status ----------
status_label = tk.Label(
    card,
    text="Idle",
    bg="#020617",
    fg="#94a3b8",
    font=("Segoe UI", 10),
    anchor="w",
    padx=10
)
status_label.pack(fill="x", side="bottom")

root.mainloop()
