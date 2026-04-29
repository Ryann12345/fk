import pygame
from Constants import *

pygame.font.init()


font12 = pygame.font.SysFont("monospace", 12)
font15 = pygame.font.SysFont("monospace", 15)
font20 = pygame.font.SysFont("monospace", 20)
font25 = pygame.font.SysFont("monospace", 25)
font30 = pygame.font.SysFont("monospace", 30)
font40 = pygame.font.SysFont("monospace", 40)
font50 = pygame.font.SysFont("monospace", 50)

fonts = {
    12: font12,
    15: font15,
    20: font20,
    25: font25,
    30: font30,
    40: font40,
    50: font50
}


class ButtonStyle:
    NORMAL = 0
    HOVER = 1
    SELECTED = 2
    DISABLED = 3
    PRESS = 4


class Button:
    def __init__(self, width, height, label, attribute=None, style=None, font_size=25):
        self.width = width
        self.height = height
        self.label = label
        self.attribute = attribute
        self.font_size = font_size
        self.x = 0
        self.y = 0
        
        self._style = ButtonStyle.NORMAL
        self._hovered = False
        self._selected = False
        self._disabled = False
        self._pressed = False
        
        self._colors = {
            ButtonStyle.NORMAL: {
                'bg': COLOR_UI_BG,
                'border': COLOR_UI_BORDER,
                'text': COLOR_UI_TEXT,
                'highlight': COLOR_UI_HIGHLIGHT
            },
            ButtonStyle.HOVER: {
                'bg': (40, 40, 60),
                'border': COLOR_UI_HIGHLIGHT,
                'text': COLOR_UI_HIGHLIGHT,
                'highlight': COLOR_WHITE
            },
            ButtonStyle.SELECTED: {
                'bg': (50, 50, 70),
                'border': COLOR_UI_SELECTED,
                'text': COLOR_UI_SELECTED,
                'highlight': COLOR_WHITE
            },
            ButtonStyle.DISABLED: {
                'bg': COLOR_DARK_GRAY,
                'border': COLOR_GRAY,
                'text': COLOR_UI_TEXT_DARK,
                'highlight': COLOR_GRAY
            },
            ButtonStyle.PRESS: {
                'bg': (30, 30, 50),
                'border': COLOR_UI_HIGHLIGHT,
                'text': COLOR_UI_HIGHLIGHT,
                'highlight': COLOR_WHITE
            }
        }
        
        if style:
            self._colors.update(style)
        
        self._rendered_surfaces = {}
        self._render_all_states()
    
    def _render_all_states(self):
        for state in [ButtonStyle.NORMAL, ButtonStyle.HOVER, 
                      ButtonStyle.SELECTED, ButtonStyle.DISABLED, ButtonStyle.PRESS]:
            self._rendered_surfaces[state] = self._render_surface(state)
    
    def _render_surface(self, state):
        colors = self._colors[state]
        surface = pygame.Surface((self.width, self.height))
        surface.fill(colors['bg'])
        
        border_thickness = 2 if state == ButtonStyle.SELECTED else 1
        pygame.draw.rect(surface, colors['border'], 
                        (0, 0, self.width, self.height), border_thickness)
        
        pixel_border = 1
        pygame.draw.line(surface, colors['highlight'], 
                        (pixel_border, pixel_border), 
                        (self.width - pixel_border - 1, pixel_border), 1)
        pygame.draw.line(surface, colors['highlight'], 
                        (pixel_border, pixel_border), 
                        (pixel_border, self.height - pixel_border - 1), 1)
        
        pygame.draw.line(surface, colors['border'], 
                        (self.width - pixel_border - 1, pixel_border + 1), 
                        (self.width - pixel_border - 1, self.height - pixel_border - 1), 1)
        pygame.draw.line(surface, colors['border'], 
                        (pixel_border + 1, self.height - pixel_border - 1), 
                        (self.width - pixel_border - 1, self.height - pixel_border - 1), 1)
        
        font = fonts.get(self.font_size, font25)
        text = font.render(self.label, 1, colors['text'])
        text_x = (self.width - text.get_width()) // 2
        text_y = (self.height - text.get_height()) // 2
        
        if state == ButtonStyle.PRESS:
            text_y += 2
        
        surface.blit(text, (text_x, text_y))
        
        return surface
    
    @property
    def surface(self):
        if self._disabled:
            return self._rendered_surfaces[ButtonStyle.DISABLED]
        if self._selected:
            return self._rendered_surfaces[ButtonStyle.SELECTED]
        if self._pressed:
            return self._rendered_surfaces[ButtonStyle.PRESS]
        if self._hovered:
            return self._rendered_surfaces[ButtonStyle.HOVER]
        return self._rendered_surfaces[ButtonStyle.NORMAL]
    
    def set_pos(self, x, y):
        self.x = x
        self.y = y
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def is_hovered(self, mouse_pos):
        rect = self.get_rect()
        self._hovered = rect.collidepoint(mouse_pos)
        return self._hovered
    
    def is_clicked(self, mouse_pos, mouse_buttons):
        if self._disabled:
            return False
        rect = self.get_rect()
        if rect.collidepoint(mouse_pos) and mouse_buttons[0]:
            self._pressed = True
            return True
        return False
    
    def on_release(self):
        was_pressed = self._pressed
        self._pressed = False
        return was_pressed
    
    def set_selected(self, selected):
        self._selected = selected
    
    def toggle_selected(self):
        self._selected = not self._selected
        return self._selected
    
    def set_disabled(self, disabled):
        self._disabled = disabled
    
    def update_label(self, new_label):
        self.label = new_label
        self._render_all_states()


