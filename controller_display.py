import customtkinter as ctk
from tkinter import END
# from tkVideoPlayer import TkinterVideo
from PIL import Image, ImageTk
import os
import bingo1_playlist, bingo2_playlist, bingo3_playlist, bingo4_playlist
from playlist_builder import build_playlist_data, initialize_spotify_client

# --- CONFIG ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_A_PLAYLIST_LINK = "https://open.spotify.com/playlist/2ttK43oA0ZD4H4JwDijiiM"
GAME_B_PLAYLIST_LINK = "https://open.spotify.com/playlist/2WtU3NbhNY0S56uVCQw8lS"
GAME_C_PLAYLIST_LINK = "https://open.spotify.com/playlist/0ZrLVqaHCTeSrOZYTj23u5"
GAME_D_PLAYLIST_LINK = "https://open.spotify.com/playlist/2D1ZjDWQD8eC74ERij7qE6"
GAME_A_PLAYLIST = []
GAME_B_PLAYLIST = []
GAME_C_PLAYLIST = []
GAME_D_PLAYLIST = []

# --- UNDO Button --- 
UNDO_BUTTON = None

playlist_mock = {
    "Song A": {
        "image": os.path.join(BASE_DIR, "assets", "song_a.jpg")
    },
    "Song B": {
        "image": os.path.join(BASE_DIR, "assets", "song_b.jpg")
    }
}



# --- STATE ---
current_video_widget = None
display_window = None
display_label = None
now_playing_label = None
played_songs = ["Previously Played Songs: "]
scrolling_text_top = None
scrolling_text_bottom = None
title_label = None
last_played_song = {"name": None, "button": None, "playlist": None}


# --- DISPLAY LOGIC ---
def start_scrolling(label, direction="left"):
    def scroll():
        current_text = label.cget("text")
        if direction == "left":
            scrolled_text = current_text[1:] + current_text[0] if current_text else ""
        else:
            scrolled_text = current_text[-1] + current_text[:-1] if current_text else ""
        label.configure(text=scrolled_text)
        label.after(150, scroll)
    scroll()

