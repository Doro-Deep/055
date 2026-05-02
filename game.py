import pygame
import sys
from settings import *
from player import Player
from level import LevelManager
from utils import FontManager


class Game:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock
        self.state = MENU_STATE
        
        self.font_manager = FontManager()
        
        self.player = Player(100, 300)
        self.level_manager = LevelManager()
        self.current_level = None
        
        self.score = 0
        self.high_score = 0
        self.lives = 3
        
        self.frame_count = 0
        self.transition_alpha = 0
        
        self.keys_pressed = {}
        
        self._init_display()
    
    def _init_display(self):
        pygame.display.set_caption("像素屋顶小猫冒险")
        pygame.display.set_icon(self._create_icon())
    
    def _create_icon(self):
        icon = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.rect(icon, ORANGE, (8, 8, 16, 16))
        pygame.draw.rect(icon, BROWN, (10, 8, 4, 4))
        pygame.draw.rect(icon, BROWN, (18, 8, 4, 4))
        return icon
    
    def _render_text(self, text, size, color, bold=False):
        return self.font_manager.render_text(text, size, color, bold)
    
    def _render_text_center(self, text, size, color, center_x, center_y, bold=False):
        text_surface = self._render_text(text, size, color, bold)
        text_rect = text_surface.get_rect(center=(center_x, center_y))
        self.screen.blit(text_surface, text_rect)
        return text_rect
    
    def handle_events(self):
        try:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                
                if event.type == pygame.KEYDOWN:
                    self.keys_pressed[event.key] = True
                    
                    if self.state == MENU_STATE:
                        if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                            self._start_new_game()
                    
                    elif self.state == PLAYING_STATE:
                        if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                            self.player.jump()
                        elif event.key == pygame.K_ESCAPE:
                            self.state = PAUSE_STATE
                    
                    elif self.state == PAUSE_STATE:
                        if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                            self.state = PLAYING_STATE
                        elif event.key == pygame.K_q:
                            self.state = MENU_STATE
                    
                    elif self.state == GAMEOVER_STATE:
                        if event.key == pygame.K_r:
                            self._retry_level()
                        elif event.key == pygame.K_ESCAPE:
                            self.state = MENU_STATE
                    
                    elif self.state == LEVEL_COMPLETE_STATE:
                        if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                            if self.level_manager.is_last_level():
                                self._show_victory()
                            else:
                                self._next_level()
                
                elif event.type == pygame.KEYUP:
                    if event.key in self.keys_pressed:
                        del self.keys_pressed[event.key]
                
                elif event.type == pygame.ACTIVEEVENT:
                    pass
        
        except Exception as e:
            print(f"事件处理错误: {e}")
        
        return True
    
    def _start_new_game(self):
        self.level_manager = LevelManager()
        self.score = 0
        self.lives = 3
        self.current_level = self.level_manager.get_level()
        self.player = Player(100, 300)
        self.state = PLAYING_STATE
    
    def _next_level(self):
        if self.level_manager.next_level():
            self.current_level = self.level_manager.get_level()
            self.player = Player(100, 300)
            self.state = PLAYING_STATE
    
    def _retry_level(self):
        if self.lives > 0:
            self.lives -= 1
            self.current_level = self.level_manager.get_level()
            self.player = Player(100, 300)
            self.state = PLAYING_STATE
        else:
            self.state = MENU_STATE
    
    def _show_victory(self):
        if self.score > self.high_score:
            self.high_score = self.score
        self.state = MENU_STATE
    
    def update(self):
        if self.state != PLAYING_STATE:
            return
        
        try:
            self.frame_count += 1
            
            left_pressed = pygame.K_LEFT in self.keys_pressed or pygame.K_a in self.keys_pressed
            right_pressed = pygame.K_RIGHT in self.keys_pressed or pygame.K_d in self.keys_pressed
            
            if left_pressed:
                self.player.move_left()
            elif right_pressed:
                self.player.move_right()
            else:
                self.player.stop()
            
            if self.current_level:
                self.current_level.update()
                self.player.update(self.current_level.platforms, self.current_level.world_offset)
                
                for collectible in self.current_level.collectibles:
                    if not collectible.collected and self.player.rect.colliderect(collectible.rect):
                        self.score += collectible.collect()
                
                for enemy in self.current_level.enemies:
                    if self.player.rect.colliderect(enemy.rect):
                        self._player_hit()
                
                if self.player.rect.top > SCREEN_HEIGHT + 50:
                    self._player_hit()
                
                if self.current_level.completed:
                    self.state = LEVEL_COMPLETE_STATE
        
        except Exception as e:
            print(f"更新错误: {e}")
    
    def _player_hit(self):
        if self.lives > 0:
            self.lives -= 1
            if self.lives <= 0:
                if self.score > self.high_score:
                    self.high_score = self.score
                self.state = GAMEOVER_STATE
            else:
                self.player = Player(100, 300)
        else:
            if self.score > self.high_score:
                self.high_score = self.score
            self.state = GAMEOVER_STATE
    
    def draw_background(self):
        try:
            self.screen.fill(SKY_BLUE)
            
            pygame.draw.rect(self.screen, WHITE, (100, 50, 60, 40))
            pygame.draw.rect(self.screen, WHITE, (80, 60, 40, 30))
            pygame.draw.rect(self.screen, WHITE, (130, 65, 40, 25))
            
            pygame.draw.rect(self.screen, WHITE, (500, 80, 50, 30))
            pygame.draw.rect(self.screen, WHITE, (480, 90, 30, 20))
            pygame.draw.rect(self.screen, WHITE, (520, 95, 30, 15))
            
            pygame.draw.rect(self.screen, WHITE, (700, 40, 45, 25))
            pygame.draw.rect(self.screen, WHITE, (680, 50, 25, 15))
            pygame.draw.rect(self.screen, WHITE, (715, 52, 25, 12))
            
            pygame.draw.rect(self.screen, GRAY, (0, 540, SCREEN_WIDTH, 60))
        
        except Exception as e:
            print(f"背景绘制错误: {e}")
    
    def draw_ui(self):
        try:
            self._render_text_center(f"分数: {self.score}", 32, BLACK, 70, 20)
            self._render_text_center(f"最高分: {self.high_score}", 28, BLACK, 80, 50)
            self._render_text_center(f"生命: {self.lives}", 28, RED, 70, 80)
            
            if self.current_level:
                self._render_text_center(f"第 {self.level_manager.current_level} 关", 28, BLACK, SCREEN_WIDTH - 70, 20)
                
                progress = self.current_level.get_progress()
                pygame.draw.rect(self.screen, BLACK, (SCREEN_WIDTH - 220, 50, 200, 20), 2)
                pygame.draw.rect(self.screen, GREEN, (SCREEN_WIDTH - 218, 52, (progress * 1.96), 16))
                self._render_text_center(f"{progress}%", 24, BLACK, SCREEN_WIDTH - 120, 60)
        
        except Exception as e:
            print(f"UI绘制错误: {e}")
    
    def draw_menu(self):
        try:
            self.draw_background()
            
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            self.screen.blit(overlay, (0, 0))
            
            self._render_text_center("像素屋顶小猫冒险", 64, WHITE, SCREEN_WIDTH // 2, 120, True)
            
            cat_x, cat_y = SCREEN_WIDTH // 2 - 40, 160
            pygame.draw.rect(self.screen, ORANGE, (cat_x + 16, cat_y + 24, 48, 40))
            pygame.draw.rect(self.screen, ORANGE, (cat_x + 4, cat_y + 8, 40, 36))
            pygame.draw.rect(self.screen, ORANGE, (cat_x + 4, cat_y, 12, 12))
            pygame.draw.rect(self.screen, ORANGE, (cat_x + 32, cat_y, 12, 12))
            pygame.draw.rect(self.screen, BROWN, (cat_x + 8, cat_y + 4, 4, 4))
            pygame.draw.rect(self.screen, BROWN, (cat_x + 36, cat_y + 4, 4, 4))
            pygame.draw.rect(self.screen, BLACK, (cat_x + 12, cat_y + 16, 8, 8))
            pygame.draw.rect(self.screen, BLACK, (cat_x + 28, cat_y + 16, 8, 8))
            pygame.draw.rect(self.screen, WHITE, (cat_x + 16, cat_y + 18, 4, 4))
            pygame.draw.rect(self.screen, WHITE, (cat_x + 32, cat_y + 18, 4, 4))
            pygame.draw.rect(self.screen, BROWN, (cat_x + 20, cat_y + 28, 8, 4))
            
            instructions = [
                ("← → 或 A D : 移动", WHITE),
                ("空格 或 ↑ : 跳跃/二段跳", WHITE),
                ("ESC : 暂停", WHITE),
                ("收集金币/鱼干 : 加分", YELLOW),
                ("躲避敌人 : 保命", RED)
            ]
            
            for i, (text, color) in enumerate(instructions):
                self._render_text_center(text, 28, color, SCREEN_WIDTH // 2, 280 + i * 40)
            
            self._render_text_center("按 空格 或 回车 开始游戏", 36, WHITE, SCREEN_WIDTH // 2, 520)
        
        except Exception as e:
            print(f"菜单绘制错误: {e}")
    
    def draw_pause(self):
        try:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.screen.blit(overlay, (0, 0))
            
            self._render_text_center("游戏暂停", 56, WHITE, SCREEN_WIDTH // 2, 200, True)
            self._render_text_center("按 ESC 或 P 继续游戏", 32, WHITE, SCREEN_WIDTH // 2, 300)
            self._render_text_center("按 Q 返回主菜单", 32, WHITE, SCREEN_WIDTH // 2, 350)
        
        except Exception as e:
            print(f"暂停绘制错误: {e}")
    
    def draw_gameover(self):
        try:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            self._render_text_center("游戏结束", 56, RED, SCREEN_WIDTH // 2, 180, True)
            self._render_text_center(f"最终分数: {self.score}", 40, WHITE, SCREEN_WIDTH // 2, 280)
            self._render_text_center(f"最高分: {self.high_score}", 36, YELLOW, SCREEN_WIDTH // 2, 330)
            self._render_text_center(f"剩余生命: {self.lives}", 28, WHITE, SCREEN_WIDTH // 2, 400)
            
            if self.lives > 0:
                self._render_text_center("按 R 重试本关", 28, GREEN, SCREEN_WIDTH // 2, 460)
            
            self._render_text_center("按 ESC 返回主菜单", 28, WHITE, SCREEN_WIDTH // 2, 510)
        
        except Exception as e:
            print(f"游戏结束绘制错误: {e}")
    
    def draw_level_complete(self):
        try:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            self.screen.blit(overlay, (0, 0))
            
            self._render_text_center("关卡完成!", 56, GREEN, SCREEN_WIDTH // 2, 180, True)
            self._render_text_center(f"第 {self.level_manager.current_level} 关 通过!", 40, WHITE, SCREEN_WIDTH // 2, 280)
            self._render_text_center(f"当前分数: {self.score}", 36, YELLOW, SCREEN_WIDTH // 2, 340)
            
            if self.level_manager.is_last_level():
                self._render_text_center("恭喜通关所有关卡!", 36, GOLD, SCREEN_WIDTH // 2, 420)
            
            self._render_text_center("按 空格 或 回车 继续", 28, WHITE, SCREEN_WIDTH // 2, 490)
        
        except Exception as e:
            print(f"关卡完成绘制错误: {e}")
    
    def draw(self):
        try:
            if self.state == MENU_STATE:
                self.draw_menu()
            
            elif self.state == PLAYING_STATE:
                self.draw_background()
                
                if self.current_level:
                    self.current_level.platforms.draw(self.screen)
                    self.current_level.collectibles.draw(self.screen)
                    self.current_level.enemies.draw(self.screen)
                
                self.screen.blit(self.player.image, self.player.rect)
                
                self.draw_ui()
            
            elif self.state == PAUSE_STATE:
                self.draw_background()
                
                if self.current_level:
                    self.current_level.platforms.draw(self.screen)
                    self.current_level.collectibles.draw(self.screen)
                    self.current_level.enemies.draw(self.screen)
                
                self.screen.blit(self.player.image, self.player.rect)
                
                self.draw_ui()
                self.draw_pause()
            
            elif self.state == GAMEOVER_STATE:
                self.draw_background()
                self.draw_gameover()
            
            elif self.state == LEVEL_COMPLETE_STATE:
                self.draw_background()
                self.draw_level_complete()
            
            pygame.display.update()
        
        except Exception as e:
            print(f"绘制错误: {e}")
            pygame.display.update()
    
    def run(self):
        running = True
        
        print("游戏启动中...")
        print(f"屏幕分辨率: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        print(f"FPS: {FPS}")
        
        try:
            while running:
                running = self.handle_events()
                self.update()
                self.draw()
                
                self.clock.tick(FPS)
        
        except KeyboardInterrupt:
            print("\n游戏被用户中断")
        
        except Exception as e:
            print(f"游戏运行错误: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            print("正在退出游戏...")
            pygame.quit()
            sys.exit()
