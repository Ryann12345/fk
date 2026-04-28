import pygame
from Constants import *
from UIComponents import PixelPanel, PixelButton, render_text, render_text_with_shadow
from DataManager import data_manager
from SoundManager import sound_manager


class GameHUD:
    def __init__(self):
        self.left_panel = PixelPanel(120, 160, 'HOLD')
        self.right_panel = PixelPanel(120, 280, 'NEXT')
        self.info_panel = PixelPanel(120, 200)
        self.combo_flash = 0
        self.combo_flash_duration = 500
    
    def render_hold_panel(self, screen, board, x, y):
        self.left_panel.render(screen, x, y)
        board.render_stored(screen, x + 10, y + 45)
    
    def render_next_panel(self, screen, board, x, y):
        self.right_panel.render(screen, x, y)
        board.render_next(screen, x + 10, y + 45)
    
    def render_info_panel(self, screen, board, x, y):
        self.info_panel.render(screen, x, y)
        
        start_y = y + 15
        
        render_text(screen, 'SCORE', x + 10, start_y, 'small', PIXEL_CYAN)
        score_str = f'{board.points:,}'
        render_text(screen, score_str, x + 10, start_y + 18, 'medium', PIXEL_WHITE)
        
        start_y += 50
        render_text(screen, 'LEVEL', x + 10, start_y, 'small', PIXEL_CYAN)
        level_str = str(board.level)
        render_text(screen, level_str, x + 10, start_y + 18, 'large', PIXEL_YELLOW)
        
        start_y += 50
        render_text(screen, 'LINES', x + 10, start_y, 'small', PIXEL_CYAN)
        lines_str = str(board.lines_total)
        render_text(screen, lines_str, x + 10, start_y + 18, 'medium', PIXEL_WHITE)
        
        if board.combo_length > 1:
            start_y += 50
            combo_str = f'COMBO x{board.combo_length}'
            render_text_with_shadow(screen, combo_str, x + 10, start_y, 'medium', PIXEL_GREEN)
        
        diff_config = DIFFICULTY_CONFIG[board.difficulty]
        render_text(screen, diff_config['name'], x + 60, y - 5, 'small', PIXEL_LIGHT_GRAY, align='center')
    
    def render_playing(self, screen, board):
        left_panel_x = 2 * BLOCKSIZE
        right_panel_x = (WIDTH + 4) * BLOCKSIZE
        
        self.render_hold_panel(screen, board, left_panel_x, BLOCKSIZE)
        self.render_next_panel(screen, board, right_panel_x, BLOCKSIZE)
        self.render_info_panel(screen, board, left_panel_x, 7 * BLOCKSIZE)
    
    def render_paused(self, screen):
        overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        panel = PixelPanel(300, 180, 'PAUSED')
        panel.render(screen, P_WIDTH // 2 - 150, P_HEIGHT // 2 - 90)
        
        render_text(screen, 'Press P or LSHIFT', P_WIDTH // 2, P_HEIGHT // 2 - 20, 'medium', PIXEL_WHITE, align='center')
        render_text(screen, 'to continue', P_WIDTH // 2, P_HEIGHT // 2 + 10, 'small', PIXEL_GRAY, align='center')
        
        render_text(screen, 'Press ESC to return to menu', P_WIDTH // 2, P_HEIGHT // 2 + 50, 'small', PIXEL_LIGHT_GRAY, align='center')


class GameOverScreen:
    def __init__(self):
        self.menu_button = PixelButton(button_width, button_height, 'MAIN MENU', 'menu')
        self.retry_button = PixelButton(button_width, button_height, 'PLAY AGAIN', 'retry')
        self.cursor_pos = 0
        self.buttons = [self.retry_button, self.menu_button]
    
    def move_cursor(self, direction):
        new_pos = (self.cursor_pos + direction) % len(self.buttons)
        if new_pos != self.cursor_pos:
            sound_manager.play_menu_select()
            self.cursor_pos = new_pos
    
    def get_selected_action(self):
        if 0 <= self.cursor_pos < len(self.buttons):
            return self.buttons[self.cursor_pos].action
        return None
    
    def render(self, screen, board, is_high_score=False, rank=0):
        overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        
        panel = PixelPanel(380, 400, 'GAME OVER')
        panel.render(screen, P_WIDTH // 2 - 190, P_HEIGHT // 2 - 200)
        
        start_y = P_HEIGHT // 2 - 150
        
        if is_high_score:
            rank_str = f'NEW HIGH SCORE!'
            render_text_with_shadow(screen, rank_str, P_WIDTH // 2, start_y, 'large', PIXEL_YELLOW, align='center')
            start_y += 40
            
            rank_display = f'Rank: #{rank}' if rank > 0 else ''
            if rank_display:
                render_text(screen, rank_display, P_WIDTH // 2, start_y, 'medium', PIXEL_GREEN, align='center')
                start_y += 35
        else:
            render_text(screen, 'Better luck next time!', P_WIDTH // 2, start_y, 'medium', PIXEL_LIGHT_GRAY, align='center')
            start_y += 45
        
        stats_start_y = start_y + 10
        
        render_text(screen, 'FINAL SCORE', P_WIDTH // 2 - 150, stats_start_y, 'small', PIXEL_CYAN)
        score_str = f'{board.points:,}'
        render_text(screen, score_str, P_WIDTH // 2 + 80, stats_start_y, 'medium', PIXEL_WHITE, align='right')
        
        render_text(screen, 'LEVEL REACHED', P_WIDTH // 2 - 150, stats_start_y + 35, 'small', PIXEL_CYAN)
        level_str = str(board.level)
        render_text(screen, level_str, P_WIDTH // 2 + 80, stats_start_y + 35, 'medium', PIXEL_YELLOW, align='right')
        
        render_text(screen, 'LINES CLEARED', P_WIDTH // 2 - 150, stats_start_y + 70, 'small', PIXEL_CYAN)
        lines_str = str(board.lines_total)
        render_text(screen, lines_str, P_WIDTH // 2 + 80, stats_start_y + 70, 'medium', PIXEL_WHITE, align='right')
        
        diff_config = DIFFICULTY_CONFIG[board.difficulty]
        render_text(screen, f'Difficulty: {diff_config["name"]}', P_WIDTH // 2, stats_start_y + 110, 'small', PIXEL_LIGHT_GRAY, align='center')
        
        button_spacing = button_width + 20
        total_width = len(self.buttons) * button_width + (len(self.buttons) - 1) * 20
        start_x = P_WIDTH // 2 - total_width // 2
        
        for i, button in enumerate(self.buttons):
            button.selected = (i == self.cursor_pos)
            x = start_x + i * button_spacing
            y = P_HEIGHT // 2 + 120
            button.render(screen, x, y)


game_hud = GameHUD()
game_over_screen = GameOverScreen()
