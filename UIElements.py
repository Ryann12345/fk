import pygame
from Constants import *
from button import fonts, ArrowButton

pygame.font.init()


class TextInputBox:
    def __init__(self, x, y, width, height, max_length=MAX_NAME_LENGTH, 
                 font_size=25, text_color=COLOR_UI_TEXT, 
                 bg_color=COLOR_UI_BG, border_color=COLOR_UI_BORDER):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.max_length = max_length
        self.font_size = font_size
        self.text_color = text_color
        self.bg_color = bg_color
        self.border_color = border_color
        
        self.text = ""
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0
        self.cursor_blink_rate = 500
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.get_rect().collidepoint(event.pos):
                self.active = True
            else:
                self.active = False
        
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
                return True
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.active = False
            else:
                if len(self.text) < self.max_length:
                    char = event.unicode
                    if char.isalnum() or char in ['_', '-', ' ']:
                        self.text += char.upper()
        
        return False
    
    def update(self, dt):
        if self.active:
            self.cursor_timer += dt
            if self.cursor_timer >= self.cursor_blink_rate:
                self.cursor_visible = not self.cursor_visible
                self.cursor_timer = 0
    
    def render(self, screen):
        surface = pygame.Surface((self.width, self.height))
        surface.fill(self.bg_color)
        
        border_thickness = 3 if self.active else 1
        border_color = COLOR_UI_HIGHLIGHT if self.active else self.border_color
        pygame.draw.rect(surface, border_color, 
                        (0, 0, self.width, self.height), border_thickness)
        
        pixel_border = 2
        if self.active:
            pygame.draw.line(surface, COLOR_WHITE, 
                            (pixel_border, pixel_border), 
                            (self.width - pixel_border - 1, pixel_border), 1)
            pygame.draw.line(surface, COLOR_WHITE, 
                            (pixel_border, pixel_border), 
                            (pixel_border, self.height - pixel_border - 1), 1)
        
        font = fonts.get(self.font_size, fonts[25])
        text_surface = font.render(self.text, 1, self.text_color)
        text_x = 15
        text_y = (self.height - text_surface.get_height()) // 2
        surface.blit(text_surface, (text_x, text_y))
        
        if self.active and self.cursor_visible:
            cursor_x = text_x + text_surface.get_width() + 5
            cursor_y = text_y
            cursor_height = text_surface.get_height()
            pygame.draw.rect(surface, self.text_color, 
                            (cursor_x, cursor_y, 2, cursor_height))
        
        screen.blit(surface, (self.x, self.y))
    
    def get_text(self):
        return self.text.strip()
    
    def set_text(self, text):
        self.text = text[:self.max_length]
    
    def clear(self):
        self.text = ""


class DialogBox:
    def __init__(self, x, y, width, height, title="", 
                 border_color=COLOR_UI_HIGHLIGHT, bg_color=COLOR_UI_BG):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.title = title
        self.border_color = border_color
        self.bg_color = bg_color
        
        self.visible = False
        self.buttons = []
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def add_button(self, button):
        self.buttons.append(button)
    
    def show(self):
        self.visible = True
    
    def hide(self):
        self.visible = False
    
    def render(self, screen):
        if not self.visible:
            return
        
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        screen.blit(overlay, (0, 0))
        
        surface = pygame.Surface((self.width, self.height))
        surface.fill(self.bg_color)
        
        pygame.draw.rect(surface, self.border_color, 
                        (0, 0, self.width, self.height), 2)
        
        pixel_border = 2
        pygame.draw.line(surface, COLOR_WHITE, 
                        (pixel_border, pixel_border), 
                        (self.width - pixel_border - 1, pixel_border), 1)
        pygame.draw.line(surface, COLOR_WHITE, 
                        (pixel_border, pixel_border), 
                        (pixel_border, self.height - pixel_border - 1), 1)
        
        if self.title:
            title_font = fonts[25]
            title_surface = title_font.render(self.title, 1, COLOR_UI_HIGHLIGHT)
            title_x = (self.width - title_surface.get_width()) // 2
            title_y = 15
            surface.blit(title_surface, (title_x, title_y))
            
            pygame.draw.line(surface, self.border_color, 
                            (20, title_y + title_surface.get_height() + 10), 
                            (self.width - 20, title_y + title_surface.get_height() + 10), 1)
        
        screen.blit(surface, (self.x, self.y))
        
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            btn_x = button.x - self.x
            btn_y = button.y - self.y
            screen.blit(button.surface, (button.x, button.y))


