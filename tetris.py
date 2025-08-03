import pygame
import random
import json
import os
import math
import array
import tkinter as tk

pygame.init()
pygame.mixer.init()

# ========== THEME SUPPORT ==========
THEMES = {
    "dark": {
        "WHITE": (255, 255, 255),
        "BLACK": (0, 0, 0),
        "GRAY": (60, 60, 60),
        "GHOST_COLOR": (200, 200, 200, 80),
        "LINE_CLEAR_COLOR": (255, 255, 255),
        "LOCK_ANIM_COLOR": (255, 255, 255),
        "FLASH_COLOR": (255, 255, 255),
        "SIDE_TEXT": (255, 255, 255),
        "BG": (0, 0, 0),
        "BUTTON": (60, 60, 100),
        "BUTTON_HOVER": (80, 80, 140),
        "PREVIEW_BG": (30, 30, 30),
        "BORDER": (80, 80, 80)
    },
    "light": {
        "WHITE": (0, 0, 0),
        "BLACK": (255, 255, 255),
        "GRAY": (200, 200, 200),
        "GHOST_COLOR": (100, 100, 100, 80),
        "LINE_CLEAR_COLOR": (0, 0, 0),
        "LOCK_ANIM_COLOR": (0, 0, 0),
        "FLASH_COLOR": (0, 0, 0),
        "SIDE_TEXT": (0, 0, 0),
        "BG": (255, 255, 255),
        "BUTTON": (180, 180, 200),
        "BUTTON_HOVER": (150, 150, 180),
        "PREVIEW_BG": (220, 220, 220),
        "BORDER": (150, 150, 150)
    },
    "retro": {
        "WHITE": (255, 255, 255),
        "BLACK": (0, 0, 0),
        "GRAY": (50, 50, 50),
        "GHOST_COLOR": (180, 180, 180, 80),
        "LINE_CLEAR_COLOR": (255, 255, 0),
        "LOCK_ANIM_COLOR": (0, 255, 255),
        "FLASH_COLOR": (255, 255, 0),
        "SIDE_TEXT": (0, 255, 255),
        "BG": (0, 0, 50),
        "BUTTON": (100, 100, 150),
        "BUTTON_HOVER": (130, 130, 180),
        "PREVIEW_BG": (20, 20, 70),
        "BORDER": (0, 255, 255)
    },
    "neon": {
        "WHITE": (255, 255, 255),
        "BLACK": (0, 0, 0),
        "GRAY": (30, 30, 30),
        "GHOST_COLOR": (200, 200, 255, 80),
        "LINE_CLEAR_COLOR": (0, 255, 255),
        "LOCK_ANIM_COLOR": (255, 0, 255),
        "FLASH_COLOR": (0, 255, 255),
        "SIDE_TEXT": (0, 255, 255),
        "BG": (10, 10, 30),
        "BUTTON": (80, 20, 120),
        "BUTTON_HOVER": (120, 40, 180),
        "PREVIEW_BG": (20, 20, 60),
        "BORDER": (0, 200, 255)
    },
    "minimal": {
        "WHITE": (0, 0, 0),
        "BLACK": (255, 255, 255),
        "GRAY": (240, 240, 240),
        "GHOST_COLOR": (150, 150, 150, 80),
        "LINE_CLEAR_COLOR": (200, 200, 200),
        "LOCK_ANIM_COLOR": (100, 100, 100),
        "FLASH_COLOR": (200, 200, 200),
        "SIDE_TEXT": (50, 50, 50),
        "BG": (250, 250, 250),
        "BUTTON": (200, 200, 200),
        "BUTTON_HOVER": (180, 180, 180),
        "PREVIEW_BG": (230, 230, 230),
        "BORDER": (200, 200, 200)
    }
}

# ========== CONFIGURATION ==========
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 690
CELL_SIZE = 30
PLAY_WIDTH = CELL_SIZE * 15
PLAY_HEIGHT = CELL_SIZE * 21
SIDE_PANEL_WIDTH = SCREEN_WIDTH - PLAY_WIDTH
COLUMNS, ROWS = 15, 21
FPS = 60

