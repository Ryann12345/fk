##CONSTANTS
import pygame
from enum import Enum


class GameState(Enum):
    MENU = 0
    PLAYING = 1
    PLAYAGAIN = 2
    PAUSED = 3
    EXIT = 4
    DIFFICULTY = 5
    LEADERBOARD = 6
    SETTINGS = 7
    HOW_TO_PLAY = 8
    NICKNAME_INPUT = 9


class Difficulty(Enum):
    EASY = 1
    NORMAL = 2
    HARD = 3
    EXTREME = 4


DIFFICULTY_CONFIG = {
    Difficulty.EASY: {
        'name': 'EASY',
        'start_speed': 1.0,
        'speed_increase': 0.1,
        'lock_delay': 1.0,
        'score_multiplier': 0.8,
        'level_up_lines': 8
    },
    Difficulty.NORMAL: {
        'name': 'NORMAL',
        'start_speed': 1.5,
        'speed_increase': 0.2,
        'lock_delay': 0.8,
        'score_multiplier': 1.0,
        'level_up_lines': 5
    },
    Difficulty.HARD: {
        'name': 'HARD',
        'start_speed': 2.5,
        'speed_increase': 0.3,
        'lock_delay': 0.6,
        'score_multiplier': 1.5,
        'level_up_lines': 5
    },
    Difficulty.EXTREME: {
        'name': 'EXTREME',
        'start_speed': 4.0,
        'speed_increase': 0.4,
        'lock_delay': 0.4,
        'score_multiplier': 2.0,
        'level_up_lines': 4
    }
}

BOARD_BOARDER = 4
BLOCKSIZE = 28
WIDTH = 10
HEIGHT = 22
P_WIDTH = (WIDTH + 14) * BLOCKSIZE
P_HEIGHT = (HEIGHT + 2) * BLOCKSIZE

PIXEL_BLACK = (10, 10, 15)
PIXEL_DARK = (30, 30, 40)
PIXEL_GRAY = (60, 60, 80)
PIXEL_LIGHT_GRAY = (100, 100, 120)
PIXEL_WHITE = (240, 240, 255)

PIXEL_CYAN = (0, 200, 255)
PIXEL_BLUE = (0, 100, 255)
PIXEL_ORANGE = (255, 150, 0)
PIXEL_YELLOW = (255, 255, 0)
PIXEL_GREEN = (0, 255, 100)
PIXEL_PURPLE = (180, 0, 255)
PIXEL_RED = (255, 50, 50)
PIXEL_PINK = (255, 100, 200)

fuschia = (128, 0, 128)
shadowColor = 40

color = [
    fuschia,
    PIXEL_CYAN,
    PIXEL_BLUE,
    PIXEL_ORANGE,
    PIXEL_YELLOW,
    PIXEL_GREEN,
    PIXEL_PURPLE,
    PIXEL_RED,
]

blocks = []

for i in range(8):
    blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE)))
    blocks[i].fill(color[i])
    pygame.draw.rect(blocks[i], PIXEL_BLACK, (0, 0, BLOCKSIZE, BLOCKSIZE), 2)
    pygame.draw.rect(blocks[i], (50, 50, 70), (2, 2, BLOCKSIZE - 4, BLOCKSIZE - 4), 1)

pygame.draw.rect(blocks[0], (30, 30, 40), (0, 0, BLOCKSIZE, BLOCKSIZE), 1)

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE)))
blocks[8].fill((shadowColor, shadowColor, shadowColor + 20))
pygame.draw.rect(blocks[8], (20, 20, 30), (0, 0, BLOCKSIZE, BLOCKSIZE), 2)
pygame.draw.rect(blocks[8], (50, 50, 60), (0, 0, BLOCKSIZE, BLOCKSIZE), 1)

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE)))
blocks[9].fill(PIXEL_DARK)
pygame.draw.rect(blocks[9], PIXEL_BLACK, (0, 0, BLOCKSIZE, BLOCKSIZE), 1)

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE), pygame.SRCALPHA))
blocks[10].fill((0, 0, 0, 128))

blocks.append(pygame.Surface((BLOCKSIZE, BLOCKSIZE), pygame.SRCALPHA))
blocks[11].fill((255, 255, 255, 90))

anchors = [(1, 1), (1, 0), (0, 1), (1, 1)]
lineanchors = [(0, 2), (1, 0), (0, 1), (2, 0)]

button_width = 280
button_height = 50
button_margin = 15

SCORE_BASE = {
    1: 100,
    2: 300,
    3: 500,
    4: 800
}

COMBO_BASE = 50

SOUND_EFFECTS = {
    'move': 'move.wav',
    'rotate': 'rotate.wav',
    'drop': 'drop.wav',
    'clear_1': 'clear1.wav',
    'clear_2': 'clear2.wav',
    'clear_3': 'clear3.wav',
    'clear_4': 'clear4.wav',
    'gameover': 'gameover.wav',
    'levelup': 'levelup.wav',
    'menu_select': 'select.wav',
    'menu_confirm': 'confirm.wav'
}

LEADERBOARD_FILE = 'leaderboard.json'
SETTINGS_FILE = 'settings.json'

MAX_LEADERBOARD_ENTRIES = 10
MAX_NICKNAME_LENGTH = 8

TETROMINO_PREVIEW_SIZE = 4
NEXT_PIECES_PREVIEW = 3
