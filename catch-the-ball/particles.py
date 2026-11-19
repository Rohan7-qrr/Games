import pygame
import math
import random
import settings

class Particle:
    def __init__(self, x, y, vx, vy, color, radius, lifetime, ptype="spark"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.ptype = ptype
        
    def update(self, dt, wind_x):
        if self.ptype == "wind":
            self.vx += wind_x * 0.12 * dt
            self.vx = max(-260.0, min(260.0, self.vx))
        elif self.ptype == "smoke":
            self.vy -= 18.0 * dt
            self.vx -= self.vx * 0.45 * dt
        else: # spark or confetti
            self.vy += 180.0 * dt # minor gravity
            self.vx -= self.vx * 0.7 * dt
            
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        
    def draw(self, screen, bg_color, ox, oy):
        if self.lifetime <= 0:
            return
        ratio = self.lifetime / self.max_lifetime
        ratio = max(0.0, min(1.0, ratio))
        
        # Color interpolation (simulates alpha fading cleanly on dark backgrounds)
        r = int(bg_color[0] + (self.color[0] - bg_color[0]) * ratio)
        g = int(bg_color[1] + (self.color[1] - bg_color[1]) * ratio)
        b = int(bg_color[2] + (self.color[2] - bg_color[2]) * ratio)
        draw_color = (r, g, b)
        
        px, py = int(self.x + ox), int(self.y + oy)
        
        if self.ptype == "wind":
            end_x = int(self.x - self.vx * 0.04 + ox)
            end_y = int(self.y - self.vy * 0.04 + oy)
            pygame.draw.line(screen, draw_color, (px, py), (end_x, end_y), 1)
        elif self.ptype == "confetti":
            size = int(self.radius * (0.4 + 0.6 * ratio))
            rect = pygame.Rect(px - size//2, py - size//2, size, size)
            pygame.draw.rect(screen, draw_color, rect)
        else: # spark or smoke
            rad = max(1, int(self.radius * ratio))
            pygame.draw.circle(screen, draw_color, (px, py), rad)

class ParticleSystemManager:
    def __init__(self):
        self.particles = []
        
    def add_particle(self, particle):
        self.particles.append(particle)
        
    def update(self, dt, wind_x):
        self.particles = [p for p in self.particles if p.lifetime > 0]
        for p in self.particles:
            p.update(dt, wind_x)
            
    def draw(self, screen, bg_color, ox, oy):
        for p in self.particles:
            p.draw(screen, bg_color, ox, oy)
            
    def spawn_bounce_sparks(self, x, y, nx, ny, color, intensity):
        num_sparks = int(min(14, 3 + intensity * 0.025))
        for _ in range(num_sparks):
            angle = math.atan2(ny, nx) + random.uniform(-0.75, 0.75)
            speed = random.uniform(60, 160 + intensity * 0.1)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            radius = random.uniform(2, 4)
            lifetime = random.uniform(0.18, 0.38)
            self.add_particle(Particle(x, y, vx, vy, color, radius, lifetime, "spark"))
            
    def spawn_catch_confetti(self, x, y):
        colors = [
            (255, 235, 50),  # Yellow
            (50, 255, 100),  # Green
            (0, 240, 255),   # Cyan
            (255, 90, 240),  # Pink
            (255, 150, 40)   # Orange
        ]
        for _ in range(32):
            angle = random.uniform(-math.pi * 0.75, -math.pi * 0.25)
            speed = random.uniform(110, 280)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            color = random.choice(colors)
            radius = random.uniform(4, 7)
            lifetime = random.uniform(0.4, 0.75)
            self.add_particle(Particle(x, y, vx, vy, color, radius, lifetime, "confetti"))
            
    def spawn_wind_particles(self, wind_x, width, height):
        # Spawning rate based on absolute wind strength
        spawn_chance = abs(wind_x) * 0.003
        if random.random() < spawn_chance:
            if wind_x > 0:
                spawn_x = -10
                spawn_y = random.uniform(0, height - 60)
                vx = random.uniform(90, 160)
            else:
                spawn_x = width + 10
                spawn_y = random.uniform(0, height - 60)
                vx = random.uniform(-160, -90)
                
            vy = random.uniform(-8, 8)
            lifetime = random.uniform(3.5, 6.5)
            color = (115, 135, 175)
            self.add_particle(Particle(spawn_x, spawn_y, vx, vy, color, 1, lifetime, "wind"))