COLORS = [
    (0, 255, 255),   # I
    (255, 255, 0),   # O
    (128, 0, 128),   # T
    (0, 255, 0),     # S
    (255, 0, 0),     # Z
    (255, 165, 0),   # L
    (0, 0, 255),     # J
]

SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[0, 1, 0], [1, 1, 1]],  # T
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]],  # Z
    [[1, 0, 0], [1, 1, 1]],  # L
    [[0, 0, 1], [1, 1, 1]],  # J
]

SHAPE_NAMES = ['I', 'O', 'T', 'S', 'Z', 'L', 'J']

DEFAULT_KEYS = {
    "left": pygame.K_LEFT,
    "right": pygame.K_RIGHT,
    "down": pygame.K_DOWN,
    "rotate": pygame.K_UP,
    "hold": pygame.K_c,
    "hard_drop": pygame.K_SPACE,
    "pause": pygame.K_p,
    "fullscreen": pygame.K_F11,
    "theme": pygame.K_t,
}
KEYS_FILE = "tetris_keys.json"

def load_keys():
    if os.path.exists(KEYS_FILE):
        with open(KEYS_FILE, "r") as f:
            data = json.load(f)
            return {k: getattr(pygame, v) if isinstance(v, str) else v for k, v in data.items()}
    return DEFAULT_KEYS.copy()

def save_keys(keys):
    with open(KEYS_FILE, "w") as f:
        json.dump({k: pygame.key.name(v) for k, v in keys.items()}, f)

# Change highscore file path to "Tetris/highscore.json"
HIGHSCORE_FILE = "Tetris/highscore.json"
GAME_STATE_FILE = "Tetris/game_state.json"

def load_highscore():
    """Read the highscore file line by line for better robustness."""
    if os.path.exists(HIGHSCORE_FILE):
        try:
            lines = []
            with open(HIGHSCORE_FILE, "r") as f:
                for line in f:
                    lines.append(line)
            # Join lines and parse JSON
            data = json.loads("".join(lines))
            return data.get("highscore", 0)
        except Exception:
            return 0
    return 0

def save_highscore(score):
    # Ensure directory exists before saving
    os.makedirs(os.path.dirname(HIGHSCORE_FILE), exist_ok=True)
    with open(HIGHSCORE_FILE, "w") as f:
        json.dump({"highscore": score}, f)

def save_game_state(game):
    """Save the current game state to a file."""
    state = {
        "score": game.score,
        "level": game.level,
        "lines_cleared": game.lines_cleared,
        "grid": game.grid.grid,
        "current": {
            "shape_idx": game.current.shape_idx,
            "x": game.current.x,
            "y": game.current.y,
            "shape": game.current.shape
        },
        "next": {
            "shape_idx": game.next.shape_idx,
            "x": game.next.x,
            "y": game.next.y,
            "shape": game.next.shape
        },
        "hold": None,
        "hold_used": game.hold_used
    }
    
    if game.hold:
        state["hold"] = {
            "shape_idx": game.hold.shape_idx,
            "x": game.hold.x,
            "y": game.hold.y,
            "shape": game.hold.shape
        }
    
    os.makedirs(os.path.dirname(GAME_STATE_FILE), exist_ok=True)
    with open(GAME_STATE_FILE, "w") as f:
        json.dump(state, f)

def load_game_state():
    """Load the saved game state from a file."""
    if os.path.exists(GAME_STATE_FILE):
        try:
            with open(GAME_STATE_FILE, "r") as f:
                state = json.load(f)
            return state
        except Exception:
            return None
    return None

def clear_game_state():
    """Remove the saved game state file."""
    if os.path.exists(GAME_STATE_FILE):
        os.remove(GAME_STATE_FILE)

