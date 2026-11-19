import pygame
import random
import sys
import math
import time

import settings
import utils
import audio
from particles import Particle, ParticleSystemManager
from physics import Ball, Catcher, collide_circle_segment

# Initialize pygame
pygame.init()

screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Catch The Ball - Realistic Physics Edition")
clock = pygame.time.Clock()

class ScreenShake:
    def __init__(self):
        self.intensity = 0
        self.duration = 0.0
        
    def trigger(self, intensity, duration):
        self.intensity = max(self.intensity, intensity)
        self.duration = max(self.duration, duration)
        
    def update(self, dt):
        if self.duration > 0:
            self.duration -= dt
            if self.duration <= 0:
                self.intensity = 0
                
    def get_offset(self):
        if self.duration > 0:
            ox = random.uniform(-self.intensity, self.intensity)
            oy = random.uniform(-self.intensity, self.intensity)
            return int(ox), int(oy)
        return 0, 0

# ==============================================================================
# MAIN GAME COORDINATOR
# ==============================================================================
class Game:
    def __init__(self):
        self.window = screen
        self.screen = pygame.Surface((settings.WIDTH, settings.HEIGHT))
        self.clock = clock
        self.running = True
        
        self.highscore = utils.load_high_score()
        
        # Audio Initialization
        audio.init_audio()
        self.sounds_bounce = {
            "rubber": audio.make_bounce_sound(340, 0.08, "rubber"),
            "tennis": audio.make_bounce_sound(480, 0.06, "tennis"),
            "bowling": audio.make_bounce_sound(120, 0.16, "bowling"),
            "beach": audio.make_bounce_sound(240, 0.12, "beach")
        }
        self.sound_catch = audio.make_catch_sound()
        self.sound_damage = audio.make_damage_sound()
        self.sound_game_over = audio.make_game_over_sound()
        self.sound_menu_ambience = audio.make_menu_ambience()
        self.menu_ambience_channel = None
        
        # Fonts
        try:
            self.font = pygame.font.Font(None, 30)
            self.font_small = pygame.font.Font(None, 18)
            self.font_large = pygame.font.Font(None, 50)
            self.font_huge = pygame.font.Font(None, 68)
        except Exception:
            self.font = pygame.font.SysFont("Arial", 26)
            self.font_small = pygame.font.SysFont("Arial", 16)
            self.font_large = pygame.font.SysFont("Arial", 44, bold=True)
            self.font_huge = pygame.font.SysFont("Arial", 60, bold=True)
            
        # Core States
        self.state = "MENU"
        self.score = 0
        self.lives = 4
        
        # Physic Simulation settings
        self.gravity = 800.0
        self.wind_x = 0.0
        self.wind_target_x = 0.0
        
        self.catcher = Catcher(settings.WIDTH // 2, settings.HEIGHT - 45)
        self.ball = None
        self.ball_queue = []
        
        self.particles = ParticleSystemManager()
        self.screen_shake = ScreenShake()
        self.start_menu_ambience()

    def start_menu_ambience(self):
        if self.sound_menu_ambience and (
            self.menu_ambience_channel is None or not self.menu_ambience_channel.get_busy()
        ):
            self.menu_ambience_channel = self.sound_menu_ambience.play(
                loops=-1, fade_ms=1200
            )

    def stop_menu_ambience(self):
        if self.menu_ambience_channel and self.menu_ambience_channel.get_busy():
            self.menu_ambience_channel.fadeout(900)
        self.menu_ambience_channel = None
        
    def start_game(self):
        self.stop_menu_ambience()
        self.score = 0
        self.lives = 3
        self.wind_x = 0.0
        self.wind_target_x = 0.0
        self.catcher.x = settings.WIDTH // 2
        self.catcher.vx = 0.0
        self.catcher.tilt_angle = 0.0
        
        self.ball_queue = [self.get_random_ball_type() for _ in range(2)]
        self.spawn_next_ball()
        
        self.particles.particles.clear()
        self.state = "PLAYING"

    def get_random_ball_type(self):
        if self.score < 3:
            choices = ["rubber"] * 4 + ["tennis"]
        elif self.score < 8:
            choices = ["rubber"] * 2 + ["tennis"] * 2 + ["beach"]
        else:
            choices = ["rubber", "tennis", "beach", "bowling"]

        # rare danger ball (appears anytime)
        if random.random() < 0.12:  # 12% chance
            return "danger"

        return random.choice(choices)
        
    def spawn_next_ball(self):
        btype = self.ball_queue.pop(0)
        self.ball_queue.append(self.get_random_ball_type())
        
        sx = random.randint(40, settings.WIDTH - 40)
        sy = -35
        self.ball = Ball(sx, sy, btype)
        
    def trigger_catch(self, ball):
    # DANGER BALL: punish instead of reward
     if ball.btype == "danger":
        self.lives -= 1
        if self.sound_damage:
            self.sound_damage.play()

        self.screen_shake.trigger(15, 0.3)
        self.particles.spawn_catch_confetti(ball.x, ball.y)
        
        if self.lives <= 0:
            self.state = "GAME_OVER"
            if self.score > self.highscore:
                self.highscore = self.score
                utils.save_high_score(self.highscore)
            if self.sound_game_over:
                self.sound_game_over.play()
        else:
            self.spawn_next_ball()
        return

    # normal scoring balls
     pts = 2 if ball.btype == "bowling" else 1
     self.score += pts

     if self.sound_catch:
        self.sound_catch.play()

     self.particles.spawn_catch_confetti(ball.x, ball.y)

     shake = 9 if ball.btype == "bowling" else 3
     self.screen_shake.trigger(shake, 0.14)

     self.spawn_next_ball()
        
    def trigger_miss(self, ball):
        # ❌ danger and bowling (grey) balls should NOT punish when missed
        if ball.btype in ("danger", "bowling"):
            if ball.btype == "danger":
                if self.sound_damage:
                    self.sound_damage.play()  # optional effect only
            self.spawn_next_ball()
            return

        # normal balls lose life
        self.lives -= 1
        
        if self.sound_damage:
            self.sound_damage.play()
            
        self.screen_shake.trigger(13, 0.36)
        
        for _ in range(12):
            vx = random.uniform(-90, 90)
            vy = random.uniform(-140, -40)
            self.particles.add_particle(Particle(
                ball.x, settings.HEIGHT - 5, vx, vy, ball.color, random.uniform(3, 5), random.uniform(0.3, 0.55)
            ))
            
        if self.lives <= 0:
            self.state = "GAME_OVER"
            if self.score > self.highscore:
                self.highscore = self.score
                utils.save_high_score(self.highscore)
            if self.sound_game_over:
                self.sound_game_over.play()
        else:
            self.spawn_next_ball()
            
    def play_bounce_sound(self, btype, intensity):
        snd = self.sounds_bounce.get(btype)
        if snd:
            vol = min(1.0, max(0.1, intensity * 0.002))
            snd.set_volume(vol)
            snd.play()
            
    def update_wind(self, dt):
        max_w = min(280.0, 100.0 + self.score * 7.5)
        if random.random() < 0.45 * dt:
            self.wind_target_x = random.uniform(-max_w, max_w)
        self.wind_x += (self.wind_target_x - self.wind_x) * 0.75 * dt

    def handle_collisions(self):
        ball = self.ball
        catcher = self.catcher
        
        # 1. Bounds Collisions (Left / Right Walls)
        if ball.x - ball.radius < 0:
            ball.x = ball.radius
            ball.vx = -ball.vx * ball.elasticity
            ball.angular_velocity = ball.vy / ball.radius
            ball.visual_stretch_x = max(0.6, 1.0 - abs(ball.vx) * 0.001)
            ball.visual_stretch_y = 1.0 / ball.visual_stretch_x
            ball.visual_phi = 0.0
            
            self.play_bounce_sound(ball.btype, abs(ball.vx))
            self.particles.spawn_bounce_sparks(0, ball.y, 1, 0, ball.color, abs(ball.vx))
            
        elif ball.x + ball.radius > settings.WIDTH:
            ball.x = settings.WIDTH - ball.radius
            ball.vx = -ball.vx * ball.elasticity
            ball.angular_velocity = -ball.vy / ball.radius
            ball.visual_stretch_x = max(0.6, 1.0 - abs(ball.vx) * 0.001)
            ball.visual_stretch_y = 1.0 / ball.visual_stretch_x
            ball.visual_phi = math.pi
            
            self.play_bounce_sound(ball.btype, abs(ball.vx))
            self.particles.spawn_bounce_sparks(settings.WIDTH, ball.y, -1, 0, ball.color, abs(ball.vx))
            
        # 2. Ceiling Bounds Collision
        if ball.y - ball.radius < 0:
            ball.y = ball.radius
            ball.vy = -ball.vy * ball.elasticity
            ball.visual_stretch_x = max(0.6, 1.0 - abs(ball.vy) * 0.001)
            ball.visual_stretch_y = 1.0 / ball.visual_stretch_x
            ball.visual_phi = math.pi / 2
            
            self.play_bounce_sound(ball.btype, abs(ball.vy))
            self.particles.spawn_bounce_sparks(ball.x, 0, 0, 1, ball.color, abs(ball.vy))
            
        # 3. Basket Collisions
        tl, bl, br, tr = catcher.get_segments()
        catcher_segments = [
            (tl, bl), # Left Wall
            (br, tr), # Right Wall
            (bl, br)  # Bottom Plate
        ]
        
        for p1, p2 in catcher_segments:
            collided, nx, ny, dist, px, py = collide_circle_segment(
                ball.x, ball.y, ball.radius,
                p1[0], p1[1], p2[0], p2[1]
            )
            if collided:
                if p1 == bl and p2 == br and ny < 0:
                    self.trigger_catch(ball)
                    return
                    
                overlap = ball.radius - dist
                ball.x += nx * overlap
                ball.y += ny * overlap
                
                rel_vx = ball.vx - catcher.vx
                rel_vy = ball.vy
                
                vn = rel_vx * nx + rel_vy * ny
                if vn < 0:
                    vn_new = -vn * ball.elasticity
                    tx = -ny
                    ty = nx
                    vt = rel_vx * tx + rel_vy * ty
                    vt_new = vt * ball.friction
                    
                    ball.vx = catcher.vx + vn_new * nx + vt_new * tx
                    ball.vy = vn_new * ny + vt_new * ty
                    ball.angular_velocity = -vt_new / ball.radius
                    
                    ball.visual_stretch_x = max(0.55, 1.0 - abs(vn) * 0.0012)
                    ball.visual_stretch_y = 1.0 / ball.visual_stretch_x
                    ball.visual_phi = math.atan2(ny, nx)
                    
                    self.play_bounce_sound(ball.btype, abs(vn))
                    self.particles.spawn_bounce_sparks(px, py, nx, ny, ball.color, abs(vn))
                    
                    if ball.btype == "bowling":
                        self.screen_shake.trigger(int(abs(vn) * 0.032), 0.18)

    def update(self, dt):
        self.screen_shake.update(dt)
        ox, oy = self.screen_shake.get_offset()
        
        if self.state == "PLAYING":
            keys = pygame.key.get_pressed()
            target_dir = 0
            if keys[pygame.K_LEFT]:
                target_dir = -1
            if keys[pygame.K_RIGHT]:
                target_dir = 1
                
            self.catcher.update(dt, target_dir)
            self.update_wind(dt)
            self.particles.spawn_wind_particles(self.wind_x, settings.WIDTH, settings.HEIGHT)
            
            if self.ball:
                g_scale = 1.0 + self.score * 0.02
                self.ball.update(dt, self.gravity * g_scale, self.wind_x, self.particles)
                self.handle_collisions()
                
                if self.ball.y - self.ball.radius > settings.HEIGHT:
                    self.trigger_miss(self.ball)
                    
            self.particles.update(dt, self.wind_x)
            
        elif self.state == "MENU":
            self.update_wind(dt)
            self.particles.spawn_wind_particles(self.wind_x, settings.WIDTH, settings.HEIGHT)
            self.particles.update(dt, self.wind_x)

    def draw_hud(self):
        score_lbl = self.font.render(f"SCORE: {self.score}", True, settings.WHITE)
        self.screen.blit(score_lbl, (20, 20))
        
        high_lbl = self.font_small.render(f"BEST: {self.highscore}", True, (160, 160, 180))
        self.screen.blit(high_lbl, (20, 50))
        
        hx = 25
        hy = 85
        for i in range(3):
            active = i < self.lives
            color = settings.RED if active else (55, 50, 60)
            utils.draw_heart(self.screen, hx + i * 26, hy, 18, color)
            
        nbox_x = settings.WIDTH // 2 - 40
        nbox_y = 18
        pygame.draw.rect(self.screen, (30, 25, 45), (nbox_x, nbox_y, 80, 56), border_radius=6)
        pygame.draw.rect(self.screen, (60, 55, 75), (nbox_x, nbox_y, 80, 56), width=1, border_radius=6)
        
        next_lbl = self.font_small.render("NEXT", True, (170, 170, 195))
        self.screen.blit(next_lbl, (nbox_x + 40 - next_lbl.get_width()//2, nbox_y + 4))
        
        if len(self.ball_queue) > 0:
            ntype = self.ball_queue[0]
            if ntype == "tennis":
                n_col, nr = settings.YELLOW, 8
            elif ntype == "bowling":
                n_col, nr = settings.GREY, 10
            elif ntype == "beach":
                n_col, nr = settings.CYAN, 12
            elif ntype == "danger":
                n_col, nr = (0, 0, 0), 11
            else:
                n_col, nr = settings.RED, 9
                
            bx, by = nbox_x + 40, nbox_y + 34
            pygame.draw.circle(self.screen, n_col, (bx, by), nr)
            pygame.draw.circle(self.screen, (255, 255, 255), (bx - nr//3, by - nr//3), nr//3)
            
        wbox_x = settings.WIDTH - 130
        wbox_y = 18
        pygame.draw.rect(self.screen, (30, 25, 45), (wbox_x, wbox_y, 110, 50), border_radius=6)
        pygame.draw.rect(self.screen, (60, 55, 75), (wbox_x, wbox_y, 110, 50), width=1, border_radius=6)
        
        wind_lbl = self.font_small.render("WIND", True, (170, 170, 195))
        self.screen.blit(wind_lbl, (wbox_x + 10, wbox_y + 4))
        
        scale_y = wbox_y + 32
        pygame.draw.line(self.screen, (65, 60, 80), (wbox_x + 15, scale_y), (wbox_x + 95, scale_y), 1)
        pygame.draw.line(self.screen, (95, 90, 110), (wbox_x + 55, scale_y - 4), (wbox_x + 55, scale_y + 4), 1)
        
        arrow_len = int((self.wind_x / 280.0) * 40.0)
        arrow_len = max(-40, min(40, arrow_len))
        
        if abs(arrow_len) > 2:
            arrow_color = settings.CYAN if self.wind_x > 0 else (120, 150, 255)
            sx = wbox_x + 55
            ex = sx + arrow_len
            pygame.draw.line(self.screen, arrow_color, (sx, scale_y), (ex, scale_y), 2)
            dsign = 1 if arrow_len > 0 else -1
            pygame.draw.polygon(self.screen, arrow_color, [
                (ex, scale_y),
                (ex - dsign * 5, scale_y - 4),
                (ex - dsign * 5, scale_y + 4)
            ])

    def draw(self):
        ox, oy = self.screen_shake.get_offset()
        
        utils.draw_gradient_background(self.screen, settings.BG_TOP, settings.BG_BOTTOM, settings.WIDTH, settings.HEIGHT)
        self.particles.draw(self.screen, settings.BG_AVG, ox, oy)
        
        if self.state == "PLAYING":
            self.catcher.draw_back(self.screen, ox, oy)
            if self.ball:
                self.ball.draw_trail(self.screen, ox, oy)
                self.ball.draw(self.screen, ox, oy)
            self.catcher.draw_front(self.screen, ox, oy)
            self.draw_hud()
            
        elif self.state == "MENU":
            title_text = self.font_huge.render("CATCH THE BALL", True, settings.CYAN)
            title_shadow = self.font_huge.render("CATCH THE BALL", True, (20, 20, 35))
            self.screen.blit(title_shadow, (settings.WIDTH//2 - title_shadow.get_width()//2 + 3, settings.HEIGHT//2 - 120 + 3))
            self.screen.blit(title_text, (settings.WIDTH//2 - title_text.get_width()//2, settings.HEIGHT//2 - 120))
            
            if int(time.time() * 2) % 2 == 0:
                prompt = self.font.render("PRESS SPACE TO PLAY", True, settings.WHITE)
                self.screen.blit(prompt, (settings.WIDTH//2 - prompt.get_width()//2, settings.HEIGHT//2 - 50))
                
            card_rect = pygame.Rect(settings.WIDTH//2 - 190, settings.HEIGHT//2 + 10, 380, 200)
            pygame.draw.rect(self.screen, (26, 22, 40), card_rect, border_radius=8)
            pygame.draw.rect(self.screen, (55, 50, 75), card_rect, width=1, border_radius=8)
            
            ball_types_desc = [
                ("Rubber (Red)", "Standard balanced material.", settings.RED),
                ("Tennis (Yellow)", "Very bouncy, floaty in air.", settings.YELLOW),
                ("Beach (Cyan)", "Light weight, drifts with wind.", settings.CYAN),
                ("Bowling (Grey)", "Heavy, falls fast. Safe to let fall.", settings.GREY),
                ("Danger (Black)", "Avoid it! Catching reduces life.", (0, 0, 0))
            ]
            
            card_y = card_rect.y + 12
            for name, desc, col in ball_types_desc:
                pygame.draw.circle(self.screen, col, (card_rect.x + 24, card_y + 12), 6)
                pygame.draw.circle(self.screen, (255, 255, 255), (card_rect.x + 22, card_y + 10), 2)
                
                n_lbl = self.font_small.render(name, True, col)
                d_lbl = self.font_small.render(desc, True, (170, 170, 185))
                self.screen.blit(n_lbl, (card_rect.x + 42, card_y + 2))
                self.screen.blit(d_lbl, (card_rect.x + 155, card_y + 2))
                card_y += 35
                
        elif self.state == "PAUSED":
            self.catcher.draw_back(self.screen, ox, oy)
            if self.ball:
                self.ball.draw_trail(self.screen, ox, oy)
                self.ball.draw(self.screen, ox, oy)
            self.catcher.draw_front(self.screen, ox, oy)
            self.draw_hud()
            
            overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT))
            overlay.set_alpha(150)
            overlay.fill((10, 8, 20))
            self.screen.blit(overlay, (0, 0))
            
            pause_lbl = self.font_huge.render("PAUSED", True, settings.WHITE)
            res_lbl = self.font.render("PRESS ESC TO RESUME", True, settings.CYAN)
            self.screen.blit(pause_lbl, (settings.WIDTH//2 - pause_lbl.get_width()//2, settings.HEIGHT//2 - 60))
            self.screen.blit(res_lbl, (settings.WIDTH//2 - res_lbl.get_width()//2, settings.HEIGHT//2 + 10))
            
        elif self.state == "GAME_OVER":
            go_lbl = self.font_huge.render("GAME OVER", True, settings.RED)
            go_shadow = self.font_huge.render("GAME OVER", True, (15, 15, 20))
            self.screen.blit(go_shadow, (settings.WIDTH//2 - go_shadow.get_width()//2 + 3, settings.HEIGHT//2 - 100 + 3))
            self.screen.blit(go_lbl, (settings.WIDTH//2 - go_lbl.get_width()//2, settings.HEIGHT//2 - 100))
            
            fscore_lbl = self.font_large.render(f"Final Score: {self.score}", True, settings.WHITE)
            self.screen.blit(fscore_lbl, (settings.WIDTH//2 - fscore_lbl.get_width()//2, settings.HEIGHT//2 - 25))
            
            if self.score >= self.highscore and self.score > 0:
                if int(time.time() * 3) % 2 == 0:
                    best_lbl = self.font.render("NEW HIGH SCORE!", True, settings.CYAN)
                    self.screen.blit(best_lbl, (settings.WIDTH//2 - best_lbl.get_width()//2, settings.HEIGHT//2 + 25))
            else:
                best_lbl = self.font.render(f"Best Score: {self.highscore}", True, (150, 150, 170))
                self.screen.blit(best_lbl, (settings.WIDTH//2 - best_lbl.get_width()//2, settings.HEIGHT//2 + 25))
                
            restart_lbl = self.font.render("PRESS SPACE FOR MAIN MENU", True, settings.WHITE)
            self.screen.blit(restart_lbl, (settings.WIDTH//2 - restart_lbl.get_width()//2, settings.HEIGHT//2 + 85))
            
        window_width, window_height = self.window.get_size()
        scale = min(window_width / settings.WIDTH, window_height / settings.HEIGHT)
        scaled_width = max(1, int(settings.WIDTH * scale))
        scaled_height = max(1, int(settings.HEIGHT * scale))
        scaled_screen = pygame.transform.smoothscale(
            self.screen, (scaled_width, scaled_height)
        )
        self.window.fill(settings.BLACK)
        self.window.blit(
            scaled_screen,
            ((window_width - scaled_width) // 2, (window_height - scaled_height) // 2),
        )
        pygame.display.update()

    def run_loop(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            dt = min(0.1, dt)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.window = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif self.state == "MENU":
                        if event.key == pygame.K_SPACE:
                            self.start_game()
                    elif self.state == "GAME_OVER":
                        if event.key == pygame.K_SPACE:
                            self.state = "MENU"
                            self.start_menu_ambience()
                            
            self.update(dt)
            self.draw()
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run_loop()