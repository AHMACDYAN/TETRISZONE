import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import pygame
import os
import sys
import threading
import logging
import json

# === CONSTANTS ===
BG_COLOR = "#181d2a"
STAR_COLOR = "#e0e6f7"
TITLE_COLOR = "#f8f8ff"
BUTTON_BG = "#232946"
BUTTON_ACTIVE_BG = "#393e60"
BUTTON_FONT = ("Fixedsys", 16)
TITLE_FONT = ("Fixedsys", 36, "bold")
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 690
STAR_COUNT = 80
STAR_MIN_RADIUS = 1
STAR_MAX_RADIUS = 2
STAR_MIN_SPEED = 0.1
STAR_MAX_SPEED = 0.4

# === LOGGING SETUP ===
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TetrisMenu")

# --- Music Control Functions ---

def get_asset_path(*paths):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, *paths)

def init_pygame_mixer():
    try:
        pygame.mixer.init()
    except pygame.error as e:
        logger.warning(f"Pygame mixer init failed: {e}")

def play_menu_music():
    try:
        music_path = get_asset_path("Assets", "backsound", "Title Screen.wav")
        if os.path.exists(music_path):
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.play(-1)
        else:
            logger.warning(f"Menu music file not found: {music_path}")
    except pygame.error as e:
        logger.warning(f"Failed to play menu music: {e}")

def stop_menu_music():
    try:
        pygame.mixer.music.stop()
    except pygame.error as e:
        logger.warning(f"Failed to stop menu music: {e}")

def check_saved_game():
    """Check if there's a saved game state."""
    game_state_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_state.json")
    return os.path.exists(game_state_file)

