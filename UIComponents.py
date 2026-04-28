import pygame
from Constants import *

pygame.font.init()

PIXEL_FONTS = {
    'small': None,
    'medium': None,
    'large': None,
    'title': None
}


def init_fonts():
    try:
        PIXEL_FONTS['small'] = pygame.font.Font(pygame.font.get_default_font(), 14)
        PIXEL_FONTS['medium'] = pygame.font.Font(pygame.font.get_default_font(), 20)
        PIXEL_FONTS['large'] = pygame.font.Font(pygame.font.get_default_font(), 28)
        PIXEL_FONTS['title'] = pygame.font.Font(pygame.font.get_default_font(), 42)
    except:
        PIXEL_FONTS['small'] = pygame.font.SysFont('courier', 14)
        PIXEL_FONTS['medium'] = pygame.font.SysFont('courier', 20)
        PIXEL_FONTS['large'] = pygame.font.SysFont('courier', 28)
        PIXEL_FONTS['title'] = pygame.font.SysFont('courier', 42)


init_fonts()


def render_text(screen, text, x, y, font_key='medium', color=PIXEL_WHITE, align='left'):
    font = PIXEL_FONTS[font_key]
    text_surface = font.render(text, False, color)
    
    if align == 'center':
        x -= text_surface.get_width() // 2
    elif align == 'right':
        x -= text_surface.get_width()
    
    screen.blit(text_surface, (x, y))
    return text_surface.get_rect(x=x, y=y)


def render_text_with_shadow(screen, text, x, y, font_key='medium', color=PIXEL_WHITE, 
                             shadow_color=PIXEL_BLACK, align='left'):
    font = PIXEL_FONTS[font_key]
    
    shadow_surface = font.render(text, False, shadow_color)
    text_surface = font.render(text, False, color)
    
    text_width = text_surface.get_width()
    text_height = text_surface.get_height()
    
    if align == 'center':
        x -= text_width // 2
    elif align == 'right':
        x -= text_width
    
    screen.blit(shadow_surface, (x + 2, y + 2))
    screen.blit(text_surface, (x, y))
    
    return pygame.Rect(x, y, text_width, text_height)


