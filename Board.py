import pygame
import Constants
from Constants import *
from Tetromino import *
from collections import deque
import RandomGenerator
from enum import Enum


class AnimationState(Enum):
    CLEARING_LINES = 1
    GAME_OVER = 2


class ClearType(Enum):
    NONE = 0
    SINGLE = 1
    DOUBLE = 2
    TRIPLE = 3
    TETRIS = 4
    TSPIN_MINI = 5
    TSPIN = 6
    TSPIN_MINI_SINGLE = 7
    TSPIN_SINGLE = 8
    TSPIN_MINI_DOUBLE = 9
    TSPIN_DOUBLE = 10
    TSPIN_TRIPLE = 11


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

    line_clear_flash_length = 50
    line_clear_anim_flash_count = 3
    line_clear_anim_current_flash_count = 0
    line_clear_anim_start_time = 0

    lines_total = 0
    level = 1
    next_level_lines = 5
    combo_count = 0
    points = 0
    back_to_back = 0
    
    last_clear_type = ClearType.NONE
    current_clear_type = ClearType.NONE
    
    soft_drop_distance = 0
    hard_drop_distance = 0

    next_pieces = deque()
    next_preview_count = 5
    pieces = []

    difficulty = Difficulty.NORMAL
    score_multiplier = 1.0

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
        
        self.set_difficulty(Difficulty.NORMAL)

    def set_difficulty(self, difficulty):
        Board.difficulty = difficulty
        settings = DIFFICULTY_SETTINGS[difficulty]
        Board.fall_rate = settings["fall_rate"]
        Board.score_multiplier = settings["score_multiplier"]
        Board.next_level_lines = settings["lines_per_level"]

    def clear(self):
        Board.board = [[0] * self.width for i in range(self.height)]
        Board.active = None
        Board.stored = None
        Board.can_store = True
        Board.gameOver = False
        
        settings = DIFFICULTY_SETTINGS[Board.difficulty]
        Board.fall_rate = settings["fall_rate"]
        
        Board.lines_total = 0
        Board.level = 1
        Board.next_level_lines = settings["lines_per_level"]
        Board.touch_count = 0
        Board.combo_count = 0
        Board.points = 0
        Board.back_to_back = 0
        Board.last_clear_type = ClearType.NONE
        Board.current_clear_type = ClearType.NONE
        Board.soft_drop_distance = 0
        Board.hard_drop_distance = 0

        RandomGenerator.reseed()
        self.next_pieces.clear()
        for i in range(7):
            self.next_pieces.append(RandomGenerator.get_next())
        
        self.inAnimation = False
        Board.current_animation_state = None

    def render(self, screen, offX, offY):

        pygame.draw.rect(screen,
                         COLOR_UI_BORDER,
                         (offX * BLOCKSIZE - BOARD_BOARDER, offY * BLOCKSIZE - BOARD_BOARDER,
                          BLOCKSIZE * Constants.WIDTH + BOARD_BOARDER * 2, BLOCKSIZE * Constants.HEIGHT + BOARD_BOARDER * 2), 2)
        
        pygame.draw.rect(screen,
                         COLOR_UI_BG,
                         (offX * BLOCKSIZE - BOARD_BOARDER + 2, offY * BLOCKSIZE - BOARD_BOARDER + 2,
                          BLOCKSIZE * Constants.WIDTH + BOARD_BOARDER * 2 - 4, BLOCKSIZE * Constants.HEIGHT + BOARD_BOARDER * 2 - 4))
        
        pygame.draw.line(screen, COLOR_WHITE,
                        (offX * BLOCKSIZE - BOARD_BOARDER + 2, offY * BLOCKSIZE - BOARD_BOARDER + 2),
                        (offX * BLOCKSIZE + BLOCKSIZE * Constants.WIDTH + BOARD_BOARDER - 3, offY * BLOCKSIZE - BOARD_BOARDER + 2), 1)
        pygame.draw.line(screen, COLOR_WHITE,
                        (offX * BLOCKSIZE - BOARD_BOARDER + 2, offY * BLOCKSIZE - BOARD_BOARDER + 2),
                        (offX * BLOCKSIZE - BOARD_BOARDER + 2, offY * BLOCKSIZE + BLOCKSIZE * Constants.HEIGHT + BOARD_BOARDER - 3), 1)

        for i in range(len(Board.board)):
            for j in range(len(Board.board[i])):
                block = blocks[Board.board[i][j]] if Board.board[i][j] == 0 else blocks[Board.board[i][j]]
                if Board.board[i][j] == 0:
                    block = blocks[9]
                screen.blit(block, ((j + offX) * BLOCKSIZE, (i + offY) * BLOCKSIZE))
        
        for i in range(1, Constants.WIDTH):
            x = (offX + i) * BLOCKSIZE
            pygame.draw.line(screen, (30, 30, 40), (x, offY * BLOCKSIZE), (x, (offY + Constants.HEIGHT) * BLOCKSIZE), 1)
        for i in range(1, Constants.HEIGHT):
            y = (offY + i) * BLOCKSIZE
            pygame.draw.line(screen, (30, 30, 40), (offX * BLOCKSIZE, y), ((offX + Constants.WIDTH) * BLOCKSIZE, y), 1)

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
                        block = blocks[12] if self.line_clear_anim_current_flash_count % 2 == 0 else blocks[11]
                        screen.blit(block, ((j + offX) * BLOCKSIZE, (i + offY) * BLOCKSIZE))

        screen.blit(self.opacity_screen10, (offX * BLOCKSIZE, offY * BLOCKSIZE))

        if Board.active is not None:
            Board.shadow.render(screen, offX, offY)
            Board.active.render(screen, offX, offY, 1.0 - (Board.touch_count / Board.fall_rate))

    def render_next(self, screen, offX, offY):
        preview_count = min(Board.next_preview_count, len(self.next_pieces))
        for i in range(preview_count):
            piece_kind = self.next_pieces[i]
            temp_piece = Tetromino(0, 0, piece_kind)
            
            display_offset_x = offX
            display_offset_y = offY + i * 4
            
            if piece_kind == 3:
                temp_piece.x = display_offset_x + 1
            elif piece_kind == 4:
                temp_piece.x = display_offset_x - 1
            else:
                temp_piece.x = display_offset_x
            
            temp_piece.y = display_offset_y
            temp_piece.render(screen, 0, 0)

    def render_stored(self, screen, offX, offY):
        if Board.stored is not None:
            temp_piece = Board.stored.clone()
            
            if temp_piece.kind == 3:
                temp_piece.x = offX + 1
            elif temp_piece.kind == 4:
                temp_piece.x = offX - 1
            else:
                temp_piece.x = offX
            
            temp_piece.y = offY
            temp_piece.render(screen, 0, 0)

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

    def check_tspin(self):
        if Board.active is None:
            return False, False
        
        if Board.active.kind != 7:
            return False, False
        
        x = Board.active.x
        y = Board.active.y
        
        corners_occupied = 0
        corners_to_check = [
            (x - 1, y - 1),
            (x + 3, y - 1),
            (x - 1, y + 2),
            (x + 3, y + 2)
        ]
        
        for cx, cy in corners_to_check:
            if cx < 0 or cx >= self.width or cy < 0 or cy >= self.height:
                corners_occupied += 1
            elif self.board[cy][cx] != 0:
                corners_occupied += 1
        
        is_tspin = corners_occupied >= 3
        
        is_mini = False
        if is_tspin:
            if corners_occupied == 3:
                is_mini = True
        
        return is_tspin, is_mini

    def update(self):
        count = 0
        self.to_be_removed = []
        
        for i in reversed(range(len(Board.board))):
            if all(Board.board[i]):
                self.to_be_removed.append(i)
                count += 1
        
        if count > 0:
            self.inAnimation = True
            self.current_animation_state = AnimationState.CLEARING_LINES
            
            is_tspin, is_mini = self.check_tspin()
            
            if is_tspin:
                if count == 0:
                    Board.current_clear_type = ClearType.TSPIN_MINI if is_mini else ClearType.TSPIN
                elif count == 1:
                    Board.current_clear_type = ClearType.TSPIN_MINI_SINGLE if is_mini else ClearType.TSPIN_SINGLE
                elif count == 2:
                    Board.current_clear_type = ClearType.TSPIN_MINI_DOUBLE if is_mini else ClearType.TSPIN_DOUBLE
                elif count == 3:
                    Board.current_clear_type = ClearType.TSPIN_TRIPLE
            else:
                if count == 1:
                    Board.current_clear_type = ClearType.SINGLE
                elif count == 2:
                    Board.current_clear_type = ClearType.DOUBLE
                elif count == 3:
                    Board.current_clear_type = ClearType.TRIPLE
                elif count == 4:
                    Board.current_clear_type = ClearType.TETRIS
        else:
            Board.current_clear_type = ClearType.NONE
        
        self.score(count)
        
        if count > 0:
            Board.lines_total += count
            Board.combo_count += 1
            
            lines_per_level = DIFFICULTY_SETTINGS[Board.difficulty]["lines_per_level"]
            if Board.lines_total >= Board.level * lines_per_level:
                Board.level += 1
                
                level_mult = DIFFICULTY_SETTINGS[Board.difficulty]["level_multiplier"]
                speed_increase = 0.3 * level_mult
                Board.fall_rate = min(20.0, Board.fall_rate + speed_increase)
                
                print(f"LEVEL UP! Level: {Board.level}, Fall Rate: {Board.fall_rate:.1f}")
        
        else:
            if Board.combo_count > 0:
                Board.last_clear_type = Board.current_clear_type
            Board.combo_count = 0

    def score(self, lines):
        new_points = 0
        level_mult = DIFFICULTY_SETTINGS[Board.difficulty]["level_multiplier"]
        score_mult = Board.score_multiplier
        
        clear_type = Board.current_clear_type
        
        if clear_type == ClearType.SINGLE:
            new_points += SCORE_SINGLE * Board.level
        elif clear_type == ClearType.DOUBLE:
            new_points += SCORE_DOUBLE * Board.level
        elif clear_type == ClearType.TRIPLE:
            new_points += SCORE_TRIPLE * Board.level
        elif clear_type == ClearType.TETRIS:
            new_points += SCORE_TETRIS * Board.level
            if Board.last_clear_type in [ClearType.TETRIS, ClearType.TSPIN, ClearType.TSPIN_SINGLE, 
                                          ClearType.TSPIN_DOUBLE, ClearType.TSPIN_TRIPLE]:
                Board.back_to_back += 1
            else:
                Board.back_to_back = 1
        elif clear_type == ClearType.TSPIN:
            new_points += SCORE_TSPIN * Board.level
            Board.back_to_back += 1
        elif clear_type == ClearType.TSPIN_MINI:
            new_points += SCORE_TSPIN_MINI * Board.level
            Board.back_to_back += 1
        elif clear_type == ClearType.TSPIN_SINGLE:
            new_points += SCORE_TSPIN * Board.level
            Board.back_to_back += 1
        elif clear_type == ClearType.TSPIN_DOUBLE:
            new_points += SCORE_TSPIN * 1.5 * Board.level
            Board.back_to_back += 1
        elif clear_type == ClearType.TSPIN_TRIPLE:
            new_points += SCORE_TSPIN * 2 * Board.level
            Board.back_to_back += 1
        
        if Board.back_to_back > 1 and clear_type != ClearType.NONE:
            back_to_back_bonus = int(new_points * 0.5 * (Board.back_to_back - 1))
            new_points += back_to_back_bonus
        
        if lines > 0 and Board.combo_count > 0:
            combo_bonus = SCORE_COMBO_BASE * Board.combo_count * Board.level
            new_points += combo_bonus
            print(f"COMBO x{Board.combo_count}! Bonus: +{combo_bonus}")
        
        if Board.soft_drop_distance > 0:
            new_points += Board.soft_drop_distance * SCORE_SOFT_DROP
            Board.soft_drop_distance = 0
        
        if Board.hard_drop_distance > 0:
            new_points += Board.hard_drop_distance * SCORE_HARD_DROP
            Board.hard_drop_distance = 0
        
        new_points = int(new_points * score_mult)
        Board.points += new_points
        
        if new_points > 0:
            print(f"Score: +{new_points} | Total: {Board.points}")
        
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
        else:
            Board.soft_drop_distance += 1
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
        Board.active.update(x, 0)
        if (self.collideBorderX() or self.collideX()):
            Board.active.update(-x, 0)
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
        
        original_y = Board.active.y
        while (not self.collideY()):
            Board.active.y += 1
        Board.active.y -= 1
        
        Board.hard_drop_distance = Board.active.y - original_y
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

        side = self.collideBorderX(tempPiece)
        if side == 0:
            pass
        elif side == 1:
            tempPiece.x = 0
        elif side == 2:
            tempPiece.x = self.width - tempPiece.width

        if tempPiece.y > self.height - tempPiece.height:
            tempPiece.setY(self.height - tempPiece.height)
        
        wall_kicks = [0, -1, 1, -2, 2]
        kicked = False
        
        for kick in wall_kicks:
            test_piece = tempPiece.clone()
            test_piece.x += kick
            
            if not self.collideX(test_piece) and not self.collideBorderX(test_piece):
                tempPiece = test_piece
                kicked = True
                break
        
        if not kicked:
            if self.collideX(tempPiece):
                success = False

        if success:
            Board.active = tempPiece.clone()
            Board.touch_count = 0
        del tempPiece

        self.shadowUpdate()

    def store(self):
        if not Board.can_store:
            return
        
        Board.active, Board.stored = Board.stored, Board.active
        Board.can_store = False
        
        if Board.active == None:
            self.create()
        else:
            Board.active.setPos(3, 0)
        
        self.shadowUpdate()
