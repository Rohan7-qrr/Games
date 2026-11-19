import pygame
import math
import random
import settings
from particles import Particle

try:
    import pygame.gfxdraw
    HAS_GFXDRAW = True
except ImportError:
    HAS_GFXDRAW = False

# ==============================================================================
# RIGID BODY COLLISION ENGINE
# ==============================================================================
def collide_circle_segment(cx, cy, radius, ax, ay, bx, by):
    ab_x = bx - ax
    ab_y = by - ay
    ab_len_sq = ab_x*ab_x + ab_y*ab_y
    if ab_len_sq == 0:
        dx = cx - ax
        dy = cy - ay
        dist = math.sqrt(dx*dx + dy*dy)
        if dist < radius and dist > 0:
            return True, dx/dist, dy/dist, dist, ax, ay
        return False, 0, 0, 0, 0, 0
        
    ac_x = cx - ax
    ac_y = cy - ay
    
    # Projection factor clamped to segment bounds
    t = (ac_x * ab_x + ac_y * ab_y) / ab_len_sq
    t = max(0.0, min(1.0, t))
    
    px = ax + t * ab_x
    py = ay + t * ab_y
    
    dx = cx - px
    dy = cy - py
    dist = math.sqrt(dx*dx + dy*dy)
    
    if dist < radius:
        if dist > 0.0001:
            nx = dx / dist
            ny = dy / dist
        else:
            # Center on segment, construct perpendicular normal
            ab_len = math.sqrt(ab_len_sq)
            nx = -ab_y / ab_len
            ny = ab_x / ab_len
            dist = 0
        return True, nx, ny, dist, px, py
        
    return False, 0, 0, 0, 0, 0

