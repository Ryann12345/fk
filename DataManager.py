import json
import os
from datetime import datetime
from Constants import *


class GameSettings:
    def __init__(self):
        self.sound_enabled = True
        self.music_enabled = True
        self.sound_volume = 0.7
        self.music_volume = 0.5
        self.default_difficulty = Difficulty.NORMAL
        self.last_nickname = 'PLAYER'
    
    def to_dict(self):
        return {
            'sound_enabled': self.sound_enabled,
            'music_enabled': self.music_enabled,
            'sound_volume': self.sound_volume,
            'music_volume': self.music_volume,
            'default_difficulty': self.default_difficulty.value,
            'last_nickname': self.last_nickname
        }
    
    @classmethod
    def from_dict(cls, data):
        settings = cls()
        settings.sound_enabled = data.get('sound_enabled', True)
        settings.music_enabled = data.get('music_enabled', True)
        settings.sound_volume = data.get('sound_volume', 0.7)
        settings.music_volume = data.get('music_volume', 0.5)
        settings.default_difficulty = Difficulty(data.get('default_difficulty', Difficulty.NORMAL.value))
        settings.last_nickname = data.get('last_nickname', 'PLAYER')
        return settings


class LeaderboardEntry:
    def __init__(self, nickname, score, level, lines, difficulty, date=None):
        self.nickname = nickname.upper()
        self.score = score
        self.level = level
        self.lines = lines
        self.difficulty = difficulty
        self.date = date or datetime.now().strftime('%Y-%m-%d %H:%M')
    
    def to_dict(self):
        return {
            'nickname': self.nickname,
            'score': self.score,
            'level': self.level,
            'lines': self.lines,
            'difficulty': self.difficulty.value if hasattr(self.difficulty, 'value') else self.difficulty,
            'date': self.date
        }
    
    @classmethod
    def from_dict(cls, data):
        difficulty = Difficulty(data['difficulty']) if isinstance(data['difficulty'], int) else data['difficulty']
        return cls(
            nickname=data['nickname'],
            score=data['score'],
            level=data['level'],
            lines=data['lines'],
            difficulty=difficulty,
            date=data.get('date')
        )


class DataManager:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if DataManager._initialized:
            return
        
        self.settings = GameSettings()
        self.leaderboards = {
            Difficulty.EASY: [],
            Difficulty.NORMAL: [],
            Difficulty.HARD: [],
            Difficulty.EXTREME: []
        }
        
        self._load_settings()
        self._load_leaderboards()
        DataManager._initialized = True
    
    def _get_settings_path(self):
        return os.path.join(os.path.dirname(__file__), SETTINGS_FILE)
    
    def _get_leaderboard_path(self):
        return os.path.join(os.path.dirname(__file__), LEADERBOARD_FILE)
    
    def _load_settings(self):
        try:
            path = self._get_settings_path()
            if os.path.exists(path):
                with open(path, 'r') as f:
                    data = json.load(f)
                    self.settings = GameSettings.from_dict(data)
        except Exception as e:
            print(f"Failed to load settings: {e}")
            self.settings = GameSettings()
    
    def save_settings(self):
        try:
            path = self._get_settings_path()
            with open(path, 'w') as f:
                json.dump(self.settings.to_dict(), f, indent=2)
        except Exception as e:
            print(f"Failed to save settings: {e}")
    
    def _load_leaderboards(self):
        try:
            path = self._get_leaderboard_path()
            if os.path.exists(path):
                with open(path, 'r') as f:
                    data = json.load(f)
                    for diff_str, entries in data.items():
                        try:
                            diff = Difficulty(int(diff_str))
                            self.leaderboards[diff] = [LeaderboardEntry.from_dict(e) for e in entries]
                        except:
                            continue
        except Exception as e:
            print(f"Failed to load leaderboards: {e}")
            self._create_default_leaderboards()
    
    def _create_default_leaderboards(self):
        defaults = [
            ('ALEX', 50000, 10, 50),
            ('MAX', 35000, 8, 40),
            ('SAM', 20000, 6, 30),
            ('JORDAN', 15000, 5, 25),
            ('CASEY', 10000, 4, 20),
        ]
        
        for diff in self.leaderboards:
            config = DIFFICULTY_CONFIG[diff]
            multiplier = config['score_multiplier']
            self.leaderboards[diff] = [
                LeaderboardEntry(
                    nickname=name,
                    score=int(score * multiplier),
                    level=level,
                    lines=lines,
                    difficulty=diff
                ) for name, score, level, lines in defaults
            ]
    
    def save_leaderboards(self):
        try:
            path = self._get_leaderboard_path()
            data = {}
            for diff, entries in self.leaderboards.items():
                data[str(diff.value)] = [e.to_dict() for e in entries]
            
            with open(path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Failed to save leaderboards: {e}")
    
    def get_leaderboard(self, difficulty):
        return sorted(self.leaderboards.get(difficulty, []), key=lambda x: x.score, reverse=True)
    
    def check_high_score(self, score, difficulty):
        leaderboard = self.get_leaderboard(difficulty)
        if len(leaderboard) < MAX_LEADERBOARD_ENTRIES:
            return True
        return score > leaderboard[-1].score
    
    def add_score(self, nickname, score, level, lines, difficulty):
        entry = LeaderboardEntry(nickname, score, level, lines, difficulty)
        self.leaderboards[difficulty].append(entry)
        
        self.leaderboards[difficulty].sort(key=lambda x: x.score, reverse=True)
        
        if len(self.leaderboards[difficulty]) > MAX_LEADERBOARD_ENTRIES:
            self.leaderboards[difficulty] = self.leaderboards[difficulty][:MAX_LEADERBOARD_ENTRIES]
        
        self.save_leaderboards()
        
        leaderboard = self.get_leaderboard(difficulty)
        for i, e in enumerate(leaderboard):
            if e.score == entry.score and e.nickname == entry.nickname:
                return i + 1
        return -1
    
    def get_rank(self, score, difficulty):
        leaderboard = self.get_leaderboard(difficulty)
        for i, entry in enumerate(leaderboard):
            if score > entry.score:
                return i + 1
        return len(leaderboard) + 1


data_manager = DataManager()