def generate_beep(frequency=440, duration_ms=100, volume=0.5):
    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    buf = array.array("h")
    for i in range(n_samples):
        t = i / sample_rate
        val = int(volume * 32767 * math.sin(2 * math.pi * frequency * t))
        buf.append(val)
    sound = pygame.mixer.Sound(buffer=buf)
    return sound

SOUNDS = {
    "rotate": generate_beep(660, 60, 0.3),
    "line_clear": generate_beep(880, 120, 0.4),
    "hard_drop": generate_beep(1200, 40, 0.5),
    "game_over": generate_beep(220, 400, 0.5),
}

def play_bg_music(level=1):
    """Play background music based on level."""
    try:
        # Stop any currently playing music
        pygame.mixer.music.stop()
        
        # Determine which music file to play based on level
        if level == 1:
            music_file = "Assets/backsound/Level 1.wav"
        elif level == 2:
            music_file = "Assets/backsound/Level 2.wav"
        else:  # level 3 and above
            music_file = "Assets/backsound/Level 3.wav"
        
        # Load and play the appropriate music file
        if os.path.exists(music_file):
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.play(-1)
        else:
            # Fallback to Level 1 music if the specific level file doesn't exist
            music_file = "Assets/backsound/Level 1.wav"
            if os.path.exists(music_file):
                pygame.mixer.music.load(music_file)
                pygame.mixer.music.play(-1)
    except Exception:
        pass

def play_ending_music():
    """Play ending music when game is over."""
    try:
        # Stop any currently playing music
        pygame.mixer.music.stop()
        
        # Load and play the ending music
        music_file = "Assets/backsound/Ending.wav"
        if os.path.exists(music_file):
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.play(0)  # Play once, not looped
    except Exception:
        pass

def stop_bg_music():
    pygame.mixer.music.stop()
    pygame.mixer.stop()

def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]

def shape_size(shape):
    return len(shape[0]), len(shape)

def get_shape_index(shape):
    for i, s in enumerate(SHAPES):
        if shape == s:
            return i
    return 0

# ========== STAR CLASS ==========
class Star:
    """Represents a star in the background."""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = random.uniform(0.5, 2.0)
        self.size = random.randint(1, 3)
        
    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = random.randint(-20, -1)
            self.x = random.randint(0, SCREEN_WIDTH)
            
    def draw(self, surface):
        pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), self.size)

# ========== GRID CLASS ==========
class Grid:
    """Represents the Tetris playfield grid."""
    def __init__(self, rows=ROWS, cols=COLUMNS):
        self.rows = rows
        self.cols = cols
        self.grid = [[0] * cols for _ in range(rows)]

    def reset(self):
        self.grid = [[0] * self.cols for _ in range(self.rows)]

    def valid(self, tetromino):
        for x, y in tetromino.get_cells():
            # Out of bounds horizontally or below the grid
            if x < 0 or x >= self.cols or y >= self.rows:
                return False
            # Occupied cell (ignore y < 0, which is above the visible grid)
            if y >= 0 and y < self.rows and x >= 0 and x < self.cols and self.grid[y][x]:
                return False
        return True

    def lock(self, tetromino):
        for x, y in tetromino.get_cells():
            if 0 <= y < self.rows and 0 <= x < self.cols:
                self.grid[y][x] = tetromino.color

    def clear_lines(self):
        lines = []
        for i, row in enumerate(self.grid):
            if all(row):
                lines.append(i)
        for i in lines:
            self.grid[i] = [0] * self.cols
        for i in reversed(lines):
            del self.grid[i]
            self.grid.insert(0, [0] * self.cols)
        return lines

    def __getitem__(self, idx):
        return self.grid[idx]