class Ball:
    def __init__(self, x, y, btype="rubber"):
        self.x = x
        self.y = y
        self.vx = random.uniform(-80, 80)
        self.vy = 0.0
        self.btype = btype
        if self.btype == "danger":
            self.color = (0, 0, 0)
        self.angle = 0.0
        self.angular_velocity = random.uniform(-4, 4)
        
        # Physical Attributes
        if btype == "tennis":
            self.radius = 16
            self.mass = 0.65
            self.elasticity = 0.86
            self.friction = 0.35
            self.drag = 0.015
            self.wind_sensitivity = 0.95
            self.color = settings.YELLOW
        elif btype == "bowling":
            self.radius = 23
            self.mass = 5.2
            self.elasticity = 0.12
            self.friction = 0.8
            self.drag = 0.002
            self.wind_sensitivity = 0.06
            self.color = settings.GREY
        elif btype == "beach":
            self.radius = 31
            self.mass = 0.18
            self.elasticity = 0.62
            self.friction = 0.25
            self.drag = 0.055
            self.wind_sensitivity = 2.3
            self.color = settings.CYAN
        else: # rubber
            self.radius = 17
            self.mass = 1.0
            self.elasticity = 0.76
            self.friction = 0.45
            self.drag = 0.007
            self.wind_sensitivity = 0.42
            self.color = settings.RED
            if self.btype == "danger":
                self.color = (0, 0, 0)
            
        # Deformation scale (squash & stretch)
        self.visual_stretch_x = 1.0
        self.visual_stretch_y = 1.0
        self.visual_phi = 0.0
        
        self.trail = []
        self.max_trail_len = 9
        
    def update(self, dt, gravity, wind_x, particles_mgr):
        # Save trail coordinates
        self.trail.append((self.x, self.y, self.visual_stretch_x, self.visual_stretch_y, self.visual_phi))
        if len(self.trail) > self.max_trail_len:
            self.trail.pop(0)
            
        # Dynamic forces
        self.vy += gravity * dt
        wind_force = (wind_x * self.wind_sensitivity) / self.mass
        self.vx += wind_force * dt
        
        # Air drag
        self.vx -= self.drag * self.vx * dt
        self.vy -= self.drag * self.vy * dt
        
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # Rotational drag and spin update
        self.angular_velocity -= self.angular_velocity * 0.12 * dt
        self.angle += self.angular_velocity * dt
        
        # Procedural smoke/spark trail emission
        if self.btype == "bowling" and random.random() < 0.26:
            particles_mgr.add_particle(Particle(
                self.x, self.y, 
                random.uniform(-10, 10), random.uniform(-12, 5), 
                (100, 100, 105), random.uniform(3, 5), random.uniform(0.3, 0.55), "smoke"
            ))
        elif self.btype == "beach" and random.random() < 0.16:
            particles_mgr.add_particle(Particle(
                self.x, self.y, 
                random.uniform(-12, 12), random.uniform(10, 30), 
                (210, 245, 255), random.uniform(2, 4), random.uniform(0.2, 0.4), "smoke" # bubbles
            ))
            
        # Flying stretch target deformation
        speed = math.sqrt(self.vx*self.vx + self.vy*self.vy)
        if speed > 15:
            target_stretch_x = 1.0 + min(0.32, speed * 0.00032)
            target_stretch_y = 1.0 / target_stretch_x
            target_phi = math.atan2(self.vy, self.vx)
        else:
            target_stretch_x = 1.0
            target_stretch_y = 1.0
            target_phi = self.visual_phi
            
        self.visual_stretch_x += (target_stretch_x - self.visual_stretch_x) * 11 * dt
        self.visual_stretch_y += (target_stretch_y - self.visual_stretch_y) * 11 * dt
        self.visual_phi += (target_phi - self.visual_phi) * 12 * dt
        
    def draw_trail(self, screen, ox, oy):
        for idx, (tx, ty, sx, sy, sphi) in enumerate(self.trail):
            ratio = (idx + 1) / len(self.trail)
            trail_r = int(self.radius * (0.25 + 0.75 * ratio))
            
            num_points = 16
            points = []
            cos_phi = math.cos(sphi)
            sin_phi = math.sin(sphi)
            for i in range(num_points):
                angle = i * (2 * math.pi / num_points)
                lx = math.cos(angle)
                ly = math.sin(angle)
                ex = lx * trail_r * sx
                ey = ly * trail_r * sy
                rx = ex * cos_phi - ey * sin_phi
                ry = ex * sin_phi + ey * cos_phi
                points.append((tx + rx + ox, ty + ry + oy))
                
            # Blend trail color with dark blue background
            blend_color = (
                int(settings.BG_AVG[0] + (self.color[0] - settings.BG_AVG[0]) * 0.32 * ratio),
                int(settings.BG_AVG[1] + (self.color[1] - settings.BG_AVG[1]) * 0.32 * ratio),
                int(settings.BG_AVG[2] + (self.color[2] - settings.BG_AVG[2]) * 0.32 * ratio)
            )
            
            if HAS_GFXDRAW:
                int_points = [(int(p[0]), int(p[1])) for p in points]
                pygame.gfxdraw.filled_polygon(screen, int_points, blend_color)
            else:
                pygame.draw.polygon(screen, blend_color, points)
                
    def draw(self, screen, ox, oy):
        # Build deformed ellipse perimeter points
        num_points = 32
        points = []
        cos_phi = math.cos(self.visual_phi)
        sin_phi = math.sin(self.visual_phi)
        for i in range(num_points):
            angle = i * (2 * math.pi / num_points)
            lx = math.cos(angle)
            ly = math.sin(angle)
            ex = lx * self.radius * self.visual_stretch_x
            ey = ly * self.radius * self.visual_stretch_y
            rx = ex * cos_phi - ey * sin_phi
            ry = ex * sin_phi + ey * cos_phi
            points.append((self.x + rx + ox, self.y + ry + oy))
            
        # Draw base fill
        if HAS_GFXDRAW:
            int_points = [(int(p[0]), int(p[1])) for p in points]
            pygame.gfxdraw.filled_polygon(screen, int_points, self.color)
            pygame.gfxdraw.aapolygon(screen, int_points, self.color)
        else:
            pygame.draw.polygon(screen, self.color, points)
            
        # Coordinate mapping from rotating spherical layout to squashed projection
        def get_projected_point(lx, ly):
            cos_a = math.cos(self.angle)
            sin_a = math.sin(self.angle)
            rx1 = lx * cos_a - ly * sin_a
            ry1 = lx * sin_a + ly * cos_a
            
            cos_v = math.cos(-self.visual_phi)
            sin_v = math.sin(-self.visual_phi)
            rx2 = rx1 * cos_v - ry1 * sin_v
            ry2 = rx1 * sin_v + ry1 * cos_v
            
            rx3 = rx2 * self.visual_stretch_x
            ry3 = ry2 * self.visual_stretch_y
            
            cos_v2 = math.cos(self.visual_phi)
            sin_v2 = math.sin(self.visual_phi)
            rx4 = rx3 * cos_v2 - ry3 * sin_v2
            ry4 = rx3 * sin_v2 + ry3 * cos_v2
            
            return (int(self.x + rx4 + ox), int(self.y + ry4 + oy))
            
        # Draw specialized features procedurally
        if self.btype == "bowling":
            holes = [
                (0, -self.radius * 0.42),
                (-self.radius * 0.26, -self.radius * 0.12),
                (self.radius * 0.26, -self.radius * 0.12)
            ]
            for hx, hy in holes:
                h_pos = get_projected_point(hx, hy)
                hr = max(2, int(self.radius * 0.11))
                pygame.draw.circle(screen, (15, 15, 18), h_pos, hr)
                
        elif self.btype == "tennis":
            left_pts = []
            right_pts = []
            steps = 8
            for j in range(steps + 1):
                t = -1.0 + 2.0 * (j / steps)
                y_loc = t * self.radius * 0.85
                x_val = math.sqrt(max(0.0, (self.radius * 0.85)**2 - y_loc**2))
                
                left_pts.append(get_projected_point(-x_val * 0.48, y_loc))
                right_pts.append(get_projected_point(x_val * 0.48, y_loc))
                
            pygame.draw.lines(screen, (240, 240, 245), False, left_pts, 2)
            pygame.draw.lines(screen, (240, 240, 245), False, right_pts, 2)
            
        elif self.btype == "beach":
            for j in range(6):
                ang = j * (2 * math.pi / 6)
                ox_pt = math.cos(ang) * self.radius
                oy_pt = math.sin(ang) * self.radius
                c_pt = get_projected_point(0, 0)
                o_pt = get_projected_point(ox_pt, oy_pt)
                pygame.draw.line(screen, (255, 255, 255), c_pt, o_pt, 2)
                
        # Sphere reflection highlight overlay
        hl_x = int(self.x - self.radius * 0.32 + ox)
        hl_y = int(self.y - self.radius * 0.32 + oy)
        pygame.draw.circle(screen, (255, 255, 255), (hl_x, hl_y), int(self.radius * 0.22))

