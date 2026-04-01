import spotipy
from spotipy.oauth2 import SpotifyOAuth

CLIENT_ID = 'YOUR_KEY_HERE'
CLIENT_SECRET = 'YOUR_CLIENT_SECRET_HERE'
REDIRECT_URI = 'http://127.0.0.1:8888/callback'
SCOPE = 'user-read-playback-state,user-modify-playback-state,user-read-currently-playing,playlist-read-private,playlist-read-collaborative'

def initialize_spotify_client(): 
    return spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    redirect_uri=REDIRECT_URI,
    scope=SCOPE
))
    
def build_playlist_data(sp_client, playlist_id):
    playlist_data = {}
    results = sp_client.playlist_items(playlist_id)

    for item in results["items"]:
        track = item["track"]
        if not track:
            continue
        name = track.get("name")
        artist = track.get("artists", [{}])[0].get("name", "Unknown Artist")
        images = track.get("album", {}).get("images", [])
        image_url = images[0]["url"] if images else None

        playlist_data[name] = {
            "artistName": artist,
            "imageUrl": image_url
        }

    return playlist_data