class ProgressBar:
    def __init__(self, x, y, width, height, min_value=0, max_value=100,
                 bg_color=COLOR_DARK_GRAY, fill_color=COLOR_UI_GREEN,
                 border_color=COLOR_UI_BORDER):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.min_value = min_value
        self.max_value = max_value
        self.value = min_value
        self.bg_color = bg_color
        self.fill_color = fill_color
        self.border_color = border_color
        self.show_text = False
        self.label = ""
    
    def set_value(self, value):
        self.value = max(self.min_value, min(self.max_value, value))
    
    def get_percentage(self):
        return (self.value - self.min_value) / (self.max_value - self.min_value)
    
    def render(self, screen):
        surface = pygame.Surface((self.width, self.height))
        surface.fill(self.bg_color)
        
        pygame.draw.rect(surface, self.border_color, 
                        (0, 0, self.width, self.height), 1)
        
        fill_width = int(self.get_percentage() * (self.width - 4))
        if fill_width > 0:
            fill_surface = pygame.Surface((fill_width, self.height - 4))
            fill_surface.fill(self.fill_color)
            
            pygame.draw.line(fill_surface, COLOR_WHITE, 
                            (1, 1), (fill_width - 2, 1), 1)
            pygame.draw.line(fill_surface, COLOR_WHITE, 
                            (1, 1), (1, self.height - 6), 1)
            
            surface.blit(fill_surface, (2, 2))
        
        if self.show_text:
            font = fonts[15]
            if self.label:
                text = f"{self.label}: {int(self.value)} / {self.max_value}"
            else:
                text = f"{int(self.get_percentage() * 100)}%"
            
            text_surface = font.render(text, 1, COLOR_UI_TEXT)
            text_x = (self.width - text_surface.get_width()) // 2
            text_y = (self.height - text_surface.get_height()) // 2
            surface.blit(text_surface, (text_x, text_y))
        
        screen.blit(surface, (self.x, self.y))


class Label:
    def __init__(self, x, y, text="", font_size=20, color=COLOR_UI_TEXT,
                 align="left"):
        self.x = x
        self.y = y
        self._text = text
        self.font_size = font_size
        self.color = color
        self.align = align
        self._surface = None
        self._update_surface()
    
    def _update_surface(self):
        font = fonts.get(self.font_size, fonts[20])
        self._surface = font.render(self._text, 1, self.color)
    
    @property
    def text(self):
        return self._text
    
    @text.setter
    def text(self, value):
        self._text = str(value)
        self._update_surface()
    
    @property
    def width(self):
        return self._surface.get_width() if self._surface else 0
    
    @property
    def height(self):
        return self._surface.get_height() if self._surface else 0
    
    def render(self, screen, x=None, y=None):
        render_x = x if x is not None else self.x
        render_y = y if y is not None else self.y
        
        if self.align == "center":
            render_x = render_x - self.width // 2
        elif self.align == "right":
            render_x = render_x - self.width
        
        screen.blit(self._surface, (render_x, render_y))


class Panel:
    def __init__(self, x, y, width, height, border_color=COLOR_UI_BORDER,
                 bg_color=COLOR_UI_BG, border_thickness=1):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.border_color = border_color
        self.bg_color = bg_color
        self.border_thickness = border_thickness
        self.children = []
    
    def add(self, widget):
        self.children.append(widget)
    
    def render(self, screen):
        surface = pygame.Surface((self.width, self.height))
        if self.bg_color:
            surface.fill(self.bg_color)
        
        pygame.draw.rect(surface, self.border_color, 
                        (0, 0, self.width, self.height), self.border_thickness)
        
        pixel_border = 1
        pygame.draw.line(surface, COLOR_WHITE, 
                        (pixel_border, pixel_border), 
                        (self.width - pixel_border - 1, pixel_border), 1)
        pygame.draw.line(surface, COLOR_WHITE, 
                        (pixel_border, pixel_border), 
                        (pixel_border, self.height - pixel_border - 1), 1)
        
        screen.blit(surface, (self.x, self.y))
        
        for child in self.children:
            if hasattr(child, 'render'):
                if hasattr(child, 'x') and hasattr(child, 'y'):
                    child.render(screen)
                else:
                    pass


