import pygame
import json
import os
from datetime import datetime
from Constants import *

buttons = []

def load_profile(profile=None):
    global buttons
    if profile == "colin":
        buttons.append(set([pygame.K_ESCAPE]))
        buttons.append(set([pygame.K_LEFT]))
        buttons.append(set([pygame.K_RIGHT]))
        buttons.append(set([pygame.K_UP, pygame.K_x]))
        buttons.append(set([pygame.K_z]))
        buttons.append(set([pygame.K_DOWN]))
        buttons.append(set([pygame.K_SPACE]))
        buttons.append(set([pygame.K_y, pygame.K_RETURN]))
        buttons.append(set([pygame.K_RSHIFT]))
        buttons.append(set([pygame.K_LSHIFT]))
        buttons.append(set([pygame.K_n, pygame.K_BACKSPACE]))
    else:
        buttons.append(set([pygame.K_ESCAPE]))
        buttons.append(set([pygame.K_LEFT]))
        buttons.append(set([pygame.K_RIGHT]))
        buttons.append(set([pygame.K_UP, pygame.K_x]))
        buttons.append(set([pygame.K_z]))
        buttons.append(set([pygame.K_DOWN]))
        buttons.append(set([pygame.K_SPACE]))
        buttons.append(set([pygame.K_y, pygame.K_RETURN]))
        buttons.append(set([pygame.K_RSHIFT, pygame.K_c]))
        buttons.append(set([pygame.K_LSHIFT, pygame.K_p]))
        buttons.append(set([pygame.K_n, pygame.K_BACKSPACE]))


class GameSettings:
    def __init__(self):
        self.sound_enabled = True
        self.music_enabled = True
        self.sound_volume = 0.7
        self.music_volume = 0.5
        self.difficulty = Difficulty.NORMAL
        self.player_name = "GUEST"
    
    def to_dict(self):
        return {
            "sound_enabled": self.sound_enabled,
            "music_enabled": self.music_enabled,
            "sound_volume": self.sound_volume,
            "music_volume": self.music_volume,
            "difficulty": self.difficulty.value,
            "player_name": self.player_name
        }
    
    @classmethod
    def from_dict(cls, data):
        settings = cls()
        settings.sound_enabled = data.get("sound_enabled", True)
        settings.music_enabled = data.get("music_enabled", True)
        settings.sound_volume = data.get("sound_volume", 0.7)
        settings.music_volume = data.get("music_volume", 0.5)
        difficulty_value = data.get("difficulty", Difficulty.NORMAL.value)
        settings.difficulty = Difficulty(difficulty_value)
        settings.player_name = data.get("player_name", "GUEST")
        return settings


class LeaderboardEntry:
    def __init__(self, name, score, level, lines, difficulty, date=None):
        self.name = name.upper()
        self.score = int(score)
        self.level = int(level)
        self.lines = int(lines)
        self.difficulty = difficulty if isinstance(difficulty, Difficulty) else Difficulty(difficulty)
        self.date = date if date else datetime.now().strftime("%Y-%m-%d %H:%M")
    
    def to_dict(self):
        return {
            "name": self.name,
            "score": self.score,
            "level": self.level,
            "lines": self.lines,
            "difficulty": self.difficulty.value,
            "date": self.date
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            score=data["score"],
            level=data["level"],
            lines=data["lines"],
            difficulty=Difficulty(data["difficulty"]),
            date=data.get("date", "")
        )
    
    def __lt__(self, other):
        return self.score > other.score