class Catcher:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 110
        self.depth = 34
        self.vx = 0.0
        self.tilt_angle = 0.0
        
        self.max_speed = 750.0
        self.acceleration = 13.0
        
    def update(self, dt, target_dir):
        target_vx = target_dir * self.max_speed
        self.vx += (target_vx - self.vx) * self.acceleration * dt
        self.x += self.vx * dt
        
        half_w = self.width / 2
        # Keep paddle inside screen bounds
        if self.x - half_w < 5:
            self.x = 5 + half_w
            self.vx = 0.0
        elif self.x + half_w > settings.WIDTH - 5:
            self.x = settings.WIDTH - 5 - half_w
            self.vx = 0.0
            
        # Visual inertia tilt
        target_tilt = -self.vx * 0.00035
        max_tilt = 0.26 # Limit tilt to ~15 degrees
        target_tilt = max(-max_tilt, min(max_tilt, target_tilt))
        self.tilt_angle += (target_tilt - self.tilt_angle) * 11 * dt
        
    def get_segments(self):
        cx, cy = self.x, self.y
        # Slanted container geometry
        local_tl = (-self.width / 2, -self.depth)
        local_bl = (-self.width / 2 + 14, 0)
        local_br = (self.width / 2 - 14, 0)
        local_tr = (self.width / 2, -self.depth)
        
        def rotate_pt(pt):
            lx, ly = pt
            rx = lx * math.cos(self.tilt_angle) - ly * math.sin(self.tilt_angle)
            ry = lx * math.sin(self.tilt_angle) + ly * math.cos(self.tilt_angle)
            return (cx + rx, cy + ry)
            
        return rotate_pt(local_tl), rotate_pt(local_bl), rotate_pt(local_br), rotate_pt(local_tr)
        
    def draw_back(self, screen, ox, oy):
        tl, bl, br, tr = self.get_segments()
        poly_points = [
            (tl[0] + ox, tl[1] + oy),
            (bl[0] + ox, bl[1] + oy),
            (br[0] + ox, br[1] + oy),
            (tr[0] + ox, tr[1] + oy)
        ]
        pygame.draw.polygon(screen, (34, 30, 48), poly_points)
        
    def draw_front(self, screen, ox, oy):
        tl, bl, br, tr = self.get_segments()
        
        ptl = (tl[0] + ox, tl[1] + oy)
        pbl = (bl[0] + ox, bl[1] + oy)
        pbr = (br[0] + ox, br[1] + oy)
        ptr = (tr[0] + ox, tr[1] + oy)
        
        # Glowing cyan front outlines
        color = settings.CYAN
        pygame.draw.line(screen, color, ptl, pbl, 4)
        pygame.draw.line(screen, color, pbl, pbr, 4)
        pygame.draw.line(screen, color, pbr, ptr, 4)
        
        # Rounded glowing rim tips
        pygame.draw.circle(screen, (255, 255, 255), (int(ptl[0]), int(ptl[1])), 4)
        pygame.draw.circle(screen, (255, 255, 255), (int(ptr[0]), int(ptr[1])), 4)
