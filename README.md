Virtual DJ Remix Creator & MixMaster AI

Project Overview
This project consists of two main components for music remix and mix creation using AI-assisted suggestions:

1. Virtual DJ Remix Creator: A desktop GUI application built with Tkinter that allows users to select two audio tracks and create a remix based on mood and genre suggestions from an AI model (Gemini). The remix supports various techniques like crossfade, mashup, chop, and layering with beat matching.

2. MixMaster AI: A command-line tool to generate custom music mixes based on user inputs such as genre, mood, energy level, and duration. It uses either Spotify API or Gemini API to fetch song recommendations and creates a smooth transition mix.

Features

Virtual DJ Remix Creator
- User-friendly GUI for selecting audio files and directories
- AI-generated remix style suggestions based on mood and genre
- Supports remix techniques including crossfade, mashup, chop, and layering
- In-memory audio processing with librosa and pydub
- Save remix as an MP3 file

MixMaster AI
- Command-line interaction for mix customization
- Supports Spotify and Gemini APIs for song recommendations
- Energy and mood-based song selection
- Automatic BPM sorting for smooth transitions
- Export mix playlist as a text file

Installation

1. Clone the repository:
   ```bash
   git clone <repository_url>
   cd <repository_folder>
   ```

2. Install dependencies:
   ```bash
   pip install tkinter librosa pydub numpy google-generativeai spotipy requests
   ```

3. Configure your API keys:
   - For Gemini API: Set your API key inside `dj.py`
   - For Spotify API: Enter your credentials in `dj_assistant.py`

Usage

Virtual DJ Remix Creator (GUI)
```bash
python dj.py
```
- Select an audio directory containing songs (MP3 or WAV).
- Select exactly 2 songs to remix.
- Choose mood and genre from dropdowns.
- Click "Create Remix" to generate the remix.
- Click "Save Remix" to save the output MP3 file.

MixMaster AI (CLI)
```bash
python dj_assistant.py
```
- Choose source (Spotify or Gemini).
- Enter genre, mood, energy level, and duration.
- Optionally provide specific songs (comma-separated).
- View the generated mix and check the exported text file in the `output` folder.

Requirements
- Python 3.7 or higher
- Dependencies:
  - tkinter
  - librosa
  - pydub
  - numpy
  - google-generativeai
  - spotipy
  - requests

## Notes
- Ensure you have valid API keys for Gemini and Spotify for full functionality.
- The remix creation depends on tempo matching; if tempos differ, the code adjusts accordingly.
- The mix uses song BPM sorting to create smooth transitions.

## License
This project is open source and available under the MIT License.