# ========== TETROMINO CLASS ==========
class Tetromino:
    """Represents a falling tetromino piece."""
    def __init__(self, shape_idx, x, y):
        self.shape_idx = shape_idx
        self.shape = [row[:] for row in SHAPES[shape_idx]]
        self.x = x
        self.y = y
        self.color = COLORS[shape_idx]
        self.lock_anim = 0

    def rotate(self):
        self.shape = rotate(self.shape)

    def reset_rotation(self):
        self.shape = [row[:] for row in SHAPES[self.shape_idx]]

    def get_cells(self, offset=(0, 0)):
        ox, oy = offset
        for y, row in enumerate(self.shape):
            for x, cell in enumerate(row):
                if cell:
                    yield (self.x + x + ox, self.y + y + oy)

    def clone(self):
        t = Tetromino(self.shape_idx, self.x, self.y)
        t.shape = [row[:] for row in self.shape]
        return t

# ========== INPUT HANDLER CLASS (OPTIONAL) ==========
class InputHandler:
    """Handles input logic, key repeat, and custom keybindings."""
    def __init__(self, keys):
        self.keys = keys
        # Add state for key repeat, etc.

    # Placeholder for input handling logic

# ========== GAME CLASS ==========
class Game:
    """Main game logic and state."""
    def __init__(self, screen, keys, theme, saved_state=None, theme_name="dark"):
        self.screen = screen
        self.keys = keys
        self.theme_name = theme_name
        self.theme = theme
        self.font = pygame.font.SysFont("Arial", 32)
        self.small_font = pygame.font.SysFont("Arial", 24)
        self.grid = Grid()
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_time = 0
        self.fall_speed = self.get_fall_speed()
        self.paused = False
        self.game_over = False
        self.lock_anim_frames = []
        self.line_clear_anim = []
        self.flash_anim = []
        self.fullscreen = False
        self.hold_used = False
        self.highscore = load_highscore()
        self.game_over_alpha = 0
        self.flash_timer = 0
        self.current_level_music = 1  # Track current music level

        # Load saved state if provided
        if saved_state:
            self.load_state(saved_state)
            self.current = self.create_tetromino_from_state(saved_state["current"])
            self.next = self.create_tetromino_from_state(saved_state["next"])
            self.hold = self.create_tetromino_from_state(saved_state["hold"]) if saved_state["hold"] else None
            self.hold_used = saved_state["hold_used"]
            # Set the music based on the loaded level
            play_bg_music(self.level)
        else:
            self.current = self.new_tetromino()
            self.next = self.new_tetromino()
            self.hold = None
            # Play initial music
            play_bg_music(self.level)

        # Initialize starfield background
        self.stars = []
        for _ in range(100):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            self.stars.append(Star(x, y))

        # Input handling
        self.input_timers = {"left": 0, "right": 0, "down": 0}
        self.input_delay = 0.12  # seconds before repeat
        self.input_repeat = 0.04  # seconds between repeats
        self.input_states = {"left": False, "right": False, "down": False}

        # Key configuring state
        self.key_configuring = False
        self.key_config_index = 0
        self.key_names = list(DEFAULT_KEYS.keys())
        self.key_display = {
            "left": "Move Left",
            "right": "Move Right",
            "down": "Soft Drop",
            "rotate": "Rotate",
            "hold": "Hold",
            "hard_drop": "Hard Drop",
            "pause": "Pause",
            "fullscreen": "Fullscreen Toggle",
            "theme": "Theme Toggle"
        }

    def get_fall_speed(self):
        """Calculate fall speed based on level."""
        return max(0.05, 0.5 - (self.level - 1) * 0.04)

    def new_tetromino(self):
        """Create a new tetromino at the top of the playfield."""
        idx = random.randint(0, len(SHAPES) - 1)
        shape = SHAPES[idx]
        x = COLUMNS // 2 - len(shape[0]) // 2
        y = 0
        return Tetromino(idx, x, y)

    def valid(self, tetromino):
        """Check if tetromino position is valid."""
        return self.grid.valid(tetromino)

    def hard_drop(self):
        """Perform a hard drop, dropping the tetromino until it locks."""
        moved = False
        while self.move(0, 1):
            moved = True
        SOUNDS["hard_drop"].play()
        self.lock_piece()

    def move(self, dx, dy):
        """Move the current tetromino by (dx, dy)."""
        t = self.current.clone()
        t.x += dx
        t.y += dy
        # Only update if the move is valid
        if self.valid(t):
            self.current.x += dx
            self.current.y += dy
            return True
        return False

    def rotate(self):
        """Rotate the current tetromino with improved wall kick (SRS-like) system."""
        t = self.current.clone()
        t.rotate()
        # SRS-like wall kick offsets
        offsets = [
            (0, 0),    # no offset
            (-1, 0),   # left
            (1, 0),    # right
            (0, -1),   # up
            (-2, 0),   # left 2
            (2, 0),    # right 2
        ]
        for ox, oy in offsets:
            test = self.current.clone()
            test.rotate()
            test.x += ox
            test.y += oy
            if self.valid(test):
                self.current.shape = [row[:] for row in test.shape]
                self.current.x = test.x
                self.current.y = test.y
                SOUNDS["rotate"].play()
                return True
        return False

    def hold_piece(self):
        """Hold the current tetromino."""
        if self.hold_used:
            return
        if self.hold is None:
            self.hold = self.current
            self.current = self.next
            self.next = self.new_tetromino()
        else:
            self.hold, self.current = self.current, self.hold
            self.current.x = COLUMNS // 2 - len(self.current.shape[0]) // 2
            self.current.y = 0
            self.current.reset_rotation()
        self.hold_used = True

    def lock_piece(self):
        """Lock the current tetromino in place and spawn a new one."""
        self.grid.lock(self.current)
        self.lock_anim_frames.append((self.current.clone(), 10))
        self.clear_lines()
        self.current = self.next
        self.next = self.new_tetromino()
        self.hold_used = False
        if not self.valid(self.current):
            self.game_over = True
            SOUNDS["game_over"].play()
            play_ending_music()  # Play ending music instead of stopping all music
            if self.score > self.highscore:
                self.highscore = self.score
                save_highscore(self.highscore)
            # Clear saved game state on game over
            clear_game_state()
        self.game_over_alpha = 0  # Reset fade-in

    def clear_lines(self):
        """Clear filled lines and update the score."""
        lines = self.grid.clear_lines()
        if lines:
            self.line_clear_anim.append((lines, 10))
            self.flash_anim.append((lines, 6))  # Flash for 6 frames
            SOUNDS["line_clear"].play()
            self.update_score(len(lines))
            self.lines_cleared += len(lines)
            if self.lines_cleared // 10 + 1 > self.level:
                self.level += 1
                self.fall_speed = self.get_fall_speed()
                # Update music if level has changed
                if self.level != self.current_level_music:
                    self.current_level_music = self.level
                    play_bg_music(self.level)

    def update_score(self, lines):
        """Update the score based on the number of lines cleared."""
        # Use classic Tetris scoring: 0, 100, 300, 500, 800 for 0-4 lines
        points = [0, 100, 300, 500, 800]
        self.score += points[lines] * self.level

    def get_ghost_y(self):
        """Calculate the y-coordinate of the ghost piece (where the tetromino would land)."""
        t = self.current.clone()
        while self.valid(t):
            t.y += 1
        return t.y - 1

    def update(self, dt):
        """Update the game state."""
        if self.paused or self.game_over or self.key_configuring:
            return
            
        # Update stars
        for star in self.stars:
            star.update()
            
        self.fall_time += dt
        if self.fall_time > self.fall_speed:
            if not self.move(0, 1):
                self.lock_piece()
            self.fall_time = 0
        self.handle_input_repeat(dt)

    def handle_input_repeat(self, dt):
        """Handle repeated input for movement keys."""
        keys = pygame.key.get_pressed()
        for name in ["left", "right", "down"]:
            key = self.keys.get(name)
            if keys[key]:
                if not self.input_states[name]:
                    self.input_timers[name] = self.input_delay
                    self.input_states[name] = True
                    if name == "left":
                        self.move(-1, 0)
                    elif name == "right":
                        self.move(1, 0)
                    elif name == "down":
                        self.move(0, 1)
                else:
                    self.input_timers[name] -= dt
                    if self.input_timers[name] <= 0:
                        if name == "left":
                            self.move(-1, 0)
                        elif name == "right":
                            self.move(1, 0)
                        elif name == "down":
                            self.move(0, 1)
                        self.input_timers[name] = self.input_repeat
            else:
                self.input_states[name] = False

    def handle_event(self, event):
        """Handle a single Pygame event."""
        if self.key_configuring:
            if event.type == pygame.KEYDOWN:
                self.keys[self.key_names[self.key_config_index]] = event.key
                self.key_config_index += 1
                if self.key_config_index >= len(self.key_names):
                    self.key_configuring = False
                    save_keys(self.keys)
            return

        if event.type == pygame.KEYDOWN:
            if event.key == self.keys.get("pause"):
                if not self.game_over:
                    self.paused = not self.paused
            elif event.key == self.keys.get("fullscreen"):
                self.fullscreen = not self.fullscreen
                pygame.display.quit()
                pygame.display.init()
                if self.fullscreen:
                    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
                else:
                    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            elif event.key == self.keys.get("theme"):
                # Cycle through themes
                theme_list = list(THEMES.keys())
                current_index = theme_list.index(self.theme_name)
                next_index = (current_index + 1) % len(theme_list)
                self.theme_name = theme_list[next_index]
                self.theme = THEMES[self.theme_name]
            elif event.key == pygame.K_k and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                self.key_configuring = True
                self.key_config_index = 0
                return
            if self.paused or self.game_over:
                return
            if event.key == self.keys.get("left"):
                self.move(-1, 0)
            elif event.key == self.keys.get("right"):
                self.move(1, 0)
            elif event.key == self.keys.get("down"):
                self.move(0, 1)
            elif event.key == self.keys.get("rotate"):
                self.rotate()
            elif event.key == self.keys.get("hold"):
                self.hold_piece()
            elif event.key == self.keys.get("hard_drop"):
                self.hard_drop()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hasattr(self, 'back_btn_rect') and self.back_btn_rect.collidepoint(event.pos):
                back_to_menu(self)
                return

    def draw(self):
        """Draw the game state to the screen."""
        # Always reload highscore before drawing
        self.highscore = load_highscore()
        surface = self.screen
        theme = self.theme
        font = self.font
        small_font = self.small_font
        
        # Calculate play area position (centered horizontally)
        play_x = (SCREEN_WIDTH - PLAY_WIDTH) // 2
        play_y = 20  # Fixed Y position as specified (moved higher)
        
        # Draw starfield background
        for star in self.stars:
            star.draw(surface)
        
        # Draw play area background
        play_rect = pygame.Rect(play_x, play_y, PLAY_WIDTH, PLAY_HEIGHT)
        pygame.draw.rect(surface, theme["GRAY"], play_rect)
        for y in range(ROWS):
            for x in range(COLUMNS):
                cell = self.grid[y][x]
                if cell:
                    pygame.draw.rect(surface, cell, (play_x + x * CELL_SIZE, play_y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        for x in range(COLUMNS + 1):
            pygame.draw.line(surface, theme["BLACK"], (play_x + x * CELL_SIZE, play_y), (play_x + x * CELL_SIZE, play_y + PLAY_HEIGHT))
        for y in range(ROWS + 1):
            pygame.draw.line(surface, theme["BLACK"], (play_x, play_y + y * CELL_SIZE), (play_x + PLAY_WIDTH, play_y + y * CELL_SIZE))

        # Flash effect for cleared lines
        for lines, frames in self.flash_anim[:]:
            if frames > 0:
                alpha = int(255 * (frames / 6))
                flash_surf = pygame.Surface((PLAY_WIDTH, CELL_SIZE), pygame.SRCALPHA)
                flash_surf.fill((*theme["FLASH_COLOR"][:3], alpha))
                for i in lines:
                    surface.blit(flash_surf, (play_x, play_y + i * CELL_SIZE))
                idx = self.flash_anim.index((lines, frames))
                self.flash_anim[idx] = (lines, frames - 1)
            else:
                self.flash_anim.remove((lines, frames))

        # Ghost piece
        ghost_y = self.get_ghost_y()
        for x, y in self.current.get_cells(offset=(0, ghost_y - self.current.y)):
            if 0 <= y < ROWS:
                ghost_rect = pygame.Rect(play_x + x * CELL_SIZE, play_y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                s.fill(theme["GHOST_COLOR"])
                surface.blit(s, ghost_rect.topleft)

        # Current piece
        for x, y in self.current.get_cells():
            if 0 <= y < ROWS:
                pygame.draw.rect(surface, self.current.color, (play_x + x * CELL_SIZE, play_y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

        # Lock animation
        for t, frames in self.lock_anim_frames[:]:
            if frames > 0:
                for x, y in t.get_cells():
                    if 0 <= y < ROWS:
                        pygame.draw.rect(surface, theme["LOCK_ANIM_COLOR"], (play_x + x * CELL_SIZE, play_y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 2)
                idx = self.lock_anim_frames.index((t, frames))
                self.lock_anim_frames[idx] = (t, frames - 1)
            else:
                self.lock_anim_frames.remove((t, frames))

        # Line clear animation (fade white overlay)
        for lines, frames in self.line_clear_anim[:]:
            if frames > 0:
                alpha = int(255 * (frames / 10))
                for i in lines:
                    overlay = pygame.Surface((PLAY_WIDTH, CELL_SIZE), pygame.SRCALPHA)
                    overlay.fill((*theme["LINE_CLEAR_COLOR"][:3], alpha))
                    surface.blit(overlay, (play_x, play_y + i * CELL_SIZE))
                idx = self.line_clear_anim.index((lines, frames))
                self.line_clear_anim[idx] = (lines, frames - 1)
            else:
                self.line_clear_anim.remove((lines, frames))

        # Side panel
        panel_x = play_x + PLAY_WIDTH + 20
        # Score section
        surface.blit(font.render(f"Score: {self.score}", True, theme["SIDE_TEXT"]), (panel_x, 30))
        surface.blit(font.render(f"Level: {self.level}", True, theme["SIDE_TEXT"]), (panel_x, 70))
        surface.blit(font.render(f"Lines: {self.lines_cleared}", True, theme["SIDE_TEXT"]), (panel_x, 110))
        surface.blit(font.render(f"High: {self.highscore}", True, theme["SIDE_TEXT"]), (panel_x, 150))
        
        # Preview section with background and border
        preview_bg = pygame.Rect(panel_x, 200, 180, 120)
        pygame.draw.rect(surface, theme["PREVIEW_BG"], preview_bg)
        pygame.draw.rect(surface, theme["BORDER"], preview_bg, 2)
        surface.blit(small_font.render("Next:", True, theme["SIDE_TEXT"]), (panel_x + 10, 210))
        self.draw_mini_tetromino(surface, self.next, panel_x + 50, 240)
        
        # Hold section with background and border
        hold_bg = pygame.Rect(panel_x, 350, 180, 120)
        pygame.draw.rect(surface, theme["PREVIEW_BG"], hold_bg)
        pygame.draw.rect(surface, theme["BORDER"], hold_bg, 2)
        surface.blit(small_font.render("Hold:", True, theme["SIDE_TEXT"]), (panel_x + 10, 360))
        if self.hold:
            self.draw_mini_tetromino(surface, self.hold, panel_x + 50, 390)
        if self.paused:
            msg = font.render("PAUSED", True, (255, 0, 0))
            surface.blit(msg, (play_x + PLAY_WIDTH // 2 - msg.get_width() // 2, play_y + PLAY_HEIGHT // 2 - 30))
        if self.game_over:
            # Fade-in effect
            if self.game_over_alpha < 255:
                self.game_over_alpha += 8
            alpha = min(self.game_over_alpha, 255)
            msg = font.render("GAME OVER", True, (255, 0, 0))
            msg.set_alpha(alpha)
            surface.blit(msg, (play_x + PLAY_WIDTH // 2 - msg.get_width() // 2, play_y + PLAY_HEIGHT // 2 - 30))
        if self.key_configuring:
            msg = f"Press a key for {self.key_display[self.key_names[self.key_config_index]]}"
            text = font.render(msg, True, theme["SIDE_TEXT"])
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 200))

        # Key config hint
        hint = small_font.render("Shift+K: Configure Controls | T: Theme", True, (180, 180, 180))
        surface.blit(hint, (panel_x, SCREEN_HEIGHT - 40))

        # Draw Back to Menu button with hover effect
        btn_rect = pygame.Rect(panel_x, SCREEN_HEIGHT - 80, 140, 32)
        # Check if mouse is hovering over the button
        mouse_pos = pygame.mouse.get_pos()
        if btn_rect.collidepoint(mouse_pos):
            pygame.draw.rect(surface, theme["BUTTON_HOVER"], btn_rect, border_radius=8)
        else:
            pygame.draw.rect(surface, theme["BUTTON"], btn_rect, border_radius=8)
        pygame.draw.rect(surface, theme["BORDER"], btn_rect, 2, border_radius=8)
        btn_text = small_font.render("Back to Menu", True, (255, 255, 255))
        surface.blit(btn_text, (btn_rect.x + 10, btn_rect.y + 4))

        self.back_btn_rect = btn_rect  # Save for event handling

    def draw_mini_tetromino(self, surface, tetromino, x, y):
        shape = tetromino.shape
        w, h = len(shape[0]), len(shape)
        for row in range(h):
            for col in range(w):
                if shape[row][col]:
                    pygame.draw.rect(
                        surface,
                        tetromino.color,
                        (x + col * 20, y + row * 20, 20, 20)
                    )

    def load_state(self, state):
        """Load game state from a dictionary."""
        self.score = state["score"]
        self.level = state["level"]
        self.lines_cleared = state["lines_cleared"]
        self.grid.grid = state["grid"]
        self.fall_speed = self.get_fall_speed()  # Recalculate fall speed based on level

    def create_tetromino_from_state(self, state):
        """Create a Tetromino object from saved state."""
        if state is None:
            return None
        t = Tetromino(state["shape_idx"], state["x"], state["y"])
        t.shape = state["shape"]
        return t

def back_to_menu(game=None):
    # Save game state if game is provided and not game over
    if game and not game.game_over:
        save_game_state(game)
    stop_bg_music()
    import main
    main.main_menu()

# ========== MAIN LOOP ==========
def main(saved_state=None, fullscreen=False, theme_name="dark"):
    # Set display mode based on fullscreen parameter
    if fullscreen:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Tetris Site")

    # Set window icon
    try:
        icon_surface = pygame.image.load("Assets/icon/Tetris Side.png")
        pygame.display.set_icon(icon_surface)
    except Exception:
        pass

    clock = pygame.time.Clock()
    keys = load_keys()
    theme = THEMES[theme_name]
    game = Game(screen, keys, theme, saved_state, theme_name)
    # Set the fullscreen state in the game object
    game.fullscreen = fullscreen
    running = True

    play_bg_music()

    gameover_timer = 0  # Add timer for game over

    while running:
        dt = clock.tick(FPS) / 1000.0
        screen.fill(game.theme["BG"])

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)

        game.update(dt)
        game.draw()
        pygame.display.flip()

        # If game over, wait 2 seconds then return to menu
        if game.game_over:
            gameover_timer += dt
            if gameover_timer > 2.0:
                back_to_menu(game)
                return
        else:
            gameover_timer = 0  # Reset timer if not game over

    pygame.quit()

if __name__ == "__main__":
    main()