import sys, os
from Board import Board
import pygame
import InputHandler
from Constants import *
from UserProfiles import load_profile, get_settings, get_profile_manager, get_leaderboard, save_all, buttons
import Menu
from button import Button, fonts
from UIElements import TextInputBox
from SoundManager import get_sound_manager

import win32api
import win32con
import win32gui

import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

load_profile()

pm = get_profile_manager()
settings = get_settings()
sound_mgr = get_sound_manager()

pygame.init()

try:
    hwnd = pygame.display.get_wm_info()["window"]
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE,
                           win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | win32con.WS_EX_LAYERED)
    win32gui.SetLayeredWindowAttributes(hwnd, win32api.RGB(*TRANSPARENT), 100, win32con.LWA_COLORKEY)
except:
    pass

screen = pygame.display.set_mode((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
pygame.display.set_caption("TETRIS - CLASSIC")

opacity_screen20 = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
opacity_screen20.fill(TRANSPARENT)

board = Board(WIDTH, HEIGHT)

clock = pygame.time.Clock()
running = True
FPS = 60
actualFPS = 60
anti_alias = 0
frames = 0
startTime = pygame.time.get_ticks()

userInput = [0,0,0,0,0,0,0,0,0]
InputHandler.userInput = userInput

pygame.time.set_timer(pygame.USEREVENT, 10)

current_state = GameState.MENU
switched = False

sinceYUpdate = 0

mouse_pos = (0, 0)
mouse_buttons = (False, False, False)
mouse_clicked = False

name_input = TextInputBox(
    x=P_WIDTH // 2 - 150,
    y=P_HEIGHT // 2 - 25,
    width=300,
    height=50,
    max_length=MAX_NAME_LENGTH
)
name_input.set_text(settings.player_name)

game_over_buttons = []


def init_game_over_buttons():
    global game_over_buttons
    game_over_buttons = []
    
    retry_btn = Button(button_width, button_height, "PLAY AGAIN", "retry")
    retry_btn.set_pos(P_WIDTH // 2 - button_width // 2, P_HEIGHT // 2 + 80)
    game_over_buttons.append(retry_btn)
    
    menu_btn = Button(button_width, button_height, "MAIN MENU", "menu")
    menu_btn.set_pos(P_WIDTH // 2 - button_width // 2, P_HEIGHT // 2 + 80 + button_height + button_spacing)
    game_over_buttons.append(menu_btn)
    
    exit_btn = Button(button_width, button_height, "EXIT", "exit")
    exit_btn.set_pos(P_WIDTH // 2 - button_width // 2, P_HEIGHT // 2 + 80 + 2 * (button_height + button_spacing))
    game_over_buttons.append(exit_btn)


def GoToMenu():
    global current_state
    board.clear()
    current_state = GameState.MENU
    sound_mgr.play_menu_back()

def NewGame():
    global current_state, sinceYUpdate
    settings = get_settings()
    board.set_difficulty(settings.difficulty)
    board.clear()
    Board.can_store = True
    sinceYUpdate = 0
    current_state = GameState.PLAYING
    sound_mgr.play_menu_confirm()

def GetEvents():
    global running, mouse_pos, mouse_buttons, mouse_clicked
    
    mouse_clicked = False
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEMOTION:
            mouse_pos = event.pos
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_buttons = pygame.mouse.get_pressed()
        
        if event.type == pygame.MOUSEBUTTONUP:
            mouse_buttons = (False, False, False)
            mouse_clicked = True
        
        if event.type == pygame.KEYDOWN:
            if event.key in buttons[0]:
                if current_state == GameState.PLAYING:
                    pass
                else:
                    GoToMenu()
            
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
            
            if current_state == GameState.ENTER_NAME:
                name_input.handle_event(event)
        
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


def render_panel(surface, x, y, width, height, title=""):
    pygame.draw.rect(surface, COLOR_UI_BG, (x, y, width, height))
    pygame.draw.rect(surface, COLOR_UI_BORDER, (x, y, width, height), 2)
    
    pygame.draw.line(surface, COLOR_WHITE, (x+2, y+2), (x+width-3, y+2), 1)
    pygame.draw.line(surface, COLOR_WHITE, (x+2, y+2), (x+2, y+height-3), 1)
    
    if title:
        title_font = fonts[15]
        title_surface = title_font.render(title, 1, COLOR_UI_HIGHLIGHT)
        title_x = x + (width - title_surface.get_width()) // 2
        surface.blit(title_surface, (title_x, y - 18))


def render_hud(screen):
    settings = get_settings()
    diff_name = DIFFICULTY_NAMES[settings.difficulty]
    
    left_panel_x = 2 * BLOCKSIZE
    left_panel_y = 2 * BLOCKSIZE
    left_panel_width = 5 * BLOCKSIZE
    left_panel_height = 7 * BLOCKSIZE
    
    render_panel(screen, left_panel_x, left_panel_y, left_panel_width, left_panel_height, "SCORE")
    
    score_font = fonts[30]
    score_text = score_font.render(f"{Board.points:,}", 1, COLOR_UI_HIGHLIGHT)
    screen.blit(score_text, (left_panel_x + 10, left_panel_y + 15))
    
    label_font = fonts[15]
    level_label = label_font.render(f"LEVEL: {Board.level}", 1, COLOR_UI_TEXT)
    screen.blit(level_label, (left_panel_x + 10, left_panel_y + 65))
    
    lines_label = label_font.render(f"LINES: {Board.lines_total}", 1, COLOR_UI_TEXT)
    screen.blit(lines_label, (left_panel_x + 10, left_panel_y + 90))
    
    highscore = pm.get_highscore(settings.difficulty)
    high_label = label_font.render(f"HIGH: {highscore:,}", 1, COLOR_UI_SELECTED)
    screen.blit(high_label, (left_panel_x + 10, left_panel_y + 115))
    
    diff_label = label_font.render(f"MODE: {diff_name}", 1, COLOR_UI_ORANGE)
    screen.blit(diff_label, (left_panel_x + 10, left_panel_y + 140))
    
    if Board.combo_count > 1:
        combo_font = fonts[25]
        combo_text = combo_font.render(f"COMBO x{Board.combo_count}", 1, COLOR_UI_SELECTED)
        combo_x = left_panel_x + (left_panel_width - combo_text.get_width()) // 2
        screen.blit(combo_text, (combo_x, left_panel_y + 170))
    
    if Board.back_to_back > 1:
        b2b_font = fonts[20]
        b2b_text = b2b_font.render(f"B2B x{Board.back_to_back}", 1, COLOR_CYAN)
        b2b_x = left_panel_x + (left_panel_width - b2b_text.get_width()) // 2
        screen.blit(b2b_text, (b2b_x, left_panel_y + 195))
    
    right_panel_x = 18 * BLOCKSIZE
    right_panel_y = 2 * BLOCKSIZE
    right_panel_width = 6 * BLOCKSIZE
    right_panel_height = 15 * BLOCKSIZE
    
    render_panel(screen, right_panel_x, right_panel_y, right_panel_width, right_panel_height, "NEXT")
    
    board.render_next(screen, 19, 3)
    
    hold_panel_y = right_panel_y + right_panel_height + 2 * BLOCKSIZE
    hold_panel_height = 5 * BLOCKSIZE
    
    render_panel(screen, right_panel_x, hold_panel_y, right_panel_width, hold_panel_height, "HOLD")
    
    board.render_stored(screen, 19, hold_panel_y // BLOCKSIZE + 1)
    
    if not Board.can_store:
        disabled_overlay = pygame.Surface((right_panel_width, hold_panel_height), pygame.SRCALPHA)
        disabled_overlay.fill((0, 0, 0, 100))
        screen.blit(disabled_overlay, (right_panel_x, hold_panel_y))


def render_pause_screen(screen):
    overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))
    
    pause_font = fonts[50]
    pause_text = pause_font.render("PAUSED", 1, COLOR_UI_HIGHLIGHT)
    pause_x = (P_WIDTH - pause_text.get_width()) // 2
    pause_y = P_HEIGHT // 2 - 100
    screen.blit(pause_text, (pause_x, pause_y))
    
    instruction_font = fonts[20]
    instruction_text = instruction_font.render("Press P / LSHIFT to continue", 1, COLOR_UI_TEXT)
    instruction_x = (P_WIDTH - instruction_text.get_width()) // 2
    screen.blit(instruction_text, (instruction_x, pause_y + 60))
    
    menu_text = instruction_font.render("Press ESC for Main Menu", 1, COLOR_UI_TEXT_DARK)
    menu_x = (P_WIDTH - menu_text.get_width()) // 2
    screen.blit(menu_text, (menu_x, pause_y + 90))


def render_game_over_screen(screen):
    overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    
    settings = get_settings()
    
    is_highscore = get_leaderboard().is_highscore(Board.points, settings.difficulty)
    
    if is_highscore:
        title_font = fonts[40]
        title_text = title_font.render("NEW HIGH SCORE!", 1, COLOR_UI_SELECTED)
    else:
        title_font = fonts[40]
        title_text = title_font.render("GAME OVER", 1, COLOR_UI_RED)
    
    title_x = (P_WIDTH - title_text.get_width()) // 2
    title_y = P_HEIGHT // 2 - 180
    screen.blit(title_text, (title_x, title_y))
    
    stats_y = title_y + 70
    label_font = fonts[20]
    value_font = fonts[30]
    
    stats = [
        ("FINAL SCORE", f"{Board.points:,}", COLOR_UI_HIGHLIGHT),
        ("LEVEL REACHED", f"{Board.level}", COLOR_UI_TEXT),
        ("LINES CLEARED", f"{Board.lines_total}", COLOR_UI_TEXT),
        ("DIFFICULTY", DIFFICULTY_NAMES[settings.difficulty], COLOR_UI_ORANGE),
    ]
    
    for i, (label, value, color) in enumerate(stats):
        label_text = label_font.render(label, 1, COLOR_UI_TEXT_DARK)
        value_text = value_font.render(value, 1, color)
        
        label_x = (P_WIDTH - label_text.get_width()) // 2
        value_x = (P_WIDTH - value_text.get_width()) // 2
        
        screen.blit(label_text, (label_x, stats_y + i * 60))
        screen.blit(value_text, (value_x, stats_y + i * 60 + 25))
    
    if is_highscore:
        prompt_font = fonts[20]
        prompt_text = prompt_font.render("Enter your name and press ENTER:", 1, COLOR_UI_SELECTED)
        prompt_x = (P_WIDTH - prompt_text.get_width()) // 2
        screen.blit(prompt_text, (prompt_x, stats_y + len(stats) * 60 + 40))
        
        name_input.render(screen)
    else:
        for i, btn in enumerate(game_over_buttons):
            btn.is_hovered(mouse_pos)
            btn.set_selected(False)
            screen.blit(btn.surface, (btn.x, btn.y))


def render_name_input_screen(screen):
    overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLOR_UI_BG)
    screen.blit(overlay, (0, 0))
    
    title_font = fonts[40]
    title_text = title_font.render("ENTER YOUR NAME", 1, COLOR_UI_HIGHLIGHT)
    title_x = (P_WIDTH - title_text.get_width()) // 2
    title_y = P_HEIGHT // 2 - 100
    screen.blit(title_text, (title_x, title_y))
    
    instruction_font = fonts[20]
    instruction_text = instruction_font.render("Use alphanumeric keys, then press ENTER", 1, COLOR_UI_TEXT)
    instruction_x = (P_WIDTH - instruction_text.get_width()) // 2
    screen.blit(instruction_text, (instruction_x, title_y + 50))
    
    name_input.render(screen)
    
    name_font = fonts[15]
    name_text = name_font.render(f"Current: {settings.player_name}", 1, COLOR_UI_TEXT_DARK)
    name_x = (P_WIDTH - name_text.get_width()) // 2
    screen.blit(name_text, (name_x, name_input.y + 70))


def render_playing_screen():
    board.render(screen, 8, 1)
    render_hud(screen)


def render_menu_screen(dt):
    screen.fill(COLOR_UI_BG)
    
    try:
        beard_image = pygame.image.load(os.path.join(os.path.curdir, "assets", "Tetris.png"))
        beard_image.convert()
        screen.blit(beard_image, (P_WIDTH // 2 - beard_image.get_width() // 2, BLOCKSIZE))
    except:
        title_font = fonts[50]
        title_text = title_font.render("TETRIS", 1, COLOR_UI_HIGHLIGHT)
        title_x = (P_WIDTH - title_text.get_width()) // 2
        screen.blit(title_text, (title_x, 2 * BLOCKSIZE))
    
    current_menu = Menu.get_menu(current_state)
    if current_menu:
        menu_x = P_WIDTH // 2 - button_width // 2
        menu_y = 10 * BLOCKSIZE
        current_menu.update(dt)
        current_menu.render(screen, menu_x, menu_y)
    
    version_font = fonts[12]
    version_text = version_font.render("v2.0 ARCADE EDITION", 1, COLOR_UI_TEXT_DARK)
    screen.blit(version_text, (10, P_HEIGHT - 30))


def handle_menu_input():
    global current_state
    
    current_menu = Menu.get_menu(current_state)
    if not current_menu:
        return
    
    up_pressed = InputHandler.rotate_button > 0
    down_pressed = InputHandler.down_button
    accept_pressed = InputHandler.accept_button or InputHandler.drop_button
    back_pressed = InputHandler.reject_button
    
    if up_pressed:
        sound_mgr.play_menu_select()
    if down_pressed:
        sound_mgr.play_menu_select()
    
    result = current_menu.handle_input(
        up=up_pressed,
        down=down_pressed,
        left=False,
        right=False,
        accept=accept_pressed,
        back=back_pressed,
        mouse_pos=mouse_pos,
        mouse_clicked=mouse_clicked
    )
    
    if result is not None:
        if isinstance(result, GameState):
            if result == GameState.EXIT:
                sound_mgr.play_menu_back()
            elif result == GameState.MENU:
                sound_mgr.play_menu_back()
            elif result == GameState.PLAYING:
                sound_mgr.play_menu_confirm()
            else:
                sound_mgr.play_menu_confirm()
            current_state = result
        elif hasattr(result, 'difficulty'):
            settings = get_settings()
            settings.difficulty = result.difficulty
            for btn in current_menu.buttons:
                if hasattr(btn, 'difficulty'):
                    btn.set_selected(btn.difficulty == settings.difficulty)
            save_all()
            sound_mgr.play_menu_confirm()


def handle_game_over_input():
    global current_state
    
    settings = get_settings()
    is_highscore = get_leaderboard().is_highscore(Board.points, settings.difficulty)
    
    if is_highscore:
        if InputHandler.accept_button:
            player_name = name_input.get_text().strip()
            if not player_name:
                player_name = settings.player_name
            
            settings.player_name = player_name
            
            rank, entry = pm.add_score(
                player_name,
                Board.points,
                Board.level,
                Board.lines_total,
                settings.difficulty
            )
            
            save_all()
            
            Menu.reinitialize_settings_menu()
            sound_mgr.play_level_up()
            current_state = GameState.HIGHSCORES
        
        if InputHandler.reject_button:
            sound_mgr.play_menu_back()
            init_game_over_buttons()
            current_state = GameState.MENU
    else:
        for i, btn in enumerate(game_over_buttons):
            if btn.is_hovered(mouse_pos) and mouse_clicked:
                if btn.attribute == "retry":
                    NewGame()
                elif btn.attribute == "menu":
                    GoToMenu()
                elif btn.attribute == "exit":
                    global running
                    running = False
        
        if InputHandler.accept_button:
            NewGame()
        if InputHandler.reject_button:
            GoToMenu()


def handle_name_input():
    global current_state
    
    if InputHandler.accept_button:
        player_name = name_input.get_text().strip()
        if player_name:
            settings = get_settings()
            settings.player_name = player_name
            save_all()
            Menu.reinitialize_settings_menu()
            sound_mgr.play_menu_confirm()
            current_state = GameState.SETTINGS
    
    if InputHandler.reject_button:
        sound_mgr.play_menu_back()
        current_state = GameState.SETTINGS


init_game_over_buttons()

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

    screen.fill(TRANSPARENT)

    if current_state in [GameState.MENU, GameState.DIFFICULTY, GameState.HIGHSCORES, 
                          GameState.INSTRUCTIONS, GameState.SETTINGS]:
        handle_menu_input()
        render_menu_screen(milliseconds)

    elif current_state == GameState.ENTER_NAME:
        name_input.update(milliseconds)
        handle_name_input()
        render_name_input_screen(screen)

    elif current_state == GameState.PLAYING:
        if board.active == None:
            board.create()
            switched = False
            Board.can_store = True
            sinceYUpdate = 0

        if not board.inAnimation:
            if (InputHandler.store_button and not switched and Board.can_store):
                board.store()
                switched = True
                Board.can_store = False
                sound_mgr.play_hold()
                continue
            
            if (sinceYUpdate >= 1.0 / Board.fall_rate):
                board.actIncY()
                sinceYUpdate = 0
            
            if (InputHandler.right_button or InputHandler.left_button):
                board.actMoveX(InputHandler.right_button - InputHandler.left_button)
                sound_mgr.play_move()
            
            if (InputHandler.drop_button):
                board.actDrop()
                sound_mgr.play_drop()
            
            if (InputHandler.down_button):
                board.actIncY()
            
            if (InputHandler.rotate_button != 0):
                board.actRotate(InputHandler.rotate_button)
                sound_mgr.play_rotate()
        
        if (InputHandler.pause_button):
            current_state = GameState.PAUSED
            sound_mgr.play_pause()
            
        if board.gameOver:
            sound_mgr.play_game_over()
            current_state = GameState.PLAYAGAIN

        render_playing_screen()

    elif current_state == GameState.PAUSED:
        render_playing_screen()
        render_pause_screen(screen)
        
        if (InputHandler.pause_button):
            current_state = GameState.PLAYING
            sound_mgr.play_pause()
        
        if (InputHandler.reject_button):
            GoToMenu()

    elif current_state == GameState.PLAYAGAIN:
        render_playing_screen()
        render_game_over_screen(screen)
        handle_game_over_input()

    elif current_state == GameState.EXIT:
        running = False

    pygame.display.flip()

sound_mgr.stop_all()
pygame.quit()
sys.exit()
