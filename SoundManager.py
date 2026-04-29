import pygame
import os
from Constants import *
from UserProfiles import get_settings


class SoundManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self._sounds = {}
        self._enabled = True
        self._music_enabled = True
        self._sound_volume = 0.7
        self._music_volume = 0.5
        
        try:
            pygame.mixer.init()
            self._mixer_available = True
        except Exception as e:
            print(f"Sound mixer not available: {e}")
            self._mixer_available = False
        
        self._create_synthetic_sounds()
    
    def _create_synthetic_sounds(self):
        if not self._mixer_available:
            return
        
        self._sounds['move'] = self._create_beep(200, 0.05, 0.3)
        self._sounds['rotate'] = self._create_beep(250, 0.05, 0.2)
        self._sounds['drop'] = self._create_beep(150, 0.1, 0.4)
        self._sounds['lock'] = self._create_beep(300, 0.08, 0.25)
        self._sounds['clear_single'] = self._create_beep(400, 0.15, 0.3)
        self._sounds['clear_double'] = self._create_chord([400, 500], 0.2, 0.35)
        self._sounds['clear_triple'] = self._create_chord([400, 500, 600], 0.25, 0.4)
        self._sounds['clear_tetris'] = self._create_chord([400, 500, 600, 800], 0.35, 0.5)
        self._sounds['combo'] = self._create_beep(600, 0.1, 0.3)
        self._sounds['level_up'] = self._create_chord([523, 659, 784], 0.4, 0.5)
        self._sounds['game_over'] = self._create_chord([300, 250, 200], 0.6, 0.4)
        self._sounds['hold'] = self._create_beep(350, 0.08, 0.25)
        self._sounds['tspin'] = self._create_chord([500, 600, 700], 0.3, 0.45)
        self._sounds['menu_select'] = self._create_beep(440, 0.05, 0.2)
        self._sounds['menu_confirm'] = self._create_beep(520, 0.1, 0.3)
        self._sounds['menu_back'] = self._create_beep(330, 0.08, 0.25)
        self._sounds['pause'] = self._create_beep(480, 0.12, 0.3)
        self._sounds['error'] = self._create_beep(200, 0.15, 0.3)
    
    def _create_beep(self, frequency, duration, volume=0.3):
        if not self._mixer_available:
            return None
        
        try:
            import numpy as np
            sample_rate = 44100
            n_samples = int(round(duration * sample_rate))
            
            buf = np.zeros((n_samples, 2), dtype=np.int16)
            max_sample = 2**15 - 1
            
            for s in range(n_samples):
                t = float(s) / sample_rate
                sample = int(round(max_sample * volume * np.sin(2 * np.pi * frequency * t)))
                buf[s][0] = sample
                buf[s][1] = sample
            
            sound = pygame.sndarray.make_sound(buf)
            return sound
        except ImportError:
            return self._create_simple_beep(frequency, duration, volume)
        except Exception as e:
            print(f"Error creating sound: {e}")
            return None
    
    def _create_simple_beep(self, frequency, duration, volume=0.3):
        if not self._mixer_available:
            return None
        
        try:
            sample_rate = 22050
            n_samples = int(round(duration * sample_rate))
            
            buf = bytearray()
            for s in range(n_samples):
                t = float(s) / sample_rate
                import math
                val = int(128 + 127 * volume * math.sin(2 * math.pi * frequency * t))
                buf.append(val)
            
            buf = bytes(buf)
            sound = pygame.mixer.Sound(buffer=buf)
            return sound
        except Exception as e:
            print(f"Error creating simple sound: {e}")
            return None
    
    def _create_chord(self, frequencies, duration, volume=0.3):
        if not self._mixer_available:
            return None
        
        try:
            import numpy as np
            sample_rate = 44100
            n_samples = int(round(duration * sample_rate))
            
            buf = np.zeros((n_samples, 2), dtype=np.int16)
            max_sample = 2**15 - 1
            individual_volume = volume / len(frequencies)
            
            for s in range(n_samples):
                t = float(s) / sample_rate
                total_sample = 0
                for freq in frequencies:
                    total_sample += max_sample * individual_volume * np.sin(2 * np.pi * freq * t)
                total_sample = int(round(total_sample))
                buf[s][0] = total_sample
                buf[s][1] = total_sample
            
            sound = pygame.sndarray.make_sound(buf)
            return sound
        except:
            return self._create_beep(sum(frequencies) // len(frequencies), duration, volume)
    
    def update_settings(self):
        settings = get_settings()
        self._enabled = settings.sound_enabled
        self._music_enabled = settings.music_enabled
        self._sound_volume = settings.sound_volume
        self._music_volume = settings.music_volume
    
    def play(self, sound_name):
        if not self._mixer_available or not self._enabled:
            return
        
        self.update_settings()
        
        if sound_name in self._sounds and self._sounds[sound_name]:
            try:
                self._sounds[sound_name].set_volume(self._sound_volume)
                self._sounds[sound_name].play()
            except Exception as e:
                print(f"Error playing sound {sound_name}: {e}")
    
    def play_move(self):
        self.play('move')
    
    def play_rotate(self):
        self.play('rotate')
    
    def play_drop(self):
        self.play('drop')
    
    def play_lock(self):
        self.play('lock')
    
    def play_clear(self, lines):
        if lines == 1:
            self.play('clear_single')
        elif lines == 2:
            self.play('clear_double')
        elif lines == 3:
            self.play('clear_triple')
        elif lines == 4:
            self.play('clear_tetris')
    
    def play_combo(self, combo_count=1):
        self.play('combo')
    
    def play_level_up(self):
        self.play('level_up')
    
    def play_game_over(self):
        self.play('game_over')
    
    def play_hold(self):
        self.play('hold')
    
    def play_tspin(self):
        self.play('tspin')
    
    def play_menu_select(self):
        self.play('menu_select')
    
    def play_menu_confirm(self):
        self.play('menu_confirm')
    
    def play_menu_back(self):
        self.play('menu_back')
    
    def play_pause(self):
        self.play('pause')
    
    def play_error(self):
        self.play('error')
    
    def stop_all(self):
        if not self._mixer_available:
            return
        try:
            pygame.mixer.stop()
        except:
            pass
    
    @property
    def enabled(self):
        return self._enabled and self._mixer_available


_sound_manager = None

def get_sound_manager():
    global _sound_manager
    if _sound_manager is None:
        _sound_manager = SoundManager()
    return _sound_manager
