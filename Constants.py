##CONSTANTS
import pygame
from enum import Enum


class GameState(Enum):
    MENU = 0
    PLAYING = 1
    PLAYAGAIN = 2
    PAUSED = 3
    EXIT = 4
    HIGHSCORES = 5
    DIFFICULTY = 6
    INSTRUCTIONS = 7
    ENTER_NAME = 8
    SETTINGS = 9


class Difficulty(Enum):
    EASY = 0
    NORMAL = 1
    HARD = 2
    LUNATIC = 3


DIFFICULTY_NAMES = {
    Difficulty.EASY: "EASY",
    Difficulty.NORMAL: "NORMAL",
    Difficulty.HARD: "HARD",
    Difficulty.LUNATIC: "LUNATIC"
}

DIFFICULTY_SETTINGS = {
    Difficulty.EASY: {
        "fall_rate": 1.0,
        "level_multiplier": 0.5,
        "score_multiplier": 0.7,
        "lines_per_level": 6,
        "name": "EASY"
    },
    Difficulty.NORMAL: {
        "fall_rate": 1.5,
        "level_multiplier": 1.0,
        "score_multiplier": 1.0,
        "lines_per_level": 5,
        "name": "NORMAL"
    },
    Difficulty.HARD: {
        "fall_rate": 2.5,
        "level_multiplier": 1.5,
        "score_multiplier": 1.5,
        "lines_per_level": 4,
        "name": "HARD"
    },
    Difficulty.LUNATIC: {
        "fall_rate": 4.0,
        "level_multiplier": 2.0,
        "score_multiplier": 2.0,
        "lines_per_level": 3,
        "name": "LUNATIC"
    }
}


BOARD_BOARDER = 8
BLOCKSIZE = 30
WIDTH = 10
HEIGHT = 22
P_WIDTH = (WIDTH + 14) * BLOCKSIZE
P_HEIGHT = (HEIGHT + 2) * BLOCKSIZE

TRANSPARENT = (128, 0, 128)
shadowColor = 50

COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (128, 128, 128)
COLOR_DARK_GRAY = (50, 50, 50)
COLOR_LIGHT_GRAY = (180, 180, 180)

COLOR_CYAN = (0, 255, 255)
COLOR_YELLOW = (255, 255, 0)
COLOR_PURPLE = (128, 0, 255)
COLOR_GREEN = (0, 255, 0)
COLOR_RED = (255, 0, 0)
COLOR_BLUE = (0, 0, 255)
COLOR_ORANGE = (255, 165, 0)

COLOR_UI_BG = (20, 20, 30)
COLOR_UI_BORDER = (80, 80, 100)
COLOR_UI_HIGHLIGHT = (100, 200, 255)
COLOR_UI_SELECTED = (255, 215, 0)
COLOR_UI_TEXT = (220, 220, 255)
COLOR_UI_TEXT_DARK = (150, 150, 180)
COLOR_UI_GREEN = (80, 200, 80)
COLOR_UI_RED = (220, 80, 80)
COLOR_UI_ORANGE = (255, 180, 50)

color = [TRANSPARENT,
         (0, 0, 255),
         (0, 255, 0),
         (0, 255, 255),
         (255, 0, 0),
         (255, 0, 255),
         (255, 255, 0),
         (255, 255, 255)]


blocks = []

for i in range(8):
    blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE)))
    blocks[i].fill(color[i])
    pygame.draw.rect(blocks[i], COLOR_UI_BG, (2, 2, BLOCKSIZE-4, BLOCKSIZE-4), 1)
    pygame.draw.line(blocks[i], COLOR_UI_HIGHLIGHT, (2, 2), (BLOCKSIZE-3, 2), 1)
    pygame.draw.line(blocks[i], COLOR_UI_HIGHLIGHT, (2, 2), (2, BLOCKSIZE-3), 1)
    pygame.draw.rect(blocks[i], COLOR_DARK_GRAY, (0, 0, BLOCKSIZE, BLOCKSIZE), 1)

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE)))
blocks[8].fill((shadowColor, shadowColor, shadowColor))
pygame.draw.rect(blocks[8], COLOR_UI_BG, (1, 1, BLOCKSIZE-2, BLOCKSIZE-2), 1)
pygame.draw.rect(blocks[8], COLOR_DARK_GRAY, (0, 0, BLOCKSIZE, BLOCKSIZE), 1)

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE)))
blocks[9].fill(COLOR_UI_BG)
pygame.draw.rect(blocks[9], COLOR_UI_BORDER, (0, 0, BLOCKSIZE, BLOCKSIZE), 1)

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE), pygame.SRCALPHA))
blocks[10].fill((0, 0, 0, 128))

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE), pygame.SRCALPHA))
blocks[11].fill((255, 255, 255, 90))

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE)))
blocks[12].fill(COLOR_UI_HIGHLIGHT)
pygame.draw.rect(blocks[12], COLOR_UI_BG, (1, 1, BLOCKSIZE-2, BLOCKSIZE-2), 1)
pygame.draw.rect(blocks[12], COLOR_WHITE, (0, 0, BLOCKSIZE, BLOCKSIZE), 1)

anchors = [(1, 1), (1, 0), (0, 1), (1, 1)]
lineanchors = [(0, 2), (1, 0), (0, 1), (2, 0)]


button_width = 220
button_height = 45
button_spacing = 15
button_border = 3
button_padding = 10

SCORE_SINGLE = 100
SCORE_DOUBLE = 300
SCORE_TRIPLE = 500
SCORE_TETRIS = 800
SCORE_TSPIN = 1200
SCORE_TSPIN_MINI = 600
SCORE_COMBO_BASE = 50
SCORE_SOFT_DROP = 1
SCORE_HARD_DROP = 2

MAX_NAME_LENGTH = 10
LEADERBOARD_SIZE = 10

LEADERBOARD_FILE = "leaderboard.json"
SETTINGS_FILE = "settings.json"

TETROMINO_NAMES = {
    1: "J",
    2: "L",
    3: "O",
    4: "I",
    5: "S",
    6: "Z",
    7: "T"
}
