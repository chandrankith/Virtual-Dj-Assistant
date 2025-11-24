import tkinter as tk
from tkinter import messagebox, filedialog, Listbox, Scrollbar
import os
import librosa
from pydub import AudioSegment
from io import BytesIO
import numpy as np
import google.generativeai as genai

# Configure Gemini API with your provided key
GEMINI_API_KEY = "AIzaSyATzMAx-rfN7TOdPA8NcYKWGw3C-NFp250"
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel('gemini-1.5-flash')

# Expanded mood and genre options
MOODS = [
    "happy", "sad", "romantic", "energetic", "calm", "mysterious", "nostalgic", "dreamy"
]

GENRES = [
    "pop", "ballad", "rock", "jazz", "electronic", "hip-hop", "classical", "folk"
]

# Fetch remix suggestion from Gemini API
def get_remix_suggestion(mood, genre):
    prompt = f"Suggest a creative remix style for a {mood} {genre} song. Include a specific technique (e.g., crossfade, mashup, chop, layer) and a target BPM to enhance its beauty."
    try:
        response = gemini_model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Gemini API error: {e}")
        return "Crossfade at 120 BPM"  # Fallback suggestion

# Load selected audio files into memory as streams
def load_selected_audio_streams(directory, selected_files):
    if len(selected_files) != 2:
        print("Exactly 2 songs must be selected")
        silent_stream = BytesIO(AudioSegment.silent(duration=30000).export(format="mp3").read())
        return [silent_stream] * 2

    streams = []
    for file in selected_files:
        file_path = os.path.join(directory, file)
        try:
            with open(file_path, 'rb') as f:
                streams.append(BytesIO(f.read()))
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            streams.append(BytesIO(AudioSegment.silent(duration=30000).export(format="mp3").read()))

    return streams[:2]

# Analyze audio from an in-memory stream
def analyze_audio(audio_stream):
    try:
        audio = AudioSegment.from_file(audio_stream, format="mp3")
        audio_stream.seek(0)
        y, sr = librosa.load(audio_stream, sr=None)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        return tempo, beat_frames, audio
    except Exception as e:
        print(f"Audio analysis error: {e}")
        return 120, [], AudioSegment.silent(duration=30000)  # Fallback

# Create a remix in memory with expanded techniques
def create_remix(stream1, stream2, style="crossfade"):
    track1 = analyze_audio(stream1)[2]
    track2 = analyze_audio(stream2)[2]

    tempo1 = analyze_audio(BytesIO(track1.export(format="mp3").read()))[0]
    tempo2 = analyze_audio(BytesIO(track2.export(format="mp3").read()))[0]

    if tempo1 != tempo2:
        track2 = track2._spawn(track2.raw_data, overrides={"frame_rate": int(track2.frame_rate * tempo1 / tempo2)})

    if "crossfade" in style.lower():
        remix = track1[:30000].fade_out(5000) + track2[:30000].fade_in(5000)
    elif "mashup" in style.lower():
        remix = track1[:30000].overlay(track2[:30000])
    elif "chop" in style.lower():
        remix = track1[:10000] + track2[10000:20000] + track1[20000:30000]
    elif "layer" in style.lower():
        remix = track1[:30000].overlay(track2[:30000].apply_gain(-10))
    else:
        remix = track1[:15000] + track2[:15000]

    remix_stream = BytesIO()
    remix.export(remix_stream, format="mp3")
    remix_stream.seek(0)
    return remix_stream

