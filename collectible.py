import pygame
import math
from settings import *


class Collectible(pygame.sprite.Sprite):
    def __init__(self, x, y, collectible_type="coin", world_offset=0):
        super().__init__()
        self.type = collectible_type
        self.world_offset = world_offset
        self.collected = False
        self.frame_count = 0
        self.float_offset = 0
        
        if collectible_type == "coin":
            self.width = 24
            self.height = 24
            self.value = 10
        elif collectible_type == "fish":
            self.width = 32
            self.height = 20
            self.value = 25
        elif collectible_type == "star":
            self.width = 28
            self.height = 28
            self.value = 50
        
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.base_y = y
        
        self._draw_sprite()
    
    def _draw_sprite(self):
        self.image.fill((0, 0, 0, 0))
        
        if self.type == "coin":
            pygame.draw.circle(self.image, GOLD, (12, 12), 10)
            pygame.draw.circle(self.image, YELLOW, (12, 12), 7)
            pygame.draw.circle(self.image, GOLD, (12, 12), 4)
            pygame.draw.rect(self.image, (255, 230, 150), (8, 8, 2, 2))
        
        elif self.type == "fish":
            pygame.draw.rect(self.image, BROWN, (4, 6, 20, 8))
            pygame.draw.rect(self.image, BROWN, (0, 4, 8, 12))
            pygame.draw.polygon(self.image, BROWN, [
                (24, 6), (32, 2), (32, 18), (24, 14)
            ])
            pygame.draw.rect(self.image, BLACK, (2, 8, 2, 2))
            pygame.draw.rect(self.image, YELLOW, (8, 7, 12, 2))
        
        elif self.type == "star":
            points = [
                (14, 0), (17, 10), (28, 10), (19, 17),
                (22, 28), (14, 21), (6, 28), (9, 17),
                (0, 10), (11, 10)
            ]
            pygame.draw.polygon(self.image, YELLOW, points)
            pygame.draw.polygon(self.image, GOLD, [
                (14, 4), (16, 11), (23, 11), (17, 16),
                (19, 23), (14, 18), (9, 23), (11, 16),
                (5, 11), (12, 11)
            ])
    
    def update(self, scroll_speed=0, world_offset=0):
        self.frame_count += 1
        self.world_offset = world_offset
        
        if scroll_speed > 0:
            self.rect.x -= scroll_speed
        
        self.float_offset = (self.float_offset + 0.1) % (2 * math.pi)
        self.rect.y = self.base_y + int(6 * math.sin(self.float_offset))
        
        self._draw_sprite()
    
    def get_relative_rect(self, world_offset):
        return pygame.Rect(self.rect.x - world_offset, self.rect.y, self.width, self.height)
    
    def off_screen(self, world_offset=0):
        screen_rect = pygame.Rect(world_offset, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        return self.rect.x + self.width < screen_rect.left
    
    def collect(self):
        self.collected = True
        return self.value


class CollectibleFactory:
    @staticmethod
    def create_coin(x, y, world_offset=0):
        return Collectible(x, y, "coin", world_offset)
    
    @staticmethod
    def create_fish(x, y, world_offset=0):
        return Collectible(x, y, "fish", world_offset)
    
    @staticmethod
    def create_star(x, y, world_offset=0):
        return Collectible(x, y, "star", world_offset)
    
    @staticmethod
    def create_random(x, y, world_offset=0):
        import random
        types = ["coin", "coin", "coin", "fish", "star"]
        collectible_type = random.choice(types)
        return Collectible(x, y, collectible_type, world_offset)
