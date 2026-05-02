import pygame
import random
from settings import *
from enemy import EnemyFactory
from collectible import CollectibleFactory


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height=60, platform_type="roof"):
        super().__init__()
        self.width = width
        self.height = height
        self.type = platform_type
        self.scored = False
        
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self._draw_sprite()
    
    def _draw_sprite(self):
        self.image.fill((0, 0, 0, 0))
        
        if self.type == "roof":
            pygame.draw.rect(self.image, DARK_GRAY, (0, 0, self.width, self.height))
            for i in range(0, self.width, 8):
                pygame.draw.rect(self.image, GRAY, (i, 0, 4, self.height))
            pygame.draw.rect(self.image, BLACK, (0, self.height - 4, self.width, 4))
            pygame.draw.rect(self.image, LIGHT_GRAY, (0, 0, self.width, 4))
        
        elif self.type == "grass":
            pygame.draw.rect(self.image, GREEN, (0, 0, self.width, self.height))
            pygame.draw.rect(self.image, (50, 160, 50), (0, 0, self.width, 15))
            for i in range(0, self.width, 12):
                pygame.draw.rect(self.image, (30, 140, 30), (i, 0, 3, 10))
                pygame.draw.rect(self.image, (70, 180, 70), (i + 6, 0, 3, 8))
        
        elif self.type == "ice":
            pygame.draw.rect(self.image, SKY_BLUE, (0, 0, self.width, self.height))
            pygame.draw.rect(self.image, (173, 216, 230), (0, 0, self.width, 10))
            for i in range(0, self.width, 20):
                pygame.draw.rect(self.image, WHITE, (i + 5, 5, 8, 4))
        
        elif self.type == "lava_edge":
            pygame.draw.rect(self.image, BLACK, (0, 0, self.width, self.height))
            pygame.draw.rect(self.image, RED, (0, 0, self.width, 8))
            pygame.draw.rect(self.image, ORANGE, (2, 2, self.width - 4, 4))
    
    def update(self, scroll_speed=0):
        if scroll_speed > 0:
            self.rect.x -= scroll_speed
    
    def get_relative_rect(self, world_offset):
        return pygame.Rect(self.rect.x - world_offset, self.rect.y, self.width, self.height)
    
    def off_screen(self, world_offset=0):
        screen_rect = pygame.Rect(world_offset, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        return self.rect.x + self.width < screen_rect.left


class Level:
    def __init__(self, level_number=1):
        self.level_number = level_number
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.collectibles = pygame.sprite.Group()
        
        self.world_offset = 0
        self.scroll_speed = SCROLL_SPEED + (level_number - 1) * 0.5
        self.spawn_timer = 0
        self.frame_count = 0
        
        self.difficulty = level_number
        self.goal_distance = 3000 + (level_number - 1) * 1000
        self.current_distance = 0
        self.completed = False
        
        self._create_initial_platforms()
    
    def _create_initial_platforms(self):
        platform_types = ["roof", "grass", "ice", "lava_edge"]
        platform_type = platform_types[(self.level_number - 1) % len(platform_types)]
        
        self.platforms.add(Platform(0, 450, 500, 60, platform_type))
        self.platforms.add(Platform(550, 420, 300, 60, platform_type))
        self.platforms.add(Platform(900, 460, 350, 60, platform_type))
        self.platforms.add(Platform(1300, 400, 250, 60, platform_type))
        self.platforms.add(Platform(1600, 440, 400, 60, platform_type))
        
        self._add_collectibles_to_platforms()
    
    def _add_collectibles_to_platforms(self):
        for platform in self.platforms:
            if platform.rect.x > 200 and random.random() < 0.6:
                x = platform.rect.x + random.randint(30, platform.width - 60)
                y = platform.rect.y - 50 - random.randint(0, 30)
                collectible = CollectibleFactory.create_random(x, y)
                self.collectibles.add(collectible)
    
    def spawn_platform(self):
        platform_list = sorted(self.platforms, key=lambda p: p.rect.x)
        
        if not platform_list:
            return
        
        last_platform = platform_list[-1]
        
        if last_platform.rect.x + last_platform.width < SCREEN_WIDTH + 500:
            gap = random.randint(100, 200) + int(self.difficulty * 15)
            new_x = last_platform.rect.x + last_platform.width + gap
            new_y = random.randint(350, 480)
            
            width = random.randint(150, 400) - int(self.difficulty * 15)
            width = max(100, width)
            
            platform_types = ["roof", "grass", "ice", "lava_edge"]
            platform_type = platform_types[(self.level_number - 1) % len(platform_types)]
            
            new_platform = Platform(new_x, new_y, width, 60, platform_type)
            self.platforms.add(new_platform)
            
            if random.random() < 0.5:
                x = new_x + random.randint(30, width - 60)
                y = new_y - 50 - random.randint(0, 30)
                collectible = CollectibleFactory.create_random(x, y)
                self.collectibles.add(collectible)
    
    def spawn_enemies(self):
        self.spawn_timer += 1
        
        spawn_interval = max(40, 100 - self.difficulty * 8)
        
        if self.spawn_timer > spawn_interval:
            self.spawn_timer = 0
            
            if random.random() < 0.6:
                platform_list = [p for p in self.platforms 
                                if p.rect.x > SCREEN_WIDTH // 2 and p.width > 80]
                
                if platform_list:
                    platform = random.choice(platform_list)
                    x = platform.rect.x + random.randint(40, platform.width - 80)
                    y = platform.rect.y
                    
                    enemy = EnemyFactory.create_random(x, y)
                    self.enemies.add(enemy)
    
    def update(self):
        self.frame_count += 1
        self.current_distance += self.scroll_speed
        
        if self.current_distance >= self.goal_distance:
            self.completed = True
        
        self.spawn_platform()
        self.spawn_enemies()
        
        self.platforms.update(self.scroll_speed)
        self.enemies.update(self.scroll_speed, self.world_offset)
        self.collectibles.update(self.scroll_speed, self.world_offset)
        
        self.platforms = pygame.sprite.Group(
            [p for p in self.platforms if not p.off_screen(self.world_offset)]
        )
        self.enemies = pygame.sprite.Group(
            [e for e in self.enemies if not e.off_screen(self.world_offset)]
        )
        self.collectibles = pygame.sprite.Group(
            [c for c in self.collectibles if not c.off_screen(self.world_offset) and not c.collected]
        )
    
    def get_progress(self):
        return min(100, int((self.current_distance / self.goal_distance) * 100))
    
    def reset(self):
        self.__init__(self.level_number)


class LevelManager:
    def __init__(self):
        self.current_level = 1
        self.max_unlocked = 1
        self.total_levels = 5
    
    def get_level(self):
        return Level(self.current_level)
    
    def next_level(self):
        if self.current_level < self.total_levels:
            self.current_level += 1
            if self.current_level > self.max_unlocked:
                self.max_unlocked = self.current_level
            return True
        return False
    
    def select_level(self, level):
        if 1 <= level <= self.max_unlocked:
            self.current_level = level
            return True
        return False
    
    def is_last_level(self):
        return self.current_level >= self.total_levels
