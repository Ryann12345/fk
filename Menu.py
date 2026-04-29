import pygame
from Constants import *
from button import Button, ToggleButton, fonts
from UserProfiles import get_settings, get_leaderboard, save_all, get_profile_manager


class MenuScreen:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.buttons = []
        self.labels = []
        self._selected_index = 0
        self._initialized = False
    
    def initialize(self):
        pass
    
    def update(self, dt):
        pass
    
    def handle_input(self, up=False, down=False, left=False, right=False, 
                     accept=False, back=False, mouse_pos=None, mouse_clicked=False):
        button_count = len(self.buttons)
        
        if mouse_pos:
            for i, btn in enumerate(self.buttons):
                if btn.is_hovered(mouse_pos):
                    self._selected_index = i
                    break
        
        if mouse_clicked and mouse_pos:
            for btn in self.buttons:
                if btn.is_hovered(mouse_pos):
                    if hasattr(btn, 'on_click'):
                        return btn.on_click()
                    if btn.attribute:
                        return btn.attribute
                    if isinstance(btn, ToggleButton):
                        btn.toggle()
                        return None
        
        if up and button_count > 0:
            self._selected_index = (self._selected_index - 1) % button_count
        elif down and button_count > 0:
            self._selected_index = (self._selected_index + 1) % button_count
        
        for i, btn in enumerate(self.buttons):
            btn.set_selected(i == self._selected_index)
        
        if accept and button_count > 0:
            selected_btn = self.buttons[self._selected_index]
            if hasattr(selected_btn, 'on_click'):
                return selected_btn.on_click()
            if hasattr(selected_btn, 'difficulty'):
                return selected_btn
            if selected_btn.attribute:
                return selected_btn.attribute
        
        if back:
            return GameState.MENU if self.parent is None else self.parent
        
        return None
    
    def render(self, screen, x, y):
        for i, label in enumerate(self.labels):
            label.render(screen, x, y + i * 40)
        
        for i, btn in enumerate(self.buttons):
            btn_x = x
            btn_y = y + len(self.labels) * 40 + i * (button_height + button_spacing)
            btn.set_pos(btn_x, btn_y)
            screen.blit(btn.surface, (btn_x, btn_y))


class MainMenu(MenuScreen):
    def __init__(self):
        super().__init__("MAIN")
    
    def initialize(self):
        self.buttons = []
        
        start_btn = Button(button_width, button_height, "START GAME", GameState.PLAYING)
        self.buttons.append(start_btn)
        
        diff_btn = Button(button_width, button_height, "DIFFICULTY", GameState.DIFFICULTY)
        self.buttons.append(diff_btn)
        
        score_btn = Button(button_width, button_height, "HIGHSCORES", GameState.HIGHSCORES)
        self.buttons.append(score_btn)
        
        help_btn = Button(button_width, button_height, "HOW TO PLAY", GameState.INSTRUCTIONS)
        self.buttons.append(help_btn)
        
        settings_btn = Button(button_width, button_height, "SETTINGS", GameState.SETTINGS)
        self.buttons.append(settings_btn)
        
        exit_btn = Button(button_width, button_height, "EXIT", GameState.EXIT)
        self.buttons.append(exit_btn)
        
        self._selected_index = 0


class DifficultyMenu(MenuScreen):
    def __init__(self):
        super().__init__("DIFFICULTY", GameState.MENU)
    
    def initialize(self):
        self.buttons = []
        settings = get_settings()
        
        for diff in [Difficulty.EASY, Difficulty.NORMAL, Difficulty.HARD, Difficulty.LUNATIC]:
            name = DIFFICULTY_NAMES[diff]
            btn = Button(button_width, button_height, name, None)
            btn.difficulty = diff
            btn.set_selected(settings.difficulty == diff)
            self.buttons.append(btn)
        
        back_btn = Button(button_width, button_height, "BACK", GameState.MENU)
        self.buttons.append(back_btn)
        
        self._selected_index = 0
    
    def handle_input(self, up=False, down=False, left=False, right=False, 
                     accept=False, back=False, mouse_pos=None, mouse_clicked=False):
        if mouse_pos:
            for i, btn in enumerate(self.buttons):
                if btn.is_hovered(mouse_pos):
                    self._selected_index = i
                    break
        
        if mouse_clicked and mouse_pos:
            for btn in self.buttons:
                if btn.is_hovered(mouse_pos):
                    if hasattr(btn, 'difficulty'):
                        settings = get_settings()
                        settings.difficulty = btn.difficulty
                        for b in self.buttons:
                            if hasattr(b, 'difficulty'):
                                b.set_selected(b.difficulty == settings.difficulty)
                        save_all()
                        return None
                    elif btn.attribute:
                        return btn.attribute
        
        if up and len(self.buttons) > 0:
            self._selected_index = (self._selected_index - 1) % len(self.buttons)
        elif down and len(self.buttons) > 0:
            self._selected_index = (self._selected_index + 1) % len(self.buttons)
        
        for i, btn in enumerate(self.buttons):
            btn.set_selected(i == self._selected_index)
        
        if accept:
            selected_btn = self.buttons[self._selected_index]
            if hasattr(selected_btn, 'difficulty'):
                settings = get_settings()
                settings.difficulty = selected_btn.difficulty
                for btn in self.buttons:
                    if hasattr(btn, 'difficulty'):
                        btn.set_selected(btn.difficulty == settings.difficulty)
                save_all()
                return None
            elif selected_btn.attribute:
                return selected_btn.attribute
        
        if back:
            return self.parent
        
        return None