def load_config():
    """Load the configuration from config.json."""
    config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
    if os.path.exists(config_file):
        try:
            with open(config_file, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load config: {e}")
    return {"theme": "dark"}

def save_config(config):
    """Save the configuration to config.json."""
    config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
    try:
        with open(config_file, "w") as f:
            json.dump(config, f, indent=4)
    except Exception as e:
        logger.warning(f"Could not save config: {e}")

# --- Main Menu Class ---

class MainMenu:
    def __init__(self, root):
        self.root = root
        self.width, self.height = WINDOW_WIDTH, WINDOW_HEIGHT
        self.fullscreen = False
        self.star_objs = []
        self.star_anim_counter = 0
        self.star_speeds = []
        self.star_phases = []
        self.star_radii = []
        self.star_coords = []
        
        # Load config
        self.config = load_config()
        self.theme = self.config.get("theme", "dark")

        self.root.geometry(f"{self.width}x{self.height}")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)
        self.center_window()
        self.setup_ui()
        self.load_sounds()
        self.create_stars()
        self.animate_stars()
        self.root.bind("<F11>", self.toggle_fullscreen_event)
        play_menu_music()

    def center_window(self):
        if not self.fullscreen:
            self.root.update_idletasks()
            x = (self.root.winfo_screenwidth() // 2) - (self.width // 2)
            y = (self.root.winfo_screenheight() // 2) - (self.height // 2)
            self.root.geometry(f"{self.width}x{self.height}+{x}+{y}")

    def setup_ui(self):
        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, bg=BG_COLOR, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.title_label = tk.Label(
            self.root, text="TETRIS ZONE", font=TITLE_FONT, bg=BG_COLOR, fg=TITLE_COLOR, pady=30
        )
        self.title_label.place(relx=0.5, y=70, anchor="center")
        
        # Theme selection
        self.theme_label = tk.Label(
            self.root, text="Theme:", font=BUTTON_FONT, bg=BG_COLOR, fg=TITLE_COLOR
        )
        self.theme_label.place(relx=0.5, y=120, anchor="center")
        
        theme_options = ["dark", "light", "retro", "neon", "minimal"]
        self.theme_var = tk.StringVar(value=self.theme)
        self.theme_dropdown = ttk.Combobox(
            self.root, textvariable=self.theme_var, values=theme_options, state="readonly", font=BUTTON_FONT, width=15
        )
        self.theme_dropdown.place(relx=0.5, y=150, anchor="center")
        self.theme_dropdown.bind("<<ComboboxSelected>>", self.on_theme_change)
        
        self.btn_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.btn_frame.place(relx=0.5, rely=0.5, anchor="center")
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure(
            "TButton", font=BUTTON_FONT, padding=10, background=BUTTON_BG, foreground=TITLE_COLOR, borderwidth=0
        )
        self.style.map(
            "TButton",
            background=[("active", BUTTON_ACTIVE_BG), ("!active", BUTTON_BG)],
            foreground=[("active", TITLE_COLOR)]
        )
        self.btn_start = ttk.Button(self.btn_frame, text="Start Game", command=self.start_game, style="TButton")
        
        # Add Continue Game button if there's a saved game
        self.has_saved_game = check_saved_game()
        if self.has_saved_game:
            self.btn_continue = ttk.Button(self.btn_frame, text="Continue Game", command=self.continue_game, style="TButton")
            self.btn_continue.pack(fill='x', pady=12, padx=70)
            self.btn_continue.bind("<Enter>", self.on_enter)
            self.btn_continue.bind("<Leave>", self.on_leave)
            self.btn_continue.bind("<Button-1>", self.on_click)
        
        self.btn_settings = ttk.Button(self.btn_frame, text="Settings", command=self.open_settings, style="TButton")
        self.btn_fullscreen = ttk.Button(self.btn_frame, text="Toggle Fullscreen", command=self.toggle_fullscreen, style="TButton")
        self.btn_exit = ttk.Button(self.btn_frame, text="Exit", command=self.exit_game, style="TButton")
        for btn in (self.btn_start, self.btn_settings, self.btn_fullscreen, self.btn_exit):
            btn.pack(fill='x', pady=12, padx=70)
            btn.bind("<Enter>", self.on_enter)
            btn.bind("<Leave>", self.on_leave)
            btn.bind("<Button-1>", self.on_click)

        # Volume slider
        self.volume_var = tk.DoubleVar(value=pygame.mixer.music.get_volume() if pygame.mixer.get_init() else 0.5)
        self.volume_slider = tk.Scale(
            self.root, from_=0, to=1, resolution=0.01, orient="horizontal", variable=self.volume_var,
            label="Music Volume", length=200, bg=BG_COLOR, fg=TITLE_COLOR, troughcolor=BUTTON_BG,
            highlightthickness=0, font=BUTTON_FONT, command=self.set_volume
        )
        self.volume_slider.place(relx=0.5, rely=0.85, anchor="center")

    def load_sounds(self):
        self.sounds = {}
        try:
            hover_path = get_asset_path("Assets", "sfx", "hover.wav")
            click_path = get_asset_path("Assets", "sfx", "click.wav")
            if os.path.exists(hover_path):
                self.sounds["hover"] = pygame.mixer.Sound(hover_path)
            if os.path.exists(click_path):
                self.sounds["click"] = pygame.mixer.Sound(click_path)
        except Exception as e:
            logger.warning(f"Could not load button sound effects: {e}")

    def set_volume(self, val):
        try:
            pygame.mixer.music.set_volume(float(val))
        except Exception:
            pass

    def create_stars(self):
        import random
        self.star_objs.clear()
        self.star_coords.clear()
        self.star_speeds.clear()
        self.star_phases.clear()
        self.star_radii.clear()
        for _ in range(STAR_COUNT):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            r = random.uniform(STAR_MIN_RADIUS, STAR_MAX_RADIUS)
            speed = random.uniform(STAR_MIN_SPEED, STAR_MAX_SPEED)
            phase = random.randint(0, 20)
            star = self.canvas.create_oval(x, y, x + r, y + r, fill=STAR_COLOR, outline="")
            self.star_objs.append(star)
            self.star_coords.append([x, y])
            self.star_radii.append(r)
            self.star_speeds.append(speed)
            self.star_phases.append(phase)

    def animate_stars(self):
        import math
        for i, star in enumerate(self.star_objs):
            x, y = self.star_coords[i]
            r = self.star_radii[i]
            speed = self.star_speeds[i]
            phase = self.star_phases[i]
            y += speed
            if y > self.height:
                y = 0
            self.star_coords[i][1] = y
            blink = (math.sin((self.star_anim_counter + phase) * 0.15) + 1) / 2
            color = STAR_COLOR if blink > 0.5 else BG_COLOR
            twinkle_r = r * (0.8 + 0.4 * blink)
            self.canvas.coords(star, x, y, x + twinkle_r, y + twinkle_r)
            self.canvas.itemconfig(star, fill=color)
        self.star_anim_counter += 1
        self.root.after(40, self.animate_stars)

    def on_enter(self, event):
        event.widget.configure(style="Hover.TButton")
        self.style.configure(
            "Hover.TButton",
            font=BUTTON_FONT,
            background=BUTTON_ACTIVE_BG,
            foreground=TITLE_COLOR
        )
        if "hover" in getattr(self, "sounds", {}):
            try:
                self.sounds["hover"].play()
            except Exception:
                pass

    def on_click(self, event):
        if "click" in getattr(self, "sounds", {}):
            try:
                self.sounds["click"].play()
            except Exception:
                pass

    def on_leave(self, event):
        event.widget.configure(style="TButton")

    def start_game(self):
        stop_menu_music()
        self.root.destroy()
        import importlib.util
        tetris_path = get_asset_path("tetris.py")
        if not os.path.exists(tetris_path):
            messagebox.showerror("Error", "tetris.py not found.")
            return
        try:
            # Clear any existing saved game state
            game_state_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_state.json")
            if os.path.exists(game_state_file):
                os.remove(game_state_file)
            
            spec = importlib.util.spec_from_file_location("tetris", tetris_path)
            tetris = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(tetris)
            if hasattr(tetris, "main"):
                try:
                    # Pass the fullscreen state and theme to tetris.main()
                    tetris.main(fullscreen=self.fullscreen, theme_name=self.theme)
                except Exception as e:
                    logger.error(f"Error running tetris.main(): {e}")
                    messagebox.showerror("Error", f"Error running tetris.main():\n{e}")
            else:
                messagebox.showerror("Error", "tetris.py does not have a main() function.")
        except Exception as e:
            logger.error(f"Could not import tetris.py: {e}")
            messagebox.showerror("Error", f"Could not import tetris.py:\n{e}")

    def open_settings(self):
        messagebox.showinfo("Settings", "Settings dialog placeholder.")

    def exit_game(self):
        stop_menu_music()
        self.root.destroy()

    def continue_game(self):
        """Continue a saved game."""
        stop_menu_music()
        self.root.destroy()
        import importlib.util
        tetris_path = get_asset_path("tetris.py")
        if not os.path.exists(tetris_path):
            messagebox.showerror("Error", "tetris.py not found.")
            return
        try:
            # Load the saved game state
            game_state_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_state.json")
            with open(game_state_file, "r") as f:
                saved_state = json.load(f)
            
            # Clear the saved game state file after loading
            os.remove(game_state_file)
            
            spec = importlib.util.spec_from_file_location("tetris", tetris_path)
            tetris = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(tetris)
            if hasattr(tetris, "main"):
                try:
                    # Pass the fullscreen state and theme to tetris.main()
                    tetris.main(saved_state, fullscreen=self.fullscreen, theme_name=self.theme)
                except Exception as e:
                    logger.error(f"Error running tetris.main(): {e}")
                    messagebox.showerror("Error", f"Error running tetris.main():\n{e}")
            else:
                messagebox.showerror("Error", "tetris.py does not have a main() function.")
        except Exception as e:
            logger.error(f"Could not load saved game: {e}")
            messagebox.showerror("Error", f"Could not load saved game:\n{e}")

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)
        if not self.fullscreen:
            self.root.geometry(f"{self.width}x{self.height}")
            self.center_window()

    def toggle_fullscreen_event(self, event=None):
        self.toggle_fullscreen()
        
    def on_theme_change(self, event=None):
        """Handle theme selection change."""
        self.theme = self.theme_var.get()
        self.config["theme"] = self.theme
        save_config(self.config)

def main_menu():
    init_pygame_mixer()
    root = tk.Tk()
    # Set window icon
    icon_path = get_asset_path("Assets", "icon", "Tetris Side.ico")
    try:
        root.iconbitmap(icon_path)
    except Exception as e:
        logger.warning(f"Failed to set window icon: {e}")
    MainMenu(root)
    root.mainloop()

if __name__ == "__main__":
    main_menu()