class ToggleButton(Button):
    def __init__(self, width, height, label, on_label=None, off_label=None, 
                 initial_state=False, attribute=None):
        super().__init__(width, height, label, attribute)
        self._is_on = initial_state
        self._on_label = on_label if on_label else "ON"
        self._off_label = off_label if off_label else "OFF"
        self._update_display_label()
    
    def _update_display_label(self):
        if self._is_on:
            self.update_label(f"{self.label}: {self._on_label}")
        else:
            self.update_label(f"{self.label}: {self._off_label}")
    
    def toggle(self):
        self._is_on = not self._is_on
        self._update_display_label()
        return self._is_on
    
    @property
    def is_on(self):
        return self._is_on
    
    def set_state(self, state):
        self._is_on = state
        self._update_display_label()


class ArrowButton:
    def __init__(self, size, direction='left'):
        self.size = size
        self.direction = direction
        self.x = 0
        self.y = 0
        self._hovered = False
        self._pressed = False
        self._surface_cache = {}
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def set_pos(self, x, y):
        self.x = x
        self.y = y
    
    def render(self, surface, x=None, y=None):
        if x is not None:
            self.x = x
        if y is not None:
            self.y = y
        
        bg_color = COLOR_UI_BG
        border_color = COLOR_UI_BORDER
        arrow_color = COLOR_UI_TEXT
        
        if self._hovered:
            bg_color = (40, 40, 60)
            border_color = COLOR_UI_HIGHLIGHT
            arrow_color = COLOR_UI_HIGHLIGHT
        if self._pressed:
            bg_color = (30, 30, 50)
        
        btn_surface = pygame.Surface((self.size, self.size))
        btn_surface.fill(bg_color)
        pygame.draw.rect(btn_surface, border_color, 
                        (0, 0, self.size, self.size), 1)
        
        center = self.size // 2
        arrow_size = self.size // 3
        
        if self.direction == 'left':
            points = [
                (center + arrow_size, center - arrow_size),
                (center - arrow_size // 2, center),
                (center + arrow_size, center + arrow_size)
            ]
        elif self.direction == 'right':
            points = [
                (center - arrow_size, center - arrow_size),
                (center + arrow_size // 2, center),
                (center - arrow_size, center + arrow_size)
            ]
        elif self.direction == 'up':
            points = [
                (center - arrow_size, center + arrow_size),
                (center, center - arrow_size),
                (center + arrow_size, center + arrow_size)
            ]
        else:
            points = [
                (center - arrow_size, center - arrow_size),
                (center, center + arrow_size),
                (center + arrow_size, center - arrow_size)
            ]
        
        pygame.draw.polygon(btn_surface, arrow_color, points)
        
        surface.blit(btn_surface, (self.x, self.y))
    
    def is_hovered(self, mouse_pos):
        rect = self.get_rect()
        self._hovered = rect.collidepoint(mouse_pos)
        return self._hovered
    
    def is_clicked(self, mouse_pos, mouse_buttons):
        rect = self.get_rect()
        if rect.collidepoint(mouse_pos) and mouse_buttons[0]:
            self._pressed = True
            return True
        return False
    
    def on_release(self):
        was_pressed = self._pressed
        self._pressed = False
        return was_pressed


class PixelFrame:
    def __init__(self, width, height, border_color=COLOR_UI_HIGHLIGHT, 
                 bg_color=None, border_thickness=2):
        self.width = width
        self.height = height
        self.border_color = border_color
        self.bg_color = bg_color
        self.border_thickness = border_thickness
        self._surface = None
        self._render()
    
    def _render(self):
        self._surface = pygame.Surface((self.width, self.height))
        if self.bg_color:
            self._surface.fill(self.bg_color)
        
        pygame.draw.rect(self._surface, self.border_color, 
                        (0, 0, self.width, self.height), self.border_thickness)
        
        pixel_border = 2
        highlight_color = COLOR_WHITE
        
        pygame.draw.line(self._surface, highlight_color, 
                        (pixel_border, pixel_border), 
                        (self.width - pixel_border - 1, pixel_border), 1)
        pygame.draw.line(self._surface, highlight_color, 
                        (pixel_border, pixel_border), 
                        (pixel_border, self.height - pixel_border - 1), 1)
    
    def render(self, screen, x, y):
        screen.blit(self._surface, (x, y))
    
    @property
    def surface(self):
        return self._surface