class NumberSelector:
    def __init__(self, x, y, width, height, min_value, max_value, initial_value=None,
                 font_size=20):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.min_value = min_value
        self.max_value = max_value
        self._value = initial_value if initial_value is not None else min_value
        self.font_size = font_size
        
        arrow_size = height
        self.left_arrow = ArrowButton(arrow_size, 'left')
        self.right_arrow = ArrowButton(arrow_size, 'right')
        
        self._update_positions()
    
    def _update_positions(self):
        self.left_arrow.set_pos(self.x, self.y)
        self.right_arrow.set_pos(self.x + self.width - self.height, self.y)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    @property
    def value(self):
        return self._value
    
    def set_value(self, value):
        self._value = max(self.min_value, min(self.max_value, value))
    
    def increment(self, amount=1):
        self._value = min(self.max_value, self._value + amount)
    
    def decrement(self, amount=1):
        self._value = max(self.min_value, self._value - amount)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            mouse_buttons = pygame.mouse.get_pressed()
            
            if self.left_arrow.is_clicked(mouse_pos, mouse_buttons):
                self.decrement()
                return True
            if self.right_arrow.is_clicked(mouse_pos, mouse_buttons):
                self.increment()
                return True
        
        if event.type == pygame.MOUSEBUTTONUP:
            self.left_arrow.on_release()
            self.right_arrow.on_release()
        
        return False
    
    def update(self, mouse_pos):
        self.left_arrow.is_hovered(mouse_pos)
        self.right_arrow.is_hovered(mouse_pos)
    
    def render(self, screen):
        self._update_positions()
        
        value_surface_x = self.x + self.height
        value_surface_width = self.width - 2 * self.height
        
        value_surface = pygame.Surface((value_surface_width, self.height))
        value_surface.fill(COLOR_UI_BG)
        pygame.draw.rect(value_surface, COLOR_UI_BORDER, 
                        (0, 0, value_surface_width, self.height), 1)
        
        font = fonts.get(self.font_size, fonts[20])
        value_text = font.render(str(self._value), 1, COLOR_UI_TEXT)
        text_x = (value_surface_width - value_text.get_width()) // 2
        text_y = (self.height - value_text.get_height()) // 2
        value_surface.blit(value_text, (text_x, text_y))
        
        screen.blit(value_surface, (value_surface_x, self.y))
        
        self.left_arrow.render(screen)
        self.right_arrow.render(screen)


class Tooltip:
    def __init__(self, text="", font_size=15, delay=500):
        self.text = text
        self.font_size = font_size
        self.delay = delay
        self._hover_start_time = 0
        self._visible = False
        self._target_rect = None
    
    def start_hover(self, rect, current_time):
        self._target_rect = rect
        self._hover_start_time = current_time
        self._visible = False
    
    def stop_hover(self):
        self._visible = False
    
    def update(self, current_time):
        if self._target_rect and not self._visible:
            if current_time - self._hover_start_time >= self.delay:
                self._visible = True
    
    def render(self, screen, mouse_pos):
        if not self._visible or not self.text:
            return
        
        font = fonts.get(self.font_size, fonts[15])
        text_surface = font.render(self.text, 1, COLOR_UI_TEXT)
        
        padding = 10
        tooltip_width = text_surface.get_width() + 2 * padding
        tooltip_height = text_surface.get_height() + 2 * padding
        
        tooltip_x = mouse_pos[0] + 15
        tooltip_y = mouse_pos[1] - tooltip_height - 10
        
        screen_width = screen.get_width()
        screen_height = screen.get_height()
        if tooltip_x + tooltip_width > screen_width:
            tooltip_x = mouse_pos[0] - tooltip_width - 15
        if tooltip_y < 0:
            tooltip_y = mouse_pos[1] + 15
        
        tooltip_surface = pygame.Surface((tooltip_width, tooltip_height))
        tooltip_surface.fill(COLOR_DARK_GRAY)
        pygame.draw.rect(tooltip_surface, COLOR_UI_HIGHLIGHT, 
                        (0, 0, tooltip_width, tooltip_height), 1)
        
        tooltip_surface.blit(text_surface, (padding, padding))
        
        screen.blit(tooltip_surface, (tooltip_x, tooltip_y))