class Leaderboard:
    def __init__(self, max_size=LEADERBOARD_SIZE):
        self.max_size = max_size
        self.entries = []
        self._by_difficulty = {
            Difficulty.EASY: [],
            Difficulty.NORMAL: [],
            Difficulty.HARD: [],
            Difficulty.LUNATIC: []
        }
    
    def add_entry(self, entry):
        self.entries.append(entry)
        self.entries.sort()
        self.entries = self.entries[:self.max_size]
        
        if entry.difficulty in self._by_difficulty:
            self._by_difficulty[entry.difficulty].append(entry)
            self._by_difficulty[entry.difficulty].sort()
            self._by_difficulty[entry.difficulty] = self._by_difficulty[entry.difficulty][:self.max_size]
        
        return self.get_rank(entry.score)
    
    def get_rank(self, score):
        for i, entry in enumerate(self.entries):
            if score >= entry.score:
                return i + 1
        return len(self.entries) + 1
    
    def is_highscore(self, score, difficulty=None):
        if difficulty is None:
            if len(self.entries) < self.max_size:
                return True
            return score > self.entries[-1].score
        else:
            diff_entries = self._by_difficulty.get(difficulty, [])
            if len(diff_entries) < self.max_size:
                return True
            return score > diff_entries[-1].score
    
    def get_by_difficulty(self, difficulty):
        return self._by_difficulty.get(difficulty, [])
    
    def to_dict(self):
        return {
            "max_size": self.max_size,
            "entries": [e.to_dict() for e in self.entries],
            "by_difficulty": {
                k.value: [e.to_dict() for e in v] 
                for k, v in self._by_difficulty.items()
            }
        }
    
    @classmethod
    def from_dict(cls, data):
        leaderboard = cls(max_size=data.get("max_size", LEADERBOARD_SIZE))
        leaderboard.entries = [
            LeaderboardEntry.from_dict(e) 
            for e in data.get("entries", [])
        ]
        leaderboard.entries.sort()
        
        by_diff = data.get("by_difficulty", {})
        for diff_value, entries_data in by_diff.items():
            try:
                diff = Difficulty(int(diff_value))
                leaderboard._by_difficulty[diff] = [
                    LeaderboardEntry.from_dict(e) for e in entries_data
                ]
                leaderboard._by_difficulty[diff].sort()
            except ValueError:
                continue
        
        return leaderboard


class ProfileManager:
    def __init__(self):
        self.settings = GameSettings()
        self.leaderboard = Leaderboard()
        self._data_dir = os.path.dirname(os.path.abspath(__file__))
    
    def _get_settings_path(self):
        return os.path.join(self._data_dir, SETTINGS_FILE)
    
    def _get_leaderboard_path(self):
        return os.path.join(self._data_dir, LEADERBOARD_FILE)
    
    def save_settings(self):
        try:
            with open(self._get_settings_path(), 'w') as f:
                json.dump(self.settings.to_dict(), f, indent=2)
            return True
        except Exception as e:
            print(f"Failed to save settings: {e}")
            return False
    
    def load_settings(self):
        try:
            path = self._get_settings_path()
            if os.path.exists(path):
                with open(path, 'r') as f:
                    data = json.load(f)
                    self.settings = GameSettings.from_dict(data)
            return True
        except Exception as e:
            print(f"Failed to load settings: {e}")
            self.settings = GameSettings()
            return False
    
    def save_leaderboard(self):
        try:
            with open(self._get_leaderboard_path(), 'w') as f:
                json.dump(self.leaderboard.to_dict(), f, indent=2)
            return True
        except Exception as e:
            print(f"Failed to save leaderboard: {e}")
            return False
    
    def load_leaderboard(self):
        try:
            path = self._get_leaderboard_path()
            if os.path.exists(path):
                with open(path, 'r') as f:
                    data = json.load(f)
                    self.leaderboard = Leaderboard.from_dict(data)
            return True
        except Exception as e:
            print(f"Failed to load leaderboard: {e}")
            self.leaderboard = Leaderboard()
            return False
    
    def add_score(self, name, score, level, lines, difficulty):
        entry = LeaderboardEntry(name, score, level, lines, difficulty)
        rank = self.leaderboard.add_entry(entry)
        self.save_leaderboard()
        return rank, entry
    
    def get_highscore(self, difficulty=None):
        if difficulty is None:
            if self.leaderboard.entries:
                return self.leaderboard.entries[0].score
            return 0
        else:
            entries = self.leaderboard.get_by_difficulty(difficulty)
            if entries:
                return entries[0].score
            return 0


_profile_manager = None

def get_profile_manager():
    global _profile_manager
    if _profile_manager is None:
        _profile_manager = ProfileManager()
        _profile_manager.load_settings()
        _profile_manager.load_leaderboard()
    return _profile_manager


def get_settings():
    return get_profile_manager().settings


def get_leaderboard():
    return get_profile_manager().leaderboard


def save_all():
    pm = get_profile_manager()
    pm.save_settings()
    pm.save_leaderboard()
