import pygame
import random
from settings import *


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type, world_offset=0):
        super().__init__()
        self.type = enemy_type
        self.world_offset = world_offset
        self.frame_count = 0
        
        if enemy_type == "pigeon":
            self.width = 24
            self.height = 24
            self.velocity_y = 0
            self.float_offset = random.random() * 3.14159 * 2
            self.base_y = y
        elif enemy_type == "water":
            self.width = 60
            self.height = 16
            self.velocity_y = 0
        elif enemy_type == "rock":
            self.width = 16
            self.height = 16
            self.velocity_y = 0
        elif enemy_type == "spike":
            self.width = 32
            self.height = 24
            self.velocity_y = 0
        
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self._draw_sprite()
    
    def _draw_sprite(self):
        self.image.fill((0, 0, 0, 0))
        
        if self.type == "pigeon":
            pygame.draw.rect(self.image, GRAY, (4, 8, 16, 12))
            pygame.draw.rect(self.image, GRAY, (0, 4, 12, 12))
            pygame.draw.rect(self.image, BLACK, (8, 8, 3, 3))
            pygame.draw.rect(self.image, YELLOW, (10, 12, 6, 3))
            wing_offset = 0 if self.frame_count % 20 < 10 else -4
            pygame.draw.rect(self.image, LIGHT_GRAY, (8, 6 + wing_offset, 12, 4))
            pygame.draw.rect(self.image, LIGHT_GRAY, (8, 18 - wing_offset, 12, 4))
            pygame.draw.rect(self.image, GRAY, (18, 10, 6, 8))
        
        elif self.type == "water":
            pygame.draw.rect(self.image, BLUE, (0, 4, self.width, 8))
            pygame.draw.rect(self.image, SKY_BLUE, (4, 5, self.width // 2, 3))
            pygame.draw.rect(self.image, DARK_GRAY, (-2, 0, self.width + 4, 4))
            pygame.draw.rect(self.image, DARK_GRAY, (-2, 12, self.width + 4, 4))
        
        elif self.type == "rock":
            pygame.draw.polygon(self.image, DARK_GRAY, [
                (8, 0), (16, 8), (14, 16), (2, 16), (0, 8)
            ])
            pygame.draw.polygon(self.image, GRAY, [
                (6, 2), (12, 2), (14, 6), (8, 8)
            ])
            pygame.draw.line(self.image, BLACK, (10, 4), (8, 12), 1)
        
        elif self.type == "spike":
            for i in range(0, self.width, 8):
                pygame.draw.polygon(self.image, DARK_GRAY, [
                    (i, self.height),
                    (i + 4, 0),
                    (i + 8, self.height)
                ])
            for i in range(0, self.width, 8):
                pygame.draw.polygon(self.image, GRAY, [
                    (i + 2, self.height),
                    (i + 4, 4),
                    (i + 5, self.height)
                ])
    
    def update(self, scroll_speed=0, world_offset=0):
        self.frame_count += 1
        self.world_offset = world_offset
        
        if scroll_speed > 0:
            self.rect.x -= scroll_speed
        
        if self.type == "pigeon":
            import math
            self.float_offset += 0.05
            self.rect.y = self.base_y + int(10 * math.sin(self.float_offset))
        
        if self.type == "rock":
            self.velocity_y += GRAVITY * 0.5
            self.rect.y += self.velocity_y
        
        self._draw_sprite()
    
    def get_relative_rect(self, world_offset):
        return pygame.Rect(self.rect.x - world_offset, self.rect.y, self.width, self.height)
    
    def off_screen(self, world_offset=0):
        screen_rect = pygame.Rect(world_offset, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        return (self.rect.x + self.width < screen_rect.left or 
                self.rect.y > SCREEN_HEIGHT + 50)


class EnemyFactory:
    @staticmethod
    def create_pigeon(x, y, world_offset=0):
        return Enemy(x, y, "pigeon", world_offset)
    
    @staticmethod
    def create_water(x, y, world_offset=0):
        return Enemy(x, y, "water", world_offset)
    
    @staticmethod
    def create_rock(x, world_offset=0):
        return Enemy(x, -50, "rock", world_offset)
    
    @staticmethod
    def create_spike(x, y, world_offset=0):
        return Enemy(x, y, "spike", world_offset)
    
    @staticmethod
    def create_random(x, y, world_offset=0):
        enemy_types = ["pigeon", "water", "rock", "spike"]
        enemy_type = random.choice(enemy_types)
        
        if enemy_type == "rock":
            return Enemy(x, -50, "rock", world_offset)
        elif enemy_type == "spike":
            return Enemy(x, y - 24, "spike", world_offset)
        elif enemy_type == "pigeon":
            return Enemy(x, y - 60 - random.randint(20, 50), "pigeon", world_offset)
        else:
            return Enemy(x, y - 16, "water", world_offset)