# GUI for Virtual DJ Assistant
class VirtualDJAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("Virtual DJ Assistant (Local Songs + Gemini)")
        self.root.geometry("500x600")
        self.root.configure(bg="#1a1a1a")

        tk.Label(root, text="Virtual DJ Remix Creator", font=("Arial", 16, "bold"), fg="#ffcc00", bg="#1a1a1a").pack(pady=10)
        
        # Directory selection
        tk.Label(root, text="Select Audio Directory:", fg="white", bg="#1a1a1a").pack()
        self.directory_var = tk.StringVar(value=os.getcwd())
        tk.Entry(root, textvariable=self.directory_var, width=40, bg="#333333", fg="white").pack(pady=5)
        tk.Button(root, text="Browse", command=self.browse_directory, font=("Arial", 10), bg="#4444ff", fg="white").pack(pady=5)

        # Song selection listbox
        tk.Label(root, text="Select 2 Songs:", fg="white", bg="#1a1a1a").pack(pady=5)
        self.song_listbox = Listbox(root, selectmode="multiple", height=10, width=50, bg="#333333", fg="white")
        self.song_listbox.pack(pady=5)
        scrollbar = Scrollbar(root, orient="vertical")
        scrollbar.config(command=self.song_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.song_listbox.config(yscrollcommand=scrollbar.set)

        # Mood selection
        tk.Label(root, text="Mood:", fg="white", bg="#1a1a1a").pack()
        self.mood_var = tk.StringVar(value="happy")
        tk.OptionMenu(root, self.mood_var, *MOODS).pack()

        # Genre selection
        tk.Label(root, text="Genre:", fg="white", bg="#1a1a1a").pack()
        self.genre_var = tk.StringVar(value="pop")
        tk.OptionMenu(root, self.genre_var, *GENRES).pack()

        # Buttons
        tk.Button(root, text="Create Remix", command=self.generate_remix, font=("Arial", 12), bg="#ff4444", fg="white").pack(pady=20)
        tk.Button(root, text="Save Remix", command=self.save_remix, font=("Arial", 12), bg="#4444ff", fg="white").pack(pady=10)

        self.status_label = tk.Label(root, text="Ready to remix... Select a directory to load songs.", fg="#cccccc", bg="#1a1a1a")
        self.status_label.pack(pady=10)

    def browse_directory(self):
        directory = filedialog.askdirectory(initialdir=self.directory_var.get(), title="Select Audio Directory")
        if directory:
            self.directory_var.set(directory)
            self.update_song_list(directory)

    def update_song_list(self, directory):
        self.song_listbox.delete(0, tk.END)
        files = [f for f in os.listdir(directory) if f.endswith(('.mp3', '.wav'))]
        if not files:
            self.status_label.config(text="No audio files found in directory")
            return
        for file in files:
            self.song_listbox.insert(tk.END, file)
        self.status_label.config(text="Songs loaded. Select 2 songs to remix.")

    def generate_remix(self):
        directory = self.directory_var.get()
        mood = self.mood_var.get()
        genre = self.genre_var.get()
        selected_indices = self.song_listbox.curselection()
        selected_files = [self.song_listbox.get(i) for i in selected_indices]

        if not os.path.isdir(directory):
            messagebox.showerror("Error", "Invalid directory selected!")
            return
        if len(selected_files) != 2:
            messagebox.showerror("Error", "Please select exactly 2 songs!")
            return

        self.status_label.config(text="Getting remix suggestion from Gemini...")
        suggestion = get_remix_suggestion(mood, genre)
        print(f"Gemini Suggestion: {suggestion}")

        self.status_label.config(text="Loading selected audio files...")
        streams = load_selected_audio_streams(directory, selected_files)

        self.status_label.config(text="Generating remix in memory...")
        try:
            self.remix_stream = create_remix(streams[0], streams[1], style=suggestion)
            self.status_label.config(text=f"Remix generated with: {suggestion}")
            messagebox.showinfo("Success", "Remix created in memory. Click 'Save Remix' to download.")
        except Exception as e:
            self.status_label.config(text="Error occurred")
            messagebox.showerror("Error", f"Failed to create remix: {str(e)}")

    def save_remix(self):
        if not hasattr(self, "remix_stream"):
            messagebox.showerror("Error", "Generate a remix first!")
            return
        
        base_name = "remix_output"
        extension = ".mp3"
        counter = 1
        while True:
            filename = f"{base_name}{counter}{extension}"
            if not os.path.exists(filename):
                break
            counter += 1
        
        with open(filename, "wb") as f:
            f.write(self.remix_stream.read())
        self.status_label.config(text=f"Remix saved as {filename}")
        messagebox.showinfo("Success", f"Remix saved as {filename}")

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = VirtualDJAssistant(root)
    root.mainloop()