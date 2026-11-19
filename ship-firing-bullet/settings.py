class Settings:
    def __init__(self):
        #Screen settings
        self.screen_width = 1000
        self.screen_height = 600
        self.bg_color = (10, 10, 30)  # Dark space blue
        self.star_color = (255, 255, 255)  # White stars
        self.star_count = 100  # Number of stars in background
        
        #Ship settings 
        self.ship_limit = 3
        
        #Bullet settings
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (139, 0, 0)  # Dark red
        self.bullets_allowed = 3
        
        #Alien settings
        self.fleet_drop_speed = 10
        
        #How quickly the game speeds up
        self.speedup_scale = 1.1
        self.score_scale = 1.5

        #Audio settings
        self.volume = 1.0
        self.volume_step = 0.1
        
        self.initialize_dynamic_settings()
        
    def initialize_dynamic_settings(self):
        self.ship_speed = 1.5
        self.bullet_speed = 2.5
        self.alien_speed = 1.0
        
        #fleet_direction of 1 represents right; -1 represents left.
        self.fleet_direction = 1
        
        #Scoring settings
        self.alien_points = 50
        
    def increase_speed(self):
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale
        
        self.alien_points = int(self.alien_points * self.score_scale)
        print(self.alien_points)