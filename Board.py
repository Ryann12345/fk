import pygame
import Constants
from Constants import *
from Tetromino import *
from collections import deque
import RandomGenerator
from enum import Enum
from SoundManager import sound_manager
from DataManager import data_manager


class AnimationState(Enum):
    CLEARING_LINES = 1
    GAME_OVER = 2


class Board:
    board = []
    gameOver = False
    active = None
    shadow = None
    stored = None
    can_store = True
    current_animation_state = None
    fall_rate = 2.0
    touch_count = 0.0
    lock_delay = 0.5
    lock_timer = 0.0

    line_clear_flash_length = 80
    line_clear_anim_flash_count = 3
    line_clear_anim_current_flash_count = 0
    line_clear_anim_start_time = 0

    lines_total = 0
    level = 1
    next_level_lines = 5
    combo_length = 0
    points = 0
    difficulty = Difficulty.NORMAL
    score_multiplier = 1.0

    last_clear_lines = 0
    t_spin = False

    next_pieces = deque()
    pieces = []

    for i in range(1, 8):
        pieces.append(Tetromino(0, 0, i))

    def __init__(self, width, height):
        self.inAnimation = False
        Board.board = [[0] * width for i in range(height)]
        self.width = width
        self.height = height
        for i in range(7):
            self.next_pieces.append(RandomGenerator.get_next())

        self.opacity_screen10 = pygame.Surface(((width) * BLOCKSIZE, (height) * BLOCKSIZE), pygame.SRCALPHA)

    def set_difficulty(self, difficulty):
        Board.difficulty = difficulty
        config = DIFFICULTY_CONFIG[difficulty]
        Board.fall_rate = config['start_speed']
        Board.lock_delay = config['lock_delay']
        Board.next_level_lines = config['level_up_lines']
        Board.score_multiplier = config['score_multiplier']

    def clear(self):
        Board.board = [[0] * self.width for i in range(self.height)]
        Board.active = None
        Board.stored = None
        Board.can_store = True
        Board.gameOver = False
        Board.inAnimation = False
        Board.current_animation_state = None
        Board.touch_count = 0
        Board.lock_timer = 0

        config = DIFFICULTY_CONFIG[Board.difficulty]
        Board.fall_rate = config['start_speed']
        Board.lock_delay = config['lock_delay']
        Board.next_level_lines = config['level_up_lines']

        Board.lines_total = 0
        Board.level = 1
        Board.combo_length = 0
        Board.points = 0
        Board.last_clear_lines = 0
        Board.t_spin = False

        RandomGenerator.reseed()
        self.next_pieces.clear()
        for i in range(7):
            self.next_pieces.append(RandomGenerator.get_next())

    def render(self, screen, offX, offY):
        pygame.draw.rect(screen,
                         PIXEL_DARK,
                         (offX * BLOCKSIZE - BOARD_BOARDER, offY * BLOCKSIZE - BOARD_BOARDER,
                          BLOCKSIZE * Constants.WIDTH + BOARD_BOARDER * 2, BLOCKSIZE * Constants.HEIGHT + BOARD_BOARDER * 2))

        pygame.draw.rect(screen,
                         PIXEL_CYAN,
                         (offX * BLOCKSIZE - BOARD_BOARDER, offY * BLOCKSIZE - BOARD_BOARDER,
                          BLOCKSIZE * Constants.WIDTH + BOARD_BOARDER * 2, BLOCKSIZE * Constants.HEIGHT + BOARD_BOARDER * 2), 2)

        for i in range(len(Board.board)):
            for j in range(len(Board.board[i])):
                block = blocks[Board.board[i][j]] if Board.board[i][j] == 0 else blocks[Board.board[i][j]]
                screen.blit(block, ((j + offX) * BLOCKSIZE, (i + offY) * BLOCKSIZE))

        if self.current_animation_state is AnimationState.CLEARING_LINES:
            if self.line_clear_anim_start_time == 0:
                self.line_clear_anim_start_time = pygame.time.get_ticks()
            if pygame.time.get_ticks() - self.line_clear_anim_start_time > self.line_clear_flash_length:
                self.line_clear_anim_current_flash_count += 1
                self.line_clear_anim_start_time = pygame.time.get_ticks()
            if self.line_clear_anim_current_flash_count > self.line_clear_anim_flash_count:
                self.endLineClearAnimation()
            else:
                for i in self.to_be_removed:
                    for j in range(len(Board.board[i])):
                        block = blocks[11] if self.line_clear_anim_current_flash_count % 2 == 0 else blocks[9]
                        screen.blit(block, ((j + offX) * BLOCKSIZE, (i + offY) * BLOCKSIZE))

        screen.blit(self.opacity_screen10, (offX * BLOCKSIZE, offY * BLOCKSIZE))

        if Board.active is not None:
            Board.shadow.render(screen, offX, offY)
            Board.active.render(screen, offX, offY)

    def render_next(self, screen, offX, offY):
        for i in range(min(NEXT_PIECES_PREVIEW, len(self.next_pieces))):
            piece_idx = self.next_pieces[i] - 1
            self.pieces[piece_idx].render_small(screen, offX, offY + 5 * i)

    def render_stored(self, screen, offX, offY):
        if Board.stored is not None:
            stored_piece = Tetromino(0, 0, Board.stored.kind)
            stored_piece.render_small(screen, offX, offY)

    to_be_removed = []

    def endLineClearAnimation(self):
        self.inAnimation = False
        self.current_animation_state = None
        self.line_clear_anim_current_flash_count = 0
        self.line_clear_anim_start_time = 0

        for i in self.to_be_removed:
            Board.board.pop(i)

        for i in range(len(self.to_be_removed)):
            Board.board.insert(0, [0] * self.width)

        self.to_be_removed = []

    def update(self):
        count = 0
        for i in reversed(range(len(Board.board))):
            if all(Board.board[i]):
                self.to_be_removed.append(i)
                count += 1
        if count > 0:
            self.inAnimation = True
            self.current_animation_state = AnimationState.CLEARING_LINES
            sound_manager.play_clear(count)

        self.score(count)
        Board.last_clear_lines = count

        if count > 0:
            if Board.lines_total >= Board.next_level_lines:
                Board.level += 1
                config = DIFFICULTY_CONFIG[Board.difficulty]
                Board.next_level_lines += config['level_up_lines'] * Board.level
                Board.fall_rate += config['speed_increase']
                sound_manager.play_levelup()

    def score(self, lines):
        new_points = 0
        
        if lines > 0:
            base_score = SCORE_BASE.get(lines, 0)
            new_points += base_score * Board.level
            
            Board.combo_length += 1
            if Board.combo_length > 1:
                combo_bonus = COMBO_BASE * (Board.combo_length - 1) * Board.level
                new_points += combo_bonus
            
            Board.lines_total += lines
        else:
            Board.combo_length = 0
        
        new_points = int(new_points * Board.score_multiplier)
        Board.points += new_points
        return new_points

    def collideBorderX(self, tet=None):
        if tet == None:
            tet = Board.active

        side = 0
        if tet.x < 0:
            side = 1
        if tet.x + tet.width > self.width:
            side = 2
        return side

    def collideY(self, tet=None):
        if tet == None:
            tet = Board.active

        collide = False
        if tet.y > self.height - tet.height:
            collide = True

        else:
            for i in range(len(tet.shape)):
                for j in range(len(tet.shape[i])):
                    if (tet.shape[i][j] != 0) and (self.board[tet.y + i][tet.x + j] != 0):
                        collide = True
        if (collide and (tet.y <= 0)):
            Board.gameOver = True
        return collide

    def collideX(self, tet=None):
        if tet == None:
            tet = Board.active
        collide = False

        for i in range(len(tet.shape)):
            for j in range(len(tet.shape[i])):
                if (tet.shape[i][j] != 0) and (self.board[tet.y + i][tet.x + j] != 0):
                    collide = True

        return collide

    def absorb(self, tet=None):
        if tet == None:
            tet = Board.active
        if tet == None:
            return
        posx = tet.x
        posy = tet.y
        for i in range(len(tet.shape)):
            for j in range(len(tet.shape[i])):
                if tet.shape[i][j] == 1:
                    Board.board[posy + i][posx + j] = tet.kind

        Board.active = None
        Board.can_store = True

        self.update()

    def clearActive(self):
        Board.active = None

    def create(self):
        self.next_pieces.append(RandomGenerator.get_next())
        Board.active = Tetromino(3, 0, self.next_pieces.popleft())
        self.shadowUpdate()

    def actIncY(self):
        if Board.active == None:
            return
        Board.active.y += 1
        if (self.collideY()):
            self.actDecY()
            Board.touch_count += 1.0
        if (Board.touch_count > Board.fall_rate):
            self.absorb()
            Board.touch_count = 0.0
        self.shadowUpdate()

    def actDecY(self):
        if Board.active == None:
            return
        Board.active.y -= 1

    def actMoveX(self, x):
        if Board.active == None:
            return
        old_x = Board.active.x
        Board.active.update(x, 0)
        if (self.collideBorderX() or self.collideX()):
            Board.active.update(-x, 0)
        else:
            if old_x != Board.active.x:
                sound_manager.play_move()
                Board.touch_count = 0
        self.shadowUpdate()

    def Drop(self, tet):
        while (not self.collideY(tet)):
            tet.addY(1)
        tet.addY(-1)

    def shadowUpdate(self):
        if Board.active is None:
            return
        Board.shadow = Board.active.clone()
        Board.shadow.kind = 8
        self.Drop(Board.shadow)

    def actDrop(self):
        if Board.active is None:
            return
        
        drop_distance = 0
        while (not self.collideY()):
            Board.active.y += 1
            drop_distance += 1
        Board.active.y -= 1
        
        if drop_distance > 0:
            Board.points += drop_distance * 2
            sound_manager.play_drop()
        
        self.absorb()
        Board.touch_count = 0.0

    def actRotate(self, wise=1):
        if Board.active == None:
            return
        success = True
        tempPiece = Board.active.clone()
        if wise == 1:
            tempPiece.rotate()
        else:
            tempPiece.rotate_counter()

        kicks = self._get_wall_kicks(tempPiece, wise)
        
        for kick_x, kick_y in kicks:
            test_piece = tempPiece.clone()
            test_piece.x += kick_x
            test_piece.y += kick_y
            
            if test_piece.y > self.height - test_piece.height:
                test_piece.setY(self.height - test_piece.height)
            
            if (not self.collideBorderX(test_piece) and 
                not self.collideX(test_piece)):
                Board.active = test_piece.clone()
                Board.touch_count = 0
                sound_manager.play_rotate()
                self.shadowUpdate()
                return
        
        del tempPiece

    def _get_wall_kicks(self, piece, direction):
        if piece.kind == 3:
            return [(0, 0)]
        if piece.kind == 4:
            if direction == 1:
                kick_sets = [
                    [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
                    [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
                    [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)],
                    [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)]
                ]
            else:
                kick_sets = [
                    [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
                    [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)],
                    [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
                    [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)]
                ]
            return kick_sets[piece.orientation % 4]
        
        kick_sets = [
            [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
            [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)],
            [(0, 0), (1, 0), (1, 1), (0, -2), (1, -2)],
            [(0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)]
        ]
        return kick_sets[piece.orientation % 4]

    def store(self):
        if not Board.can_store:
            return
        
        old_stored = Board.stored
        Board.stored = Board.active
        
        if old_stored is None:
            self.create()
        else:
            Board.active = old_stored
            Board.active.setPos(3, 0)
        
        Board.can_store = False
        self.shadowUpdate()
