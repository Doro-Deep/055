import pygame
from settings import *


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.width = 40
        self.height = 36
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.jump_count = 0
        self.max_jumps = 2
        self.facing_right = True
        self.frame_count = 0
        
        self._draw_sprite()
    
    def _draw_sprite(self):
        self.image.fill((0, 0, 0, 0))
        
        body_x, body_y = 8, 12
        body_w, body_h = 24, 20
        pygame.draw.rect(self.image, ORANGE, (body_x, body_y, body_w, body_h))
        
        head_x, head_y = 2, 4
        head_w, head_h = 20, 18
        pygame.draw.rect(self.image, ORANGE, (head_x, head_y, head_w, head_h))
        
        pygame.draw.rect(self.image, ORANGE, (2, 0, 6, 6))
        pygame.draw.rect(self.image, ORANGE, (16, 0, 6, 6))
        
        pygame.draw.rect(self.image, BROWN, (4, 2, 2, 2))
        pygame.draw.rect(self.image, BROWN, (18, 2, 2, 2))
        
        eye_offset = 0 if self.facing_right else 0
        pygame.draw.rect(self.image, BLACK, (6 + eye_offset, 8, 4, 4))
        pygame.draw.rect(self.image, BLACK, (14 + eye_offset, 8, 4, 4))
        
        pygame.draw.rect(self.image, WHITE, (8, 9, 2, 2))
        pygame.draw.rect(self.image, WHITE, (16, 9, 2, 2))
        
        pygame.draw.rect(self.image, BROWN, (10, 14, 4, 2))
        
        pygame.draw.rect(self.image, BLACK, (10, 16, 1, 1))
        pygame.draw.rect(self.image, BLACK, (13, 16, 1, 1))
        
        if not self.on_ground:
            pygame.draw.rect(self.image, ORANGE, (28, 14, 8, 4))
            pygame.draw.rect(self.image, ORANGE, (32, 10, 4, 4))
        else:
            pygame.draw.rect(self.image, ORANGE, (28, 14, 8, 4))
            pygame.draw.rect(self.image, ORANGE, (32, 18, 4, 4))
        
        pygame.draw.rect(self.image, ORANGE, (10, 28, 6, 8))
        pygame.draw.rect(self.image, ORANGE, (24, 28, 6, 8))
        
        pygame.draw.rect(self.image, BROWN, (12, 14, 2, 6))
        pygame.draw.rect(self.image, BROWN, (20, 14, 2, 6))
        pygame.draw.rect(self.image, BROWN, (8, 6, 2, 4))
        pygame.draw.rect(self.image, BROWN, (14, 6, 2, 4))
    
    def move_left(self):
        self.velocity_x = -MOVE_SPEED
        self.facing_right = False
    
    def move_right(self):
        self.velocity_x = MOVE_SPEED
        self.facing_right = True
    
    def stop(self):
        self.velocity_x = 0
    
    def jump(self):
        if self.jump_count < self.max_jumps:
            self.velocity_y = JUMP_FORCE
            self.jump_count += 1
            self.on_ground = False
    
    def check_platform_collision(self, platforms):
        self.on_ground = False
        
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0:
                    if self.rect.bottom - self.velocity_y <= platform.rect.top:
                        self.rect.bottom = platform.rect.top
                        self.velocity_y = 0
                        self.on_ground = True
                        self.jump_count = 0
                elif self.velocity_y < 0:
                    if self.rect.top - self.velocity_y >= platform.rect.bottom:
                        self.rect.top = platform.rect.bottom
                        self.velocity_y = 0
                
                if self.velocity_x > 0:
                    if self.rect.right - self.velocity_x <= platform.rect.left:
                        self.rect.right = platform.rect.left
                elif self.velocity_x < 0:
                    if self.rect.left - self.velocity_x >= platform.rect.right:
                        self.rect.left = platform.rect.right
    
    def update(self, platforms, world_offset=0):
        self.frame_count += 1
        
        self.velocity_y += GRAVITY
        
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        self.check_platform_collision(platforms)
        
        if self.rect.left < 0:
            self.rect.left = 0
        
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        
        self._draw_sprite()
    
    def get_relative_rect(self, world_offset):
        return pygame.Rect(self.rect.x - world_offset, self.rect.y, self.width, self.height)
    
    def reset(self, x, y):
        self.rect.x = x
        self.rect.y = y
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.jump_count = 0
        self.facing_right = True