def build_buttons_from_playlist(playlist: dict, app: ctk.CTkFrame):
    for widget in app.winfo_children():
        widget.destroy()

    ctk.CTkLabel(app, text="Select a Song:", font=("Arial", 20)).pack(pady=10)

    scrollable_frame = ctk.CTkScrollableFrame(app, width=560, height=400)
    scrollable_frame.pack(padx=10, pady=10, fill="both", expand=True)

    def make_song_button(name):
        def on_click():
            update_display(name, playlist)
            last_played_song["name"] = name
            last_played_song["playlist"] = playlist
            last_played_song["button"] = make_song_button(name)
            btn.destroy()
        btn = ctk.CTkButton(scrollable_frame, text=name, width=200, command=on_click)
        return btn

    for i, song_name in enumerate(sorted(playlist.keys())):
        btn = make_song_button(song_name)
        btn.grid(row=i // 2, column=i % 2, padx=10, pady=5, sticky="ew")


def show_welcome_screen():
    title_label.configure(text="🎵 MUSIC BINGO! 🎵")
    now_playing_label.configure(text="Waiting to start")

    scrolling_text_top.place_forget()
    scrolling_text_bottom.place_forget()

    default_image_path = os.path.join(BASE_DIR, "assets", "default.jpg")
    if os.path.exists(default_image_path):
        img = Image.open(default_image_path)
        img = img.resize((700, 700))
        photo = ImageTk.PhotoImage(img)
        display_label.configure(image=photo)
        display_label.image = photo
    else:
        display_label.configure(text="No image loaded.", image=None)

def prepare_game_display(game_name):
    title_label.configure(text=f"🎲 {game_name} Ready!")
    now_playing_label.configure(text="Get Ready!")

    scrolling_text_top.place(relx=0, rely=0)
    scrolling_text_bottom.place(relx=0, rely=0.97)

    scrolling_text = " | ".join(played_songs)
    scrolling_text_top.configure(text=scrolling_text)
    scrolling_text_bottom.configure(text=scrolling_text)

def show_song_display(song_name, playlist):
    global current_video_widget

    title_label.configure(text=f"Now Playing: {song_name}")
    now_playing_label.configure(text=f"{song_name}")

    scrolling_text_top.place(relx=0, rely=0)
    scrolling_text_bottom.place(relx=0, rely=0.97)

    played_songs.append(f"  {song_name}  ")
    scrolling_text = " | ".join(played_songs)
    scrolling_text_top.configure(text=scrolling_text)
    scrolling_text_bottom.configure(text=scrolling_text)

    song = playlist.get(song_name)
    if song and "image" in song:
        try:
            img = Image.open(song["image"])
            img = img.resize((600, 600))
            photo = ImageTk.PhotoImage(img)
            display_label.configure(image=photo, text="")
            display_label.image = photo
        except Exception as e:
            print(f"Failed to load image: {e}")
            display_label.configure(image=None, text="Image failed to load")
    else:
        display_label.configure(text="No image found.", image=None)

def launch_display():
    global display_window, display_label, now_playing_label, scrolling_text_top, scrolling_text_bottom, title_label

    display_window = ctk.CTkToplevel()
    display_window.title("Music Bingo Display")
    display_window.attributes("-fullscreen", True)
    display_window.configure(fg_color="black")

    title_label = ctk.CTkLabel(display_window, text="🎵 MUSIC BINGO! 🎵", font=("Arial", 40, "bold"), text_color="white")
    title_label.pack(pady=(40, 10))

    display_label = ctk.CTkLabel(display_window, text="", fg_color="black")
    display_label.pack(pady=10)

    default_image_path = os.path.join(BASE_DIR, "assets", "default.jpg")
    if os.path.exists(default_image_path):
        img = Image.open(default_image_path)
        img = img.resize((600, 600))
        photo = ImageTk.PhotoImage(img)
        display_label.configure(image=photo)
        display_label.image = photo
    else:
        display_label.configure(text="No image loaded.", image=None)

    now_playing_label = ctk.CTkLabel(display_window, text="Waiting to start", font=("Arial", 28), text_color="white")
    now_playing_label.pack(pady=10)

    screen_width = display_window.winfo_screenwidth()
    print("Detected screen width:", screen_width)

    scrolling_text_top = ctk.CTkLabel(
        display_window,
        text="",
        font=("Arial", 20),
        text_color="white",
        anchor="center",
        justify="center",
        width=screen_width
    )
    scrolling_text_top.place(relx=0, rely=0)

    scrolling_text_bottom = ctk.CTkLabel(
        display_window,
        text="",
        font=("Arial", 20),
        text_color="white",
        anchor="center",
        justify="center",
        width=screen_width
    )
    scrolling_text_bottom.place(relx=0, rely=0.97)

    scrolling_text_top.place_forget()
    scrolling_text_bottom.place_forget()

    start_scrolling(scrolling_text_top, direction="left")
    start_scrolling(scrolling_text_bottom, direction="right")

    display_window.bind("<Escape>", lambda e: display_window.destroy())

    show_welcome_screen()

def update_display(song_name, playlist):
    show_song_display(song_name, playlist)


# --- OPERATOR UI ---
def launch_controller():
    app = ctk.CTk()
    app.title("Music Bingo Controller")
    app.geometry("1100x1100")

    control_frame = ctk.CTkFrame(app)
    control_frame.pack(pady=10)

    UNDO_BUTTON = ctk.CTkButton(control_frame, text="Undo", command=lambda: undo_last_action(), state="disabled")

    song_frame = ctk.CTkFrame(app)
    song_frame.pack(pady=20, expand=True, fill="both")

    def start_or_clear_game():
        for widget in song_frame.winfo_children():
            widget.destroy()
        played_songs.clear()
        played_songs.append("Previously Played Songs: ")
        show_welcome_screen()
        # Also clear the displayed image
        display_label.configure(image=None, text="Waiting to begin.")
        display_label.image = None
        UNDO_BUTTON.configure(state="disabled")

    start_button = ctk.CTkButton(control_frame, text="Start / Clear Game", command=start_or_clear_game)
    start_button.grid(row=0, column=0, padx=5, pady=5)

    game_a_btn = ctk.CTkButton(control_frame, text="Load Playlist A", width=120,
                               command=lambda: load_game("Playlist A", GAME_A_PLAYLIST, app))
    game_a_btn.grid(row=0, column=1, padx=5, pady=5)

    game_b_btn = ctk.CTkButton(control_frame, text="Load Playlist B", width=120,
                               command=lambda: load_game("Playlist B", GAME_B_PLAYLIST, app))
    game_b_btn.grid(row=0, column=2, padx=5, pady=5)

    game_c_btn = ctk.CTkButton(control_frame, text="Load Playlist C", width=120,
                               command=lambda: load_game("Playlist C", GAME_C_PLAYLIST, app))
    game_c_btn.grid(row=0, column=3, padx=5, pady=5)

    game_d_btn = ctk.CTkButton(control_frame, text="Load Playlist D", width=120,
                               command=lambda: load_game("Playlist D", GAME_D_PLAYLIST, app))
    game_d_btn.grid(row=0, column=4, padx=5, pady=5)

    UNDO_BUTTON.grid(row=0, column=5, padx=5, pady=5)

    def load_game(name, playlist, app):
        for widget in song_frame.winfo_children():
            widget.destroy()
        played_songs.clear()
        played_songs.append("Previously Played Songs: ")
        build_buttons_from_playlist(playlist, song_frame)
        prepare_game_display(name)
        UNDO_BUTTON.configure(state="disabled")

    def undo_last_action():
        if last_played_song["name"]:
            if f"  {last_played_song['name']}  " in played_songs:
                played_songs.remove(f"  {last_played_song['name']}  ")
            scrolling_text = " | ".join(played_songs)
            scrolling_text_top.configure(text=scrolling_text)
            scrolling_text_bottom.configure(text=scrolling_text)

            title_label.configure(text="🎲 Game Ready!")
            now_playing_label.configure(text="Get Ready!")
            display_label.configure(image=None, text="")

            # Re-add button
            last_played_song["button"].grid(in_=song_frame, padx=10, pady=5)

            # Reset tracker
            last_played_song["name"] = None
            UNDO_BUTTON.configure(state="disabled")

    launch_display()
    app.mainloop()


if __name__ == "__main__":
    spotify_client = initialize_spotify_client()
    # GAME_A_PLAYLIST = build_playlist_data(spotify_client, GAME_A_PLAYLIST_LINK)
    # GAME_B_PLAYLIST = build_playlist_data(spotify_client, GAME_B_PLAYLIST_LINK)
    # GAME_C_PLAYLIST = build_playlist_data(spotify_client, GAME_C_PLAYLIST_LINK)
    # GAME_D_PLAYLIST = build_playlist_data(spotify_client, GAME_D_PLAYLIST_LINK)
    GAME_A_PLAYLIST = bingo1_playlist.bingo1_playlist
    GAME_B_PLAYLIST = bingo2_playlist.bingo2_playlist
    GAME_C_PLAYLIST = bingo3_playlist.bingo3_playlist
    GAME_D_PLAYLIST = bingo4_playlist.bingo4_playlist
    launch_controller()