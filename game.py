import pygame
import sys
from settings import *
from player import Player
from level import LevelManager


class Game:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock
        self.state = MENU_STATE
        
        self.player = Player(100, 300)
        self.level_manager = LevelManager()
        self.current_level = None
        
        self.score = 0
        self.high_score = 0
        self.lives = 3
        
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        self.frame_count = 0
        self.transition_alpha = 0
        
        self.keys_pressed = {}
    
    def handle_events(self):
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
        
        self.frame_count += 1
        
        left_pressed = pygame.K_LEFT in self.keys_pressed or pygame.K_a in self.keys_pressed
        right_pressed = pygame.K_RIGHT in self.keys_pressed or pygame.K_d in self.keys_pressed
        
        if left_pressed:
            self.player.move_left()
        elif right_pressed:
            self.player.move_right()
        else:
            self.player.stop()
        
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
    
    def draw_ui(self):
        score_text = self.font_small.render(f"分数: {self.score}", True, BLACK)
        self.screen.blit(score_text, (20, 20))
        
        high_score_text = self.font_small.render(f"最高分: {self.high_score}", True, BLACK)
        self.screen.blit(high_score_text, (20, 50))
        
        lives_text = self.font_small.render(f"生命: {self.lives}", True, RED)
        self.screen.blit(lives_text, (20, 80))
        
        if self.current_level:
            level_text = self.font_small.render(f"第 {self.level_manager.current_level} 关", True, BLACK)
            self.screen.blit(level_text, (SCREEN_WIDTH - 120, 20))
            
            progress = self.current_level.get_progress()
            pygame.draw.rect(self.screen, BLACK, (SCREEN_WIDTH - 220, 50, 200, 20), 2)
            pygame.draw.rect(self.screen, GREEN, (SCREEN_WIDTH - 218, 52, (progress * 1.96), 16))
            progress_text = self.font_small.render(f"{progress}%", True, BLACK)
            self.screen.blit(progress_text, (SCREEN_WIDTH - 130, 48))
    
    def draw_menu(self):
        self.draw_background()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        title = self.font_large.render("像素屋顶小猫冒险", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        self.screen.blit(title, title_rect)
        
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
            rendered = self.font_small.render(text, True, color)
            rect = rendered.get_rect(center=(SCREEN_WIDTH // 2, 280 + i * 40))
            self.screen.blit(rendered, rect)
        
        start_text = self.font_medium.render("按 空格 或 回车 开始游戏", True, WHITE)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, 520))
        self.screen.blit(start_text, start_rect)
    
    def draw_pause(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font_large.render("游戏暂停", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(pause_text, pause_rect)
        
        resume_text = self.font_small.render("按 ESC 或 P 继续游戏", True, WHITE)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(resume_text, resume_rect)
        
        quit_text = self.font_small.render("按 Q 返回主菜单", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
        self.screen.blit(quit_text, quit_rect)
    
    def draw_gameover(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        gameover_text = self.font_large.render("游戏结束", True, RED)
        gameover_rect = gameover_text.get_rect(center=(SCREEN_WIDTH // 2, 180))
        self.screen.blit(gameover_text, gameover_rect)
        
        final_score = self.font_medium.render(f"最终分数: {self.score}", True, WHITE)
        final_rect = final_score.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.screen.blit(final_score, final_rect)
        
        high_text = self.font_medium.render(f"最高分: {self.high_score}", True, YELLOW)
        high_rect = high_text.get_rect(center=(SCREEN_WIDTH // 2, 330))
        self.screen.blit(high_text, high_rect)
        
        lives_text = self.font_small.render(f"剩余生命: {self.lives}", True, WHITE)
        lives_rect = lives_text.get_rect(center=(SCREEN_WIDTH // 2, 400))
        self.screen.blit(lives_text, lives_rect)
        
        if self.lives > 0:
            retry_text = self.font_small.render("按 R 重试本关", True, GREEN)
            retry_rect = retry_text.get_rect(center=(SCREEN_WIDTH // 2, 460))
            self.screen.blit(retry_text, retry_rect)
        
        menu_text = self.font_small.render("按 ESC 返回主菜单", True, WHITE)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, 510))
        self.screen.blit(menu_text, menu_rect)
    
    def draw_level_complete(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))
        
        complete_text = self.font_large.render("关卡完成!", True, GREEN)
        complete_rect = complete_text.get_rect(center=(SCREEN_WIDTH // 2, 180))
        self.screen.blit(complete_text, complete_rect)
        
        level_text = self.font_medium.render(f"第 {self.level_manager.current_level} 关 通过!", True, WHITE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.screen.blit(level_text, level_rect)
        
        score_text = self.font_medium.render(f"当前分数: {self.score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 340))
        self.screen.blit(score_text, score_rect)
        
        if self.level_manager.is_last_level():
            victory_text = self.font_medium.render("恭喜通关所有关卡!", True, GOLD)
            victory_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, 420))
            self.screen.blit(victory_text, victory_rect)
        
        next_text = self.font_small.render("按 空格 或 回车 继续", True, WHITE)
        next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, 490))
        self.screen.blit(next_text, next_rect)
    
    def draw(self):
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
        
        pygame.display.flip()
    
    def run(self):
        running = True
        
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
