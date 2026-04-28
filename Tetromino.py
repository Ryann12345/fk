import pygame
from Constants import *
import random
random.seed()

SMALL_BLOCK_SIZE = BLOCKSIZE // 2 + 2

class Tetromino():
    
    def __init__(self, x, y, kind=None):
        self.kind = random.randint(1, 7)
        if (kind != None):
            self.kind = kind
        
        if self.kind == 1:
            self.shape = [[1, 0, 0],
                     [1, 1, 1]]
            self.width = 3
            self.height = 2
            self.anchor = (1, 1)
        elif self.kind == 2:
            self.shape = [[0, 0, 1],
                     [1, 1, 1]]
            self.width = 3
            self.height = 2
            self.anchor = (1, 1)
        elif self.kind == 3:
            self.shape = [[1, 1],
                     [1, 1]]
            self.width = 2
            self.height = 2
            self.anchor = (1, 1)
        elif self.kind == 4:
            self.shape = [[1, 1, 1, 1]]
            self.width = 4
            self.height = 1
            self.anchor = (0, 0)
        elif self.kind == 5:
            self.shape = [[0, 1, 1],
                     [1, 1, 0]]
            self.width = 3
            self.height = 2
            self.anchor = (1, 1)
        elif self.kind == 6:
            self.shape = [[1, 1, 0],
                     [0, 1, 1]]
            self.width = 3
            self.height = 2
            self.anchor = (1, 1)
        else:
            self.shape = [[0, 1, 0],
                     [1, 1, 1]]
            self.width = 3
            self.height = 2
            self.anchor = (1, 1)

        self.color = color[self.kind]
        self.orientation = 0

        self.x = x
        self.y = y

    def setX(self, x):
        self.x = x

    def setY(self, y):
        self.y = y

    def addY(self, y):
        self.y += y

    def setPos(self, x, y):
        self.x = x
        self.y = y
        
    def rotate(self):
        self.width, self.height = self.height, self.width
        self.shape = list(zip(*self.shape[::-1]))
        nextanchor = anchors[(self.orientation+1) % 4]
        self.orientation = (self.orientation+1) % 4
        if(self.kind != 3 and self.kind != 4):
            self.x+=self.anchor[1]-nextanchor[1]
            self.y+=self.anchor[0]-nextanchor[0]
            self.anchor = nextanchor
        if(self.kind == 4):
            nextanchor = lineanchors[(self.orientation+1) % 4]
            self.x-=self.anchor[1]-nextanchor[1]
            self.y-=self.anchor[0]-nextanchor[0]
            self.anchor = nextanchor

    def rotate_counter(self):
        self.width, self.height = self.height, self.width
        self.shape = list(zip(*self.shape))[::-1]
        nextanchor = anchors[(self.orientation-1) % 4]
        self.orientation = (self.orientation-1) % 4
        if(self.kind != 3 and self.kind != 4):
            self.x+=self.anchor[1]-nextanchor[1]
            self.y+=self.anchor[0]-nextanchor[0]
            self.anchor = nextanchor
        if(self.kind == 4):
            nextanchor = lineanchors[(self.orientation-1) % 4]
            self.x-=self.anchor[1]-nextanchor[1]
            self.y-=self.anchor[0]-nextanchor[0]
            self.anchor = nextanchor

    def clone(self):
        clone = Tetromino(self.x, self.y, self.kind)
        clone.shape = self.shape
        clone.width = self.width
        clone.height = self.height
        clone.anchor = self.anchor
        clone.orientation = self.orientation
        return clone


    def update(self, x, y=0):
        self.y +=y
        self.x +=x

    def render(self, screen, offX, offY, brightness = 1):
        for i in range(len(self.shape)):
            for j in range(len(self.shape[i])):
                if self.shape[i][j] == 1:
                    screen.blit(blocks[self.kind], ((j+self.x +offX)*BLOCKSIZE, (i + self.y +offY)*BLOCKSIZE))
                    if brightness < 1:
                        shade = pygame.Surface((BLOCKSIZE, BLOCKSIZE), pygame.SRCALPHA)
                        shade.fill((0, 0, 0, int(255*(1-brightness))))
                        screen.blit(shade, ((j + self.x + offX) * BLOCKSIZE, (i + self.y + offY) * BLOCKSIZE))
    
    def render_small(self, screen, offX, offY):
        block_size = SMALL_BLOCK_SIZE
        
        center_offset_x = (4 - self.width) * block_size // 2
        center_offset_y = (3 - self.height) * block_size // 2
        
        for i in range(len(self.shape)):
            for j in range(len(self.shape[i])):
                if self.shape[i][j] == 1:
                    x = (offX * BLOCKSIZE) + center_offset_x + j * block_size
                    y = (offY * BLOCKSIZE) + center_offset_y + i * block_size
                    
                    pygame.draw.rect(screen, self.color, (x, y, block_size, block_size))
                    pygame.draw.rect(screen, PIXEL_BLACK, (x, y, block_size, block_size), 1)
