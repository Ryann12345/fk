import pygame
import os
from Constants import *
from DataManager import data_manager


class NullSound:
    def play(self):
        pass
    
    def stop(self):
        pass
    
    def set_volume(self, volume):
        pass


class SoundManager:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if SoundManager._initialized:
            return
        
        self.sounds = {}
        self.enabled = True
        self.volume = 0.7
        
        try:
            pygame.mixer.init()
            self.mixer_available = True
        except:
            self.mixer_available = False
        
        self._load_sounds()
        self.apply_settings()
        SoundManager._initialized = True
    
    def _get_sound_path(self, filename):
        assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
        return os.path.join(assets_dir, filename)
    
    def _create_null_sounds(self):
        for key in SOUND_EFFECTS:
            self.sounds[key] = NullSound()
    
    def _load_sounds(self):
        if not self.mixer_available:
            self._create_null_sounds()
            return
        
        self._create_null_sounds()
        
        for key, filename in SOUND_EFFECTS.items():
            path = self._get_sound_path(filename)
            if os.path.exists(path):
                try:
                    self.sounds[key] = pygame.mixer.Sound(path)
                except:
                    pass
    
    def apply_settings(self):
        self.enabled = data_manager.settings.sound_enabled
        self.volume = data_manager.settings.sound_volume
        
        for sound in self.sounds.values():
            if hasattr(sound, 'set_volume'):
                sound.set_volume(self.volume)
    
    def toggle(self):
        self.enabled = not self.enabled
        data_manager.settings.sound_enabled = self.enabled
        data_manager.save_settings()
        return self.enabled
    
    def play(self, sound_name):
        if not self.enabled or sound_name not in self.sounds:
            return
        
        try:
            self.sounds[sound_name].play()
        except:
            pass
    
    def play_move(self):
        self.play('move')
    
    def play_rotate(self):
        self.play('rotate')
    
    def play_drop(self):
        self.play('drop')
    
    def play_clear(self, lines_cleared):
        if lines_cleared >= 4:
            self.play('clear_4')
        elif lines_cleared >= 3:
            self.play('clear_3')
        elif lines_cleared >= 2:
            self.play('clear_2')
        else:
            self.play('clear_1')
    
    def play_gameover(self):
        self.play('gameover')
    
    def play_levelup(self):
        self.play('levelup')
    
    def play_menu_select(self):
        self.play('menu_select')
    
    def play_menu_confirm(self):
        self.play('menu_confirm')


sound_manager = SoundManager()
