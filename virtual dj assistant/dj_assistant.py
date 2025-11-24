# mixmaster_ai.py
import requests
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import os
from typing import List, Dict

class GeminiClient:
    def __init__(self):
        # Replace with your actual Gemini API key
        self.api_key = "AIzaSyAyaKX7BLBw-pVZaCjgLF1x5CVAqfzkQFo"
        self.endpoint = "https://api.gemini.com/v1/music/recommendations"  # Hypothetical endpoint

    def fetch_song_recommendations(self, genre: str, mood: str, energy: float, limit: int = 20) -> List[Dict]:
        """Fetch song recommendations from Gemini API (simulated)."""
        # Simulated API call (replace with real implementation)
        mock_response = {
            "songs": [
                {"title": "Titanium", "artist": "David Guetta", "bpm": 126, "duration_ms": 245000},
                {"title": "Levels", "artist": "Avicii", "bpm": 127, "duration_ms": 199800},
                {"title": "Clarity", "artist": "Zedd", "bpm": 128, "duration_ms": 270000},
                {"title": "Sweet Nothing", "artist": "Calvin Harris", "bpm": 128, "duration_ms": 213000}
            ]
        }
        return mock_response["songs"]

    def search_track(self, query: str) -> Dict:
        """Search for a specific track (simulated)."""
        mock_tracks = {
            "titanium": {"title": "Titanium", "artist": "David Guetta", "bpm": 126, "duration_ms": 245000},
            "levels": {"title": "Levels", "artist": "Avicii", "bpm": 127, "duration_ms": 199800}
        }
        return mock_tracks.get(query.lower(), {"title": query, "artist": "Unknown", "bpm": 120, "duration_ms": 180000})

class SpotifyClient:
    def __init__(self):
        # Replace with your Spotify credentials
        self.client_id = "690078c5f1e44d6ab6512cb0d2889b30"  # Get from Spotify Developer Dashboard
        self.client_secret = "0656d00d68cb4781943ac94d32881784"
        self.sp = self._authenticate()

    def _authenticate(self):
        """Authenticate with Spotify API."""
        credentials = SpotifyClientCredentials(
            client_id=self.client_id,
            client_secret=self.client_secret
        )
        return spotipy.Spotify(client_credentials_manager=credentials)

    def fetch_song_recommendations(self, genre: str, mood: str, energy: float, limit: int = 20) -> List[Dict]:
        """Fetch song recommendations from Spotify API."""
        valence = 0.8 if mood.lower() == "energetic" else 0.4  # Happiness level
        target_energy = energy / 10.0  # Convert 1-10 scale to 0.0-1.0

        results = self.sp.recommendations(
            seed_genres=[genre],
            limit=limit,
            target_valence=valence,
            target_energy=target_energy
        )
        tracks = []
        for track in results["tracks"]:
            features = self.sp.audio_features(track["id"])[0]
            tracks.append({
                "title": track["name"],
                "artist": track["artists"][0]["name"],
                "bpm": features["tempo"],
                "duration_ms": features["duration_ms"]
            })
        return tracks

    def search_track(self, query: str) -> Dict:
        """Search for a specific track on Spotify."""
        result = self.sp.search(q=query, type="track", limit=1)
        track = result["tracks"]["items"][0]
        features = self.sp.audio_features(track["id"])[0]
        return {
            "title": track["name"],
            "artist": track["artists"][0]["name"],
            "bpm": features["tempo"],
            "duration_ms": features["duration_ms"]
        }

class MixMasterAI:
    def __init__(self, source: str = "spotify"):
        self.source = source.lower()
        self.client = SpotifyClient() if self.source == "spotify" else GeminiClient()
        self.tracks = []

    def create_mix(self, genre: str, mood: str, energy: float, duration_minutes: float, specific_songs: List[str] = None) -> List[Dict]:
        """Create a custom mix based on user preferences."""
        total_duration_ms = duration_minutes * 60 * 1000
        current_duration_ms = 0

        # Add specific songs if provided
        if specific_songs:
            for song in specific_songs:
                track = self.client.search_track(song)
                self.tracks.append(track)
                current_duration_ms += track["duration_ms"]

        # Fetch additional recommendations
        remaining_duration = total_duration_ms - current_duration_ms
        limit = int(remaining_duration / (3 * 60 * 1000)) + 1  # Assume ~3 min per song
        recommended_tracks = self.client.fetch_song_recommendations(genre, mood, energy, limit)

        # Sort tracks by BPM for smooth transitions
        all_tracks = self.tracks + recommended_tracks
        sorted_tracks = sorted(all_tracks, key=lambda x: x["bpm"])

        # Build the mix
        mix_playlist = []
        for track in sorted_tracks:
            if current_duration_ms + track["duration_ms"] <= total_duration_ms:
                mix_playlist.append(track)
                current_duration_ms += track["duration_ms"]
            else:
                break

        self.tracks = mix_playlist
        return mix_playlist

    def export_mix(self, filename: str = "custom_mix.txt") -> str:
        """Export the mix as a text file."""
        if not os.path.exists("output"):
            os.makedirs("output")
        
        filepath = os.path.join("output", filename)
        with open(filepath, "w") as f:
            f.write(f"MixMaster AI - Custom Mix (Source: {self.source.capitalize()})\n")
            f.write("====================\n")
            for i, track in enumerate(self.tracks, 1):
                f.write(f"{i}. {track['title']} - {track['artist']}\n")
                f.write(f"   BPM: {track['bpm']:.1f}, Duration: {track['duration_ms']/1000:.1f}s\n")
                if i < len(self.tracks):
                    f.write("   Transition: Crossfade 5s\n")
            f.write("====================\n")
            f.write(f"Total Tracks: {len(self.tracks)}\n")
        
        return f"Mix exported to {filepath}!"

    def display_mix(self):
        """Display the generated mix in the console."""
        print(f"Generated Mix (Source: {self.source.capitalize()}):")
        for i, track in enumerate(self.tracks, 1):
            print(f"{i}. {track['title']} - {track['artist']} (BPM: {track['bpm']:.1f})")

def main():
    """Main function to run MixMaster AI."""
    print("Welcome to MixMaster AI!")
    source = input("Choose music source (Spotify or Gemini): ").strip().lower()
    if source not in ["spotify", "gemini"]:
        print("Invalid source! Defaulting to Spotify.")
        source = "spotify"
    
    dj = MixMasterAI(source=source)

    # Gather user input
    genre = input("Enter genre (e.g., Electronic, Hip-Hop): ").strip()
    mood = input("Enter mood (e.g., Energetic, Chill): ").strip()
    energy = float(input("Enter energy level (1-10): ").strip())
    duration = float(input("Enter mix duration (minutes): ").strip())
    specific_songs_input = input("Enter specific songs (comma-separated, optional): ").strip()
    specific_songs = [s.strip() for s in specific_songs_input.split(",")] if specific_songs_input else None

    # Create and display the mix
    print("\nGenerating your mix...")
    dj.create_mix(genre, mood, energy, duration, specific_songs)
    dj.display_mix()

    # Export the mix
    export_file = f"{genre.lower()}_{mood.lower()}_{int(duration)}min_{source}.txt"
    result = dj.export_mix(export_file)
    print(f"\n{result}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"An error occurred: {e}")