class PixelButton:
    def __init__(self, width, height, label, action=None, font_key='large'):
        self.width = width
        self.height = height
        self.label = label
        self.action = action
        self.font_key = font_key
        self.selected = False
        self.enabled = True
        
        self.normal_surface = self._create_surface(PIXEL_DARK, PIXEL_GRAY)
        self.hover_surface = self._create_surface(PIXEL_GRAY, PIXEL_LIGHT_GRAY)
        self.selected_surface = self._create_surface(PIXEL_CYAN, PIXEL_WHITE)
        self.disabled_surface = self._create_surface(PIXEL_DARK, PIXEL_GRAY, disabled=True)
    
    def _create_surface(self, bg_color, border_color, disabled=False):
        surface = pygame.Surface((self.width, self.height))
        surface.fill(bg_color)
        
        pygame.draw.rect(surface, border_color, (0, 0, self.width, self.height), 4)
        pygame.draw.rect(surface, (border_color[0] // 2, border_color[1] // 2, border_color[2] // 2), 
                        (3, 3, self.width - 6, self.height - 6), 1)
        
        font = PIXEL_FONTS[self.font_key]
        text_color = PIXEL_LIGHT_GRAY if disabled else PIXEL_WHITE
        text_surface = font.render(self.label, False, text_color)
        
        text_x = (self.width - text_surface.get_width()) // 2
        text_y = (self.height - text_surface.get_height()) // 2
        surface.blit(text_surface, (text_x, text_y))
        
        return surface
    
    def get_surface(self):
        if not self.enabled:
            return self.disabled_surface
        if self.selected:
            return self.selected_surface
        return self.normal_surface
    
    def render(self, screen, x, y):
        screen.blit(self.get_surface(), (x, y))
        
        if self.selected:
            pygame.draw.rect(screen, PIXEL_WHITE, (x - 2, y - 2, self.width + 4, self.height + 4), 2)


class PixelPanel:
    def __init__(self, width, height, title=None):
        self.width = width
        self.height = height
        self.title = title
        self.surface = self._create_surface()
    
    def _create_surface(self):
        surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        surface.fill((PIXEL_DARK[0], PIXEL_DARK[1], PIXEL_DARK[2], 230))
        
        pygame.draw.rect(surface, PIXEL_CYAN, (0, 0, self.width, self.height), 4)
        pygame.draw.rect(surface, PIXEL_GRAY, (4, 4, self.width - 8, self.height - 8), 2)
        
        if self.title:
            title_font = PIXEL_FONTS['large']
            title_surface = title_font.render(self.title, False, PIXEL_CYAN)
            
            title_bg = pygame.Surface((title_surface.get_width() + 20, 30))
            title_bg.fill(PIXEL_DARK)
            pygame.draw.rect(title_bg, PIXEL_CYAN, (0, 0, title_bg.get_width(), title_bg.get_height()), 2)
            
            title_x = (self.width - title_bg.get_width()) // 2
            surface.blit(title_bg, (title_x, -15))
            
            text_x = title_x + 10
            text_y = -15 + (30 - title_surface.get_height()) // 2
            surface.blit(title_surface, (text_x, text_y))
        
        return surface
    
    def render(self, screen, x, y):
        screen.blit(self.surface, (x, y))


class PixelPopup:
    def __init__(self, width, height, title, buttons=None):
        self.width = width
        self.height = height
        self.title = title
        self.buttons = buttons or []
        self.selected_index = 0
        self.panel = PixelPanel(width, height, title)
    
    def get_selected_action(self):
        if self.buttons and 0 <= self.selected_index < len(self.buttons):
            return self.buttons[self.selected_index].action
        return None
    
    def move_selection(self, direction):
        self.selected_index = (self.selected_index + direction) % len(self.buttons)
    
    def render(self, screen, center_x, center_y):
        x = center_x - self.width // 2
        y = center_y - self.height // 2
        
        overlay = pygame.Surface((P_WIDTH, P_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        self.panel.render(screen, x, y)
        
        button_spacing = button_width + button_margin
        total_buttons_width = len(self.buttons) * button_width + (len(self.buttons) - 1) * button_margin
        start_x = x + (self.width - total_buttons_width) // 2
        
        for i, button in enumerate(self.buttons):
            button.selected = (i == self.selected_index)
            button_x = start_x + i * button_spacing
            button_y = y + self.height - button_height - 30
            button.render(screen, button_x, button_y)


class PixelProgressBar:
    def __init__(self, width, height, max_value=100, color=PIXEL_CYAN):
        self.width = width
        self.height = height
        self.max_value = max_value
        self.current_value = 0
        self.color = color
    
    def set_value(self, value):
        self.current_value = min(max(value, 0), self.max_value)
    
    def render(self, screen, x, y):
        pygame.draw.rect(screen, PIXEL_DARK, (x, y, self.width, self.height))
        pygame.draw.rect(screen, PIXEL_GRAY, (x, y, self.width, self.height), 2)
        
        fill_width = int((self.current_value / self.max_value) * (self.width - 4))
        if fill_width > 0:
            pygame.draw.rect(screen, self.color, (x + 2, y + 2, fill_width, self.height - 4))


class FlashText:
    def __init__(self, text, duration=1000, font_key='large', color=PIXEL_YELLOW):
        self.text = text
        self.duration = duration
        self.font_key = font_key
        self.color = color
        self.start_time = 0
        self.active = False
        self.x = 0
        self.y = 0
    
    def start(self, x, y):
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.x = x
        self.y = y
    
    def update(self):
        if self.active:
            elapsed = pygame.time.get_ticks() - self.start_time
            if elapsed >= self.duration:
                self.active = False
    
    def render(self, screen):
        if not self.active:
            return
        
        elapsed = pygame.time.get_ticks() - self.start_time
        alpha = 255 - int((elapsed / self.duration) * 255)
        
        font = PIXEL_FONTS[self.font_key]
        text_surface = font.render(self.text, False, self.color)
        
        temp_surface = pygame.Surface(text_surface.get_size(), pygame.SRCALPHA)
        temp_surface.blit(text_surface, (0, 0))
        temp_surface.set_alpha(alpha)
        
        offset_y = int((elapsed / self.duration) * 30)
        screen.blit(temp_surface, (self.x - text_surface.get_width() // 2, self.y - offset_y))
