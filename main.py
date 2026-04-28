import sys
import os
from Board import Board
import pygame
import InputHandler
from Constants import *
from UserProfiles import load_profile, buttons
from Menu import menu_system
from GameUI import game_hud, game_over_screen
from DataManager import data_manager
from SoundManager import sound_manager

import logging
logging.basicConfig(level=logging.WARNING, format='%(asctime)s - %(levelname)s - %(message)s')

load_profile()

pygame.init()

try:
    pygame.mixer.init()
except:
    pass

screen = pygame.display.set_mode((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
pygame.display.set_caption('TETRIS - ARCADE EDITION')

opacity_screen20 = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
opacity_screen20.fill(fuschia)

board = Board(WIDTH, HEIGHT)

clock = pygame.time.Clock()
running = True
FPS = 60
actualFPS = 60
anti_alias = 0
frames = 0
startTime = pygame.time.get_ticks()

try:
    icon_path = os.path.join(os.path.dirname(__file__), 'assets', 'Tetris.png')
    if os.path.exists(icon_path):
        icon = pygame.image.load(icon_path)
        pygame.display.set_icon(icon)
except:
    pass

userInput = [0, 0, 0, 0, 0, 0, 0, 0, 0]
InputHandler.userInput = userInput

pygame.time.set_timer(pygame.USEREVENT, 10)

current_state = GameState.MENU
current_difficulty = data_manager.settings.default_difficulty
switched = False

sinceYUpdate = 0

final_score = 0
final_level = 0
final_lines = 0
is_high_score = False
player_rank = 0


def GoToMenu():
    global current_state
    board.clear()
    current_state = GameState.MENU
    menu_system.current_submenu = 'main'
    menu_system.cursor_pos = 0


def NewGame(difficulty=None):
    global current_state, current_difficulty
    if difficulty is None:
        difficulty = data_manager.settings.default_difficulty
    current_difficulty = difficulty
    board.set_difficulty(difficulty)
    board.clear()
    current_state = GameState.PLAYING
    sound_manager.play_menu_confirm()


def StartNewGameWithDifficulty(difficulty):
    global current_difficulty
    current_difficulty = difficulty
    NewGame(difficulty)


def GetEvents():
    global running, current_state, is_high_score, player_rank, final_score, final_level, final_lines

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key in buttons[0]:
                if current_state == GameState.PLAYING:
                    GoToMenu()
                elif current_state in [GameState.LEADERBOARD, GameState.SETTINGS, GameState.HOW_TO_PLAY, GameState.DIFFICULTY]:
                    current_state = GameState.MENU
                    menu_system.go_back()
                elif current_state == GameState.NICKNAME_INPUT:
                    nickname = menu_system.get_final_nickname()
                    if is_high_score:
                        data_manager.add_score(nickname, final_score, final_level, final_lines, current_difficulty)
                    current_state = GameState.PLAYAGAIN
            if event.key in buttons[1]:
                userInput[0] = 1
            if event.key in buttons[2]:
                userInput[1] = 1
            if event.key in buttons[3]:
                userInput[2] = 1
            if event.key in buttons[4]:
                userInput[2] = -1
            if event.key in buttons[5]:
                userInput[3] = 1
            if event.key in buttons[6]:
                userInput[4] = 1
            if event.key in buttons[7]:
                userInput[5] = 1
            if event.key in buttons[8]:
                userInput[6] = 1
            if event.key in buttons[9]:
                userInput[7] = 1
            if event.key in buttons[10]:
                userInput[8] = 1
            
            if current_state == GameState.NICKNAME_INPUT:
                if event.key == pygame.K_BACKSPACE:
                    menu_system.delete_nickname_char()
                elif event.key == pygame.K_LEFT:
                    menu_system.move_nickname_cursor(-1)
                elif event.key == pygame.K_RIGHT:
                    menu_system.move_nickname_cursor(1)
                elif event.unicode and len(event.unicode) == 1:
                    menu_system.update_nickname(event.unicode)
                elif event.key == pygame.K_RETURN:
                    nickname = menu_system.get_final_nickname()
                    if is_high_score:
                        data_manager.add_score(nickname, final_score, final_level, final_lines, current_difficulty)
                    current_state = GameState.PLAYAGAIN
            
            if current_state == GameState.MENU:
                if menu_system.current_submenu == 'default_diff':
                    if event.key in [pygame.K_UP, pygame.K_w]:
                        menu_system.default_diff_cursor = (menu_system.default_diff_cursor - 1) % len(Difficulty)
                        sound_manager.play_menu_select()
                    elif event.key in [pygame.K_DOWN, pygame.K_s]:
                        menu_system.default_diff_cursor = (menu_system.default_diff_cursor + 1) % len(Difficulty)
                        sound_manager.play_menu_select()
                    elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                        selected_diff = list(Difficulty)[menu_system.default_diff_cursor]
                        data_manager.settings.default_difficulty = selected_diff
                        data_manager.save_settings()
                        menu_system.current_submenu = 'settings'
                        sound_manager.play_menu_confirm()
                    elif event.key == pygame.K_ESCAPE:
                        menu_system.current_submenu = 'settings'
                else:
                    if event.key in [pygame.K_UP, pygame.K_w]:
                        menu_system.move_cursor(-1)
                    elif event.key in [pygame.K_DOWN, pygame.K_s]:
                        menu_system.move_cursor(1)
                    elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                        action = menu_system.get_selected_action()
                        if action == GameState.DIFFICULTY:
                            current_state = GameState.DIFFICULTY
                            menu_system.enter_submenu('difficulty')
                            menu_system.cursor_pos = 0
                            sound_manager.play_menu_confirm()
                        elif action == GameState.LEADERBOARD:
                            current_state = GameState.LEADERBOARD
                            menu_system.enter_submenu('leaderboard')
                            menu_system.cursor_pos = 0
                            sound_manager.play_menu_confirm()
                        elif action == GameState.SETTINGS:
                            current_state = GameState.SETTINGS
                            menu_system.enter_submenu('settings')
                            menu_system.cursor_pos = 0
                            sound_manager.play_menu_confirm()
                        elif action == GameState.HOW_TO_PLAY:
                            current_state = GameState.HOW_TO_PLAY
                            menu_system.enter_submenu('how_to_play')
                            menu_system.cursor_pos = 0
                            sound_manager.play_menu_confirm()
                        elif action == GameState.EXIT:
                            running = False
                            sound_manager.play_menu_confirm()
            
            elif current_state == GameState.DIFFICULTY:
                if event.key in [pygame.K_UP, pygame.K_w]:
                    menu_system.move_cursor(-1)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    menu_system.move_cursor(1)
                elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    action = menu_system.get_selected_action()
                    if action == 'back':
                        current_state = GameState.MENU
                        menu_system.go_back()
                        sound_manager.play_menu_select()
                    elif isinstance(action, Difficulty):
                        StartNewGameWithDifficulty(action)
            
            elif current_state == GameState.LEADERBOARD:
                if event.key in [pygame.K_UP, pygame.K_w]:
                    menu_system.move_cursor(-1)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    menu_system.move_cursor(1)
                elif event.key in [pygame.K_LEFT, pygame.K_a]:
                    menu_system.move_leaderboard_tab(-1)
                elif event.key in [pygame.K_RIGHT, pygame.K_d]:
                    menu_system.move_leaderboard_tab(1)
                elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    action = menu_system.get_selected_action()
                    if action == 'back':
                        current_state = GameState.MENU
                        menu_system.go_back()
                        sound_manager.play_menu_select()
            
            elif current_state == GameState.SETTINGS:
                if event.key in [pygame.K_UP, pygame.K_w]:
                    menu_system.move_cursor(-1)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    menu_system.move_cursor(1)
                elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    action = menu_system.get_selected_action()
                    if action == 'toggle_sound':
                        sound_manager.toggle()
                        sound_manager.play_menu_confirm()
                    elif action == 'default_diff':
                        menu_system.current_submenu = 'default_diff'
                        menu_system.default_diff_cursor = list(Difficulty).index(data_manager.settings.default_difficulty)
                        sound_manager.play_menu_confirm()
                    elif action == 'back':
                        current_state = GameState.MENU
                        menu_system.go_back()
                        sound_manager.play_menu_select()
            
            elif current_state == GameState.HOW_TO_PLAY:
                if event.key in [pygame.K_UP, pygame.K_w]:
                    menu_system.move_cursor(-1)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    menu_system.move_cursor(1)
                elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    action = menu_system.get_selected_action()
                    if action == 'back':
                        current_state = GameState.MENU
                        menu_system.go_back()
                        sound_manager.play_menu_select()
            
            elif current_state == GameState.PLAYAGAIN:
                if event.key in [pygame.K_UP, pygame.K_w]:
                    game_over_screen.move_cursor(-1)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    game_over_screen.move_cursor(1)
                elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    action = game_over_screen.get_selected_action()
                    if action == 'retry':
                        NewGame(current_difficulty)
                    elif action == 'menu':
                        GoToMenu()

        if event.type == pygame.KEYUP:
            if event.key in buttons[1]:
                userInput[0] = 0
            if event.key in buttons[2]:
                userInput[1] = 0
            if event.key in buttons[3]:
                userInput[2] = 0
            if event.key in buttons[4]:
                userInput[2] = 0
            if event.key in buttons[5]:
                userInput[3] = 0
            if event.key in buttons[6]:
                userInput[4] = 0
            if event.key in buttons[7]:
                userInput[5] = 0
            if event.key in buttons[8]:
                userInput[6] = 0
            if event.key in buttons[9]:
                userInput[7] = 0
            if event.key in buttons[10]:
                userInput[8] = 0


def render_playing_screen():
    screen.fill(PIXEL_BLACK)
    board.render(screen, 7, 1)
    game_hud.render_playing(screen, board)


def render_background():
    screen.fill(PIXEL_BLACK)
    
    for i in range(0, P_WIDTH, BLOCKSIZE * 2):
        for j in range(0, P_HEIGHT, BLOCKSIZE * 2):
            pygame.draw.rect(screen, PIXEL_DARK, (i, j, BLOCKSIZE, BLOCKSIZE))
    
    pygame.draw.rect(screen, PIXEL_CYAN, (0, 0, P_WIDTH, P_HEIGHT), 4)


while running:
    milliseconds = clock.tick(FPS + 1)
    seconds = milliseconds / 1000.0
    sinceYUpdate += seconds

    GetEvents()
    InputHandler.update()

    frames += 1
    if (pygame.time.get_ticks() - startTime >= 1000):
        actualFPS = frames
        frames = 0
        startTime = pygame.time.get_ticks()

    if current_state == GameState.MENU:
        render_background()
        menu_system.render_main(screen)

    elif current_state == GameState.DIFFICULTY:
        render_background()
        menu_system.render_difficulty(screen)

    elif current_state == GameState.LEADERBOARD:
        render_background()
        menu_system.leaderboard_difficulty = menu_system.leaderboard_difficulty
        menu_system.render_leaderboard(screen)

    elif current_state == GameState.SETTINGS:
        render_background()
        menu_system.render_settings(screen)

    elif current_state == GameState.HOW_TO_PLAY:
        render_background()
        menu_system.render_how_to_play(screen)

    elif current_state == GameState.PLAYING:
        if board.active == None:
            board.create()
            switched = False
            sinceYUpdate = 0

        if not board.inAnimation:
            if (InputHandler.store_button and not switched):
                board.store()
                switched = True
                continue
            if (sinceYUpdate >= 1.0 / board.fall_rate):
                board.actIncY()
                sinceYUpdate = 0
            if (InputHandler.right_button or InputHandler.left_button):
                board.actMoveX(InputHandler.right_button - InputHandler.left_button)
            if (InputHandler.drop_button):
                board.actDrop()
            if (InputHandler.down_button):
                board.actIncY()
            if (InputHandler.rotate_button != 0):
                board.actRotate(InputHandler.rotate_button)
        if (InputHandler.pause_button):
            current_state = GameState.PAUSED
            InputHandler.pause_button = False

        if board.gameOver:
            final_score = board.points
            final_level = board.level
            final_lines = board.lines_total
            is_high_score = data_manager.check_high_score(final_score, current_difficulty)
            player_rank = data_manager.get_rank(final_score, current_difficulty) if is_high_score else 0
            
            sound_manager.play_gameover()
            
            if is_high_score:
                menu_system.temp_nickname = list(data_manager.settings.last_nickname.ljust(MAX_NICKNAME_LENGTH))
                menu_system.nickname_cursor = min(len(data_manager.settings.last_nickname), MAX_NICKNAME_LENGTH - 1)
                current_state = GameState.NICKNAME_INPUT
            else:
                current_state = GameState.PLAYAGAIN
            
            game_over_screen.cursor_pos = 0

    elif current_state == GameState.PAUSED:
        render_playing_screen()
        game_hud.render_paused(screen)
        
        if InputHandler.pause_button:
            current_state = GameState.PLAYING
            InputHandler.pause_button = False

    elif current_state == GameState.NICKNAME_INPUT:
        render_playing_screen()
        menu_system.render_nickname_input(screen, final_score)

    elif current_state == GameState.PLAYAGAIN:
        render_playing_screen()
        game_over_screen.render(screen, board, is_high_score, player_rank)

    elif current_state == GameState.EXIT:
        running = False

    pygame.display.flip()

pygame.quit()
sys.exit()