class HighscoreMenu(MenuScreen):
    def __init__(self):
        super().__init__("HIGHSCORES", GameState.MENU)
        self._current_diff = Difficulty.NORMAL
        self._entries = []
    
    def initialize(self):
        self.buttons = []
        self._update_entries()
        
        for diff in [Difficulty.EASY, Difficulty.NORMAL, Difficulty.HARD, Difficulty.LUNATIC]:
            name = DIFFICULTY_NAMES[diff]
            btn = Button(button_width // 2 - 10, button_height, name, None)
            btn.difficulty = diff
            btn.set_selected(diff == self._current_diff)
            self.buttons.append(btn)
        
        back_btn = Button(button_width, button_height, "BACK", GameState.MENU)
        self.buttons.append(back_btn)
        
        self._selected_index = 0
    
    def _update_entries(self):
        leaderboard = get_leaderboard()
        self._entries = leaderboard.get_by_difficulty(self._current_diff)
    
    def handle_input(self, up=False, down=False, left=False, right=False, 
                     accept=False, back=False, mouse_pos=None, mouse_clicked=False):
        if mouse_pos:
            for i, btn in enumerate(self.buttons):
                if btn.is_hovered(mouse_pos):
                    self._selected_index = i
                    break
        
        if mouse_clicked and mouse_pos:
            for btn in self.buttons:
                if btn.is_hovered(mouse_pos):
                    if hasattr(btn, 'difficulty'):
                        self._current_diff = btn.difficulty
                        for b in self.buttons:
                            if hasattr(b, 'difficulty'):
                                b.set_selected(b.difficulty == self._current_diff)
                        self._update_entries()
                        return None
                    elif btn.attribute:
                        return btn.attribute
        
        if up and len(self.buttons) > 0:
            self._selected_index = (self._selected_index - 1) % len(self.buttons)
        elif down and len(self.buttons) > 0:
            self._selected_index = (self._selected_index + 1) % len(self.buttons)
        
        for i, btn in enumerate(self.buttons):
            btn.set_selected(i == self._selected_index)
        
        if accept:
            selected_btn = self.buttons[self._selected_index]
            if hasattr(selected_btn, 'difficulty'):
                self._current_diff = selected_btn.difficulty
                for btn in self.buttons:
                    if hasattr(btn, 'difficulty'):
                        btn.set_selected(btn.difficulty == self._current_diff)
                self._update_entries()
                return None
            elif selected_btn.attribute:
                return selected_btn.attribute
        
        if back:
            return self.parent
        
        return None
    
    def render(self, screen, x, y):
        diff_x = x
        diff_y = y
        for i, btn in enumerate(self.buttons):
            if hasattr(btn, 'difficulty'):
                btn_x = diff_x + i * (button_width // 2)
                btn_y = diff_y
                btn.set_pos(btn_x, btn_y)
                screen.blit(btn.surface, (btn_x, btn_y))
        
        table_y = diff_y + button_height + 20
        
        header_font = fonts[20]
        rank_header = header_font.render("#", 1, COLOR_UI_HIGHLIGHT)
        name_header = header_font.render("NAME", 1, COLOR_UI_HIGHLIGHT)
        score_header = header_font.render("SCORE", 1, COLOR_UI_HIGHLIGHT)
        level_header = header_font.render("LV", 1, COLOR_UI_HIGHLIGHT)
        lines_header = header_font.render("LINES", 1, COLOR_UI_HIGHLIGHT)
        
        screen.blit(rank_header, (x, table_y))
        screen.blit(name_header, (x + 60, table_y))
        screen.blit(score_header, (x + 220, table_y))
        screen.blit(level_header, (x + 340, table_y))
        screen.blit(lines_header, (x + 390, table_y))
        
        pygame.draw.line(screen, COLOR_UI_BORDER, 
                        (x, table_y + 25), (x + 480, table_y + 25), 1)
        
        entry_font = fonts[15]
        for i, entry in enumerate(self._entries[:10]):
            row_y = table_y + 35 + i * 25
            
            rank_color = COLOR_UI_SELECTED if i < 3 else COLOR_UI_TEXT
            rank_text = entry_font.render(f"{i+1}", 1, rank_color)
            screen.blit(rank_text, (x + 10, row_y))
            
            name_text = entry_font.render(entry.name, 1, COLOR_UI_TEXT)
            screen.blit(name_text, (x + 60, row_y))
            
            score_text = entry_font.render(f"{entry.score:,}", 1, COLOR_UI_HIGHLIGHT)
            screen.blit(score_text, (x + 220, row_y))
            
            level_text = entry_font.render(f"{entry.level}", 1, COLOR_UI_TEXT_DARK)
            screen.blit(level_text, (x + 340, row_y))
            
            lines_text = entry_font.render(f"{entry.lines}", 1, COLOR_UI_TEXT_DARK)
            screen.blit(lines_text, (x + 390, row_y))
        
        if not self._entries:
            no_scores = entry_font.render("NO SCORES YET", 1, COLOR_UI_TEXT_DARK)
            screen.blit(no_scores, (x + 150, table_y + 60))
        
        for btn in self.buttons:
            if not hasattr(btn, 'difficulty'):
                btn_x = x + button_width // 2
                btn_y = diff_y + 350
                btn.set_pos(btn_x, btn_y)
                screen.blit(btn.surface, (btn_x, btn_y))


class InstructionsMenu(MenuScreen):
    def __init__(self):
        super().__init__("INSTRUCTIONS", GameState.MENU)
    
    def initialize(self):
        self.buttons = []
        
        back_btn = Button(button_width, button_height, "BACK", GameState.MENU)
        self.buttons.append(back_btn)
        
        self._selected_index = 0
    
    def render(self, screen, x, y):
        title_font = fonts[30]
        header_font = fonts[20]
        text_font = fonts[15]
        
        title = title_font.render("HOW TO PLAY", 1, COLOR_UI_HIGHLIGHT)
        screen.blit(title, (x + 50, y))
        
        control_y = y + 60
        control_title = header_font.render("CONTROLS", 1, COLOR_UI_SELECTED)
        screen.blit(control_title, (x, control_y))
        
        controls = [
            ("LEFT / RIGHT", "Move Piece"),
            ("DOWN", "Soft Drop"),
            ("SPACE", "Hard Drop"),
            ("UP / X", "Rotate Clockwise"),
            ("Z", "Rotate Counter-Clockwise"),
            ("C / RSHIFT", "Hold / Swap Piece"),
            ("P / LSHIFT", "Pause Game"),
            ("Y / ENTER", "Accept"),
            ("N / BACKSPACE", "Cancel / Back"),
        ]
        
        key_x = x
        desc_x = x + 200
        for i, (key, desc) in enumerate(controls):
            row_y = control_y + 40 + i * 22
            key_text = text_font.render(key, 1, COLOR_UI_HIGHLIGHT)
            desc_text = text_font.render(desc, 1, COLOR_UI_TEXT)
            screen.blit(key_text, (key_x, row_y))
            screen.blit(desc_text, (desc_x, row_y))
        
        scoring_y = control_y + 40 + len(controls) * 22 + 30
        scoring_title = header_font.render("SCORING", 1, COLOR_UI_SELECTED)
        screen.blit(scoring_title, (x, scoring_y))
        
        scoring = [
            ("Single", "100 x Level"),
            ("Double", "300 x Level"),
            ("Triple", "500 x Level"),
            ("Tetris", "800 x Level"),
            ("T-Spin", "1200 x Level"),
            ("Combo", "50 x Combo x Level"),
            ("Soft Drop", "1 per cell"),
            ("Hard Drop", "2 per cell"),
            ("Back-to-Back", "+50% bonus"),
        ]
        
        for i, (name, score) in enumerate(scoring):
            row_y = scoring_y + 40 + i * 22
            name_text = text_font.render(name, 1, COLOR_UI_HIGHLIGHT)
            score_text = text_font.render(score, 1, COLOR_UI_TEXT)
            screen.blit(name_text, (key_x, row_y))
            screen.blit(score_text, (desc_x, row_y))
        
        for btn in self.buttons:
            btn_x = x
            btn_y = scoring_y + 40 + len(scoring) * 22 + 30
            btn.set_pos(btn_x, btn_y)
            screen.blit(btn.surface, (btn_x, btn_y))


class SettingsMenu(MenuScreen):
    def __init__(self):
        super().__init__("SETTINGS", GameState.MENU)
    
    def initialize(self):
        self.buttons = []
        settings = get_settings()
        
        sound_btn = ToggleButton(button_width, button_height, "SOUND", "ON", "OFF", settings.sound_enabled)
        self.buttons.append(sound_btn)
        
        music_btn = ToggleButton(button_width, button_height, "MUSIC", "ON", "OFF", settings.music_enabled)
        self.buttons.append(music_btn)
        
        name_btn = Button(button_width, button_height, f"NAME: {settings.player_name}", GameState.ENTER_NAME)
        self.buttons.append(name_btn)
        
        back_btn = Button(button_width, button_height, "BACK", GameState.MENU)
        self.buttons.append(back_btn)
        
        self._selected_index = 0
    
    def handle_input(self, up=False, down=False, left=False, right=False, 
                     accept=False, back=False, mouse_pos=None, mouse_clicked=False):
        if mouse_pos:
            for i, btn in enumerate(self.buttons):
                if btn.is_hovered(mouse_pos):
                    self._selected_index = i
                    break
        
        if mouse_clicked and mouse_pos:
            for btn in self.buttons:
                if btn.is_hovered(mouse_pos):
                    if isinstance(btn, ToggleButton):
                        btn.toggle()
                        settings = get_settings()
                        if btn.label == "SOUND":
                            settings.sound_enabled = btn.is_on
                        elif btn.label == "MUSIC":
                            settings.music_enabled = btn.is_on
                        save_all()
                        return None
                    elif btn.attribute:
                        return btn.attribute
        
        if up and len(self.buttons) > 0:
            self._selected_index = (self._selected_index - 1) % len(self.buttons)
        elif down and len(self.buttons) > 0:
            self._selected_index = (self._selected_index + 1) % len(self.buttons)
        
        for i, btn in enumerate(self.buttons):
            btn.set_selected(i == self._selected_index)
        
        if accept:
            selected_btn = self.buttons[self._selected_index]
            if isinstance(selected_btn, ToggleButton):
                selected_btn.toggle()
                settings = get_settings()
                if selected_btn.label == "SOUND":
                    settings.sound_enabled = selected_btn.is_on
                elif selected_btn.label == "MUSIC":
                    settings.music_enabled = selected_btn.is_on
                save_all()
                return None
            elif selected_btn.attribute:
                return selected_btn.attribute
        
        if back:
            return self.parent
        
        return None


_main_menu = None
_difficulty_menu = None
_highscore_menu = None
_instructions_menu = None
_settings_menu = None


def get_menu(state):
    global _main_menu, _difficulty_menu, _highscore_menu, _instructions_menu, _settings_menu
    
    if state == GameState.MENU:
        if _main_menu is None:
            _main_menu = MainMenu()
        if not _main_menu._initialized:
            _main_menu.initialize()
            _main_menu._initialized = True
        return _main_menu
    
    elif state == GameState.DIFFICULTY:
        if _difficulty_menu is None:
            _difficulty_menu = DifficultyMenu()
        if not _difficulty_menu._initialized:
            _difficulty_menu.initialize()
            _difficulty_menu._initialized = True
        return _difficulty_menu
    
    elif state == GameState.HIGHSCORES:
        if _highscore_menu is None:
            _highscore_menu = HighscoreMenu()
        if not _highscore_menu._initialized:
            _highscore_menu.initialize()
            _highscore_menu._initialized = True
        return _highscore_menu
    
    elif state == GameState.INSTRUCTIONS:
        if _instructions_menu is None:
            _instructions_menu = InstructionsMenu()
        if not _instructions_menu._initialized:
            _instructions_menu.initialize()
            _instructions_menu._initialized = True
        return _instructions_menu
    
    elif state == GameState.SETTINGS:
        if _settings_menu is None:
            _settings_menu = SettingsMenu()
        if not _settings_menu._initialized:
            _settings_menu.initialize()
            _settings_menu._initialized = True
        return _settings_menu
    
    return None


def reinitialize_settings_menu():
    global _settings_menu
    _settings_menu = None
