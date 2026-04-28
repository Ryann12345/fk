import pygame
from Constants import *
from UIComponents import PixelButton, PixelPanel, render_text, render_text_with_shadow, PIXEL_FONTS
from DataManager import data_manager
from SoundManager import sound_manager


class MenuSystem:
    def __init__(self):
        self.current_submenu = 'main'
        self.cursor_pos = 0
        self.previous_state = None
        
        self._init_main_menu()
        self._init_difficulty_menu()
        self._init_leaderboard_menu()
        self._init_settings_menu()
        self._init_how_to_play()
        
        self.leaderboard_difficulty = data_manager.settings.default_difficulty
        self.temp_nickname = list(data_manager.settings.last_nickname.ljust(MAX_NICKNAME_LENGTH))
        self.nickname_cursor = 0
    
    def _init_main_menu(self):
        self.main_menu_items = [
            PixelButton(button_width, button_height, 'START GAME', GameState.DIFFICULTY),
            PixelButton(button_width, button_height, 'LEADERBOARD', GameState.LEADERBOARD),
            PixelButton(button_width, button_height, 'HOW TO PLAY', GameState.HOW_TO_PLAY),
            PixelButton(button_width, button_height, 'SETTINGS', GameState.SETTINGS),
            PixelButton(button_width, button_height, 'EXIT', GameState.EXIT)
        ]
        self.main_menu_count = len(self.main_menu_items)
    
    def _init_difficulty_menu(self):
        self.difficulty_items = [
            PixelButton(button_width, button_height, 'EASY', Difficulty.EASY),
            PixelButton(button_width, button_height, 'NORMAL', Difficulty.NORMAL),
            PixelButton(button_width, button_height, 'HARD', Difficulty.HARD),
            PixelButton(button_width, button_height, 'EXTREME', Difficulty.EXTREME),
            PixelButton(button_width, button_height, 'BACK', 'back')
        ]
        self.difficulty_count = len(self.difficulty_items)
    
    def _init_leaderboard_menu(self):
        self.leaderboard_tabs = [
            PixelButton(130, 40, 'EASY', Difficulty.EASY, font_key='medium'),
            PixelButton(130, 40, 'NORMAL', Difficulty.NORMAL, font_key='medium'),
            PixelButton(130, 40, 'HARD', Difficulty.HARD, font_key='medium'),
            PixelButton(130, 40, 'EXTREME', Difficulty.EXTREME, font_key='medium')
        ]
        
        self.leaderboard_menu_items = [
            PixelButton(button_width, button_height, 'BACK', 'back')
        ]
        self.leaderboard_menu_count = len(self.leaderboard_menu_items)
    
    def _init_settings_menu(self):
        self.settings_items = [
            PixelButton(button_width, button_height, 'SOUND: ON', 'toggle_sound'),
            PixelButton(button_width, button_height, 'DEFAULT DIFFICULTY', 'default_diff'),
            PixelButton(button_width, button_height, 'BACK', 'back')
        ]
        self.settings_count = len(self.settings_items)
        self.default_diff_cursor = list(Difficulty).index(data_manager.settings.default_difficulty)
    
    def _init_how_to_play(self):
        self.how_to_play_items = [
            PixelButton(button_width, button_height, 'BACK', 'back')
        ]
        self.how_to_play_count = len(self.how_to_play_items)
    
    def update_settings_buttons(self):
        sound_status = 'ON' if sound_manager.enabled else 'OFF'
        self.settings_items[0] = PixelButton(button_width, button_height, f'SOUND: {sound_status}', 'toggle_sound')
    
    def move_cursor(self, direction):
        max_pos = self._get_current_menu_count() - 1
        new_pos = self.cursor_pos + direction
        
        if new_pos < 0:
            new_pos = max_pos
        elif new_pos > max_pos:
            new_pos = 0
        
        if new_pos != self.cursor_pos:
            sound_manager.play_menu_select()
            self.cursor_pos = new_pos
    
    def move_leaderboard_tab(self, direction):
        current_idx = list(Difficulty).index(self.leaderboard_difficulty)
        new_idx = (current_idx + direction) % len(Difficulty)
        self.leaderboard_difficulty = list(Difficulty)[new_idx]
        sound_manager.play_menu_select()
    
    def _get_current_menu_count(self):
        if self.current_submenu == 'main':
            return self.main_menu_count
        elif self.current_submenu == 'difficulty':
            return self.difficulty_count
        elif self.current_submenu == 'leaderboard':
            return self.leaderboard_menu_count
        elif self.current_submenu == 'settings':
            return self.settings_count
        elif self.current_submenu == 'how_to_play':
            return self.how_to_play_count
        elif self.current_submenu == 'default_diff':
            return len(Difficulty)
        return 0
    
    def _get_current_items(self):
        if self.current_submenu == 'main':
            return self.main_menu_items
        elif self.current_submenu == 'difficulty':
            return self.difficulty_items
        elif self.current_submenu == 'leaderboard':
            return self.leaderboard_menu_items
        elif self.current_submenu == 'settings':
            return self.settings_items
        elif self.current_submenu == 'how_to_play':
            return self.how_to_play_items
        elif self.current_submenu == 'default_diff':
            return []
        return []
    
    def get_selected_action(self):
        items = self._get_current_items()
        if 0 <= self.cursor_pos < len(items):
            return items[self.cursor_pos].action
        return None
    
    def enter_submenu(self, submenu_name):
        self.previous_state = self.current_submenu
        self.current_submenu = submenu_name
        self.cursor_pos = 0
    
    def go_back(self):
        if self.current_submenu == 'main':
            return None
        
        if self.current_submenu in ['difficulty', 'leaderboard', 'settings', 'how_to_play', 'default_diff']:
            self.current_submenu = 'main'
            self.cursor_pos = 0
            return GameState.MENU
        
        return GameState.MENU
    
    def update_nickname(self, char):
        if char and len(char) == 1 and char.isalnum():
            if self.nickname_cursor < MAX_NICKNAME_LENGTH:
                self.temp_nickname[self.nickname_cursor] = char.upper()
                if self.nickname_cursor < MAX_NICKNAME_LENGTH - 1:
                    self.nickname_cursor += 1
    
    def delete_nickname_char(self):
        if self.nickname_cursor > 0:
            self.nickname_cursor -= 1
            self.temp_nickname[self.nickname_cursor] = ' '
    
    def move_nickname_cursor(self, direction):
        new_cursor = self.nickname_cursor + direction
        if 0 <= new_cursor < MAX_NICKNAME_LENGTH:
            self.nickname_cursor = new_cursor
    
    def get_final_nickname(self):
        nickname = ''.join(self.temp_nickname).strip()
        if not nickname:
            nickname = 'PLAYER'
        data_manager.settings.last_nickname = nickname
        data_manager.save_settings()
        return nickname
    
    def render_title(self, screen):
        title_text = 'TETRIS'
        x = P_WIDTH // 2
        y = 60
        
        render_text_with_shadow(screen, title_text, x, y, 'title', PIXEL_CYAN, align='center')
        
        subtitle = 'ARCADE EDITION'
        render_text(screen, subtitle, x, y + 50, 'medium', PIXEL_LIGHT_GRAY, align='center')
    
    def render_menu_items(self, screen, items, start_x, start_y):
        for i, item in enumerate(items):
            item.selected = (i == self.cursor_pos)
            y = start_y + i * (button_height + button_margin)
            item.render(screen, start_x, y)
    
    def render_main(self, screen):
        self.render_title(screen)
        
        start_x = P_WIDTH // 2 - button_width // 2
        start_y = 180
        self.render_menu_items(screen, self.main_menu_items, start_x, start_y)
        
        self._render_version(screen)
    
    def render_difficulty(self, screen):
        title = 'SELECT DIFFICULTY'
        render_text_with_shadow(screen, title, P_WIDTH // 2, 80, 'large', PIXEL_WHITE, align='center')
        
        for i, diff in enumerate(Difficulty):
            config = DIFFICULTY_CONFIG[diff]
            y = 140 + i * 70
            
            button = self.difficulty_items[i]
            button.selected = (i == self.cursor_pos)
            x = P_WIDTH // 2 - button_width // 2
            button.render(screen, x, y)
            
            if i == self.cursor_pos:
                desc_y = y + button_height + 5
                desc = f'Speed: {config["start_speed"]:.1f}x | Score x{config["score_multiplier"]}'
                render_text(screen, desc, P_WIDTH // 2, desc_y, 'small', PIXEL_LIGHT_GRAY, align='center')
        
        back_button = self.difficulty_items[-1]
        back_button.selected = (self.cursor_pos == self.difficulty_count - 1)
        back_x = P_WIDTH // 2 - button_width // 2
        back_y = 140 + (len(Difficulty)) * 70
        back_button.render(screen, back_x, back_y)
    
    def render_leaderboard(self, screen):
        title = 'LEADERBOARD'
        render_text_with_shadow(screen, title, P_WIDTH // 2, 50, 'large', PIXEL_WHITE, align='center')
        
        tab_start_x = P_WIDTH // 2 - (130 * 4 + 15 * 3) // 2
        for i, tab in enumerate(self.leaderboard_tabs):
            diff = list(Difficulty)[i]
            tab.selected = (diff == self.leaderboard_difficulty)
            tab.render(screen, tab_start_x + i * (130 + 15), 100)
        
        panel = PixelPanel(380, 320)
        panel.render(screen, P_WIDTH // 2 - 190, 160)
        
        leaderboard = data_manager.get_leaderboard(self.leaderboard_difficulty)
        
        header_y = 175
        render_text(screen, 'RANK', P_WIDTH // 2 - 160, header_y, 'medium', PIXEL_CYAN)
        render_text(screen, 'NAME', P_WIDTH // 2 - 60, header_y, 'medium', PIXEL_CYAN)
        render_text(screen, 'SCORE', P_WIDTH // 2 + 80, header_y, 'medium', PIXEL_CYAN, align='right')
        
        for i, entry in enumerate(leaderboard):
            y = header_y + 35 + i * 28
            
            rank_color = PIXEL_YELLOW if i < 3 else PIXEL_WHITE
            rank_text = f'{i+1:2d}.'
            render_text(screen, rank_text, P_WIDTH // 2 - 160, y, 'small', rank_color)
            
            name_text = entry.nickname[:MAX_NICKNAME_LENGTH]
            render_text(screen, name_text, P_WIDTH // 2 - 60, y, 'small', PIXEL_WHITE)
            
            score_text = f'{entry.score:8,d}'
            render_text(screen, score_text, P_WIDTH // 2 + 80, y, 'small', PIXEL_GREEN, align='right')
        
        if not leaderboard:
            render_text(screen, 'NO SCORES YET', P_WIDTH // 2, 280, 'medium', PIXEL_GRAY, align='center')
        
        back_button = self.leaderboard_menu_items[0]
        back_button.selected = (self.cursor_pos == 0)
        back_x = P_WIDTH // 2 - button_width // 2
        back_y = 500
        back_button.render(screen, back_x, back_y)
        
        hint = 'LEFT/RIGHT to change difficulty'
        render_text(screen, hint, P_WIDTH // 2, 560, 'small', PIXEL_GRAY, align='center')
    
    def render_settings(self, screen):
        title = 'SETTINGS'
        render_text_with_shadow(screen, title, P_WIDTH // 2, 80, 'large', PIXEL_WHITE, align='center')
        
        start_x = P_WIDTH // 2 - button_width // 2
        start_y = 150
        
        self.update_settings_buttons()
        
        for i, item in enumerate(self.settings_items):
            item.selected = (i == self.cursor_pos)
            y = start_y + i * (button_height + button_margin)
            item.render(screen, start_x, y)
        
        if self.current_submenu == 'default_diff':
            self._render_default_diff_selector(screen)
    
    def _render_default_diff_selector(self, screen):
        overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        panel = PixelPanel(300, 250, 'DEFAULT DIFFICULTY')
        panel.render(screen, P_WIDTH // 2 - 150, P_HEIGHT // 2 - 125)
        
        for i, diff in enumerate(Difficulty):
            config = DIFFICULTY_CONFIG[diff]
            y = P_HEIGHT // 2 - 70 + i * 45
            
            is_selected = (i == self.default_diff_cursor)
            is_current = (diff == data_manager.settings.default_difficulty)
            
            color = PIXEL_CYAN if is_selected else (PIXEL_YELLOW if is_current else PIXEL_WHITE)
            prefix = '> ' if is_selected else ('* ' if is_current else '  ')
            
            render_text(screen, prefix + config['name'], P_WIDTH // 2, y, 'medium', color, align='center')
        
        hint = 'ENTER to confirm, ESC to cancel'
        render_text(screen, hint, P_WIDTH // 2, P_HEIGHT // 2 + 80, 'small', PIXEL_GRAY, align='center')
    
    def render_how_to_play(self, screen):
        title = 'HOW TO PLAY'
        render_text_with_shadow(screen, title, P_WIDTH // 2, 50, 'large', PIXEL_WHITE, align='center')
        
        panel = PixelPanel(420, 380)
        panel.render(screen, P_WIDTH // 2 - 210, 100)
        
        controls = [
            ('LEFT/RIGHT ARROWS', 'Move piece'),
            ('UP ARROW / X', 'Rotate clockwise'),
            ('Z', 'Rotate counter-clockwise'),
            ('DOWN ARROW', 'Soft drop'),
            ('SPACE', 'Hard drop'),
            ('C / RSHIFT', 'Hold/Swap piece'),
            ('LSHIFT / P', 'Pause game'),
            ('ESC', 'Return to menu'),
        ]
        
        start_y = 120
        for i, (key, action) in enumerate(controls):
            y = start_y + i * 40
            
            render_text(screen, key, P_WIDTH // 2 - 180, y, 'small', PIXEL_CYAN)
            render_text(screen, action, P_WIDTH // 2 - 20, y, 'small', PIXEL_WHITE)
        
        scoring_title = 'SCORING'
        render_text(screen, scoring_title, P_WIDTH // 2, start_y + len(controls) * 40 + 20, 'medium', PIXEL_YELLOW, align='center')
        
        scoring = [
            ('1 Line', '100 x Level'),
            ('2 Lines', '300 x Level'),
            ('3 Lines', '500 x Level'),
            ('Tetris (4)', '800 x Level'),
            ('Combo', '+50 x Combo x Level'),
        ]
        
        scoring_y = start_y + len(controls) * 40 + 50
        for i, (lines, points) in enumerate(scoring):
            y = scoring_y + i * 25
            render_text(screen, lines, P_WIDTH // 2 - 150, y, 'small', PIXEL_GREEN)
            render_text(screen, points, P_WIDTH // 2 + 20, y, 'small', PIXEL_WHITE)
        
        back_button = self.how_to_play_items[0]
        back_button.selected = (self.cursor_pos == 0)
        back_x = P_WIDTH // 2 - button_width // 2
        back_y = 500
        back_button.render(screen, back_x, back_y)
    
    def render_nickname_input(self, screen, final_score):
        overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        
        panel = PixelPanel(400, 280, 'NEW HIGH SCORE!')
        panel.render(screen, P_WIDTH // 2 - 200, P_HEIGHT // 2 - 140)
        
        score_text = f'SCORE: {final_score:,}'
        render_text_with_shadow(screen, score_text, P_WIDTH // 2, P_HEIGHT // 2 - 70, 'large', PIXEL_YELLOW, align='center')
        
        name_hint = 'ENTER YOUR NAME:'
        render_text(screen, name_hint, P_WIDTH // 2, P_HEIGHT // 2 - 20, 'medium', PIXEL_WHITE, align='center')
        
        name_box_x = P_WIDTH // 2 - 150
        name_box_y = P_HEIGHT // 2 + 10
        name_box_w = 300
        name_box_h = 50
        
        pygame.draw.rect(screen, PIXEL_DARK, (name_box_x, name_box_y, name_box_w, name_box_h))
        pygame.draw.rect(screen, PIXEL_CYAN, (name_box_x, name_box_y, name_box_w, name_box_h), 3)
        
        char_width = name_box_w // MAX_NICKNAME_LENGTH
        for i in range(MAX_NICKNAME_LENGTH):
            char_x = name_box_x + i * char_width + char_width // 2
            
            if i == self.nickname_cursor:
                cursor_rect = (name_box_x + i * char_width + 2, name_box_y + 2, char_width - 4, name_box_h - 4)
                pygame.draw.rect(screen, PIXEL_CYAN, cursor_rect, 2)
            
            char = self.temp_nickname[i]
            if char != ' ':
                render_text(screen, char, char_x, name_box_y + 10, 'large', PIXEL_WHITE, align='center')
        
        hint = 'Type name | LEFT/RIGHT to move | ENTER to confirm'
        render_text(screen, hint, P_WIDTH // 2, P_HEIGHT // 2 + 80, 'small', PIXEL_GRAY, align='center')
    
    def _render_version(self, screen):
        version = 'v2.0 ARCADE'
        render_text(screen, version, P_WIDTH - 10, P_HEIGHT - 25, 'small', PIXEL_GRAY, align='right')


menu_system = MenuSystem()
