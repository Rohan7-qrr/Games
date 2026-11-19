import pygame
from pygame.sprite import Sprite

class Alien(Sprite):
    #A class to represent a single alien in the fleet.
    
    def __init__(self,ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        
        #Load the alien image and set its rect attribute.
        self.image = pygame.image.load('images/alien.bmp').convert()
        # Auto-detect background color from corner and make it transparent
        bg_color = self.image.get_at((0, 0))
        self.image.set_colorkey(bg_color)
        self.rect = self.image.get_rect()
        
        #Start each new alien near the top left of the screen.
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height
        
        #Store the alien's exact horizontal position.
        self.x = float(self.rect.x)
        
    def update(self):
        #Move the alien to the right or left
        self.x += self.settings.alien_speed * self.settings.fleet_direction
        self.rect.x = self.x
        
    def check_edges(self):
        screen_rect = self.screen.get_rect()
        return (self.rect.right >= screen_rect.right or self.rect.left <= 0)