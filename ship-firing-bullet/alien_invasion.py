import sys
from time import sleep

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien
import random

class AlienInvasion:
    
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height), pygame.RESIZABLE)
        pygame.display.set_caption("Alien Invasion")
        
        #Create an instance to store game statistics and create a scoreboard.
        
        
        
        #Create an instance to store game statistics.
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)
        
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        
        self._create_fleet()
        
        #Start Alien Invasion in an active state.
        self.game_active = False
        self.menu_active = True
        self.settings_open = False
        
        #Make the menu buttons.
        self.play_button = Button(self, "Play")
        self.settings_button = Button(self, "Settings")
        self.back_button = Button(self, "Back")
        self.volume_down_button = Button(self, "Volume -")
        self.volume_up_button = Button(self, "Volume +")
        self._position_menu_buttons()
        self.menu_title_font = pygame.font.SysFont(None, 86)
        self.menu_font = pygame.font.SysFont(None, 34)
        
        #Generate starfield
        self._generate_stars()
        
        #Load game sounds.
        self._load_sounds()

    def _generate_stars(self):
        """Generate random stars for the background."""
        self.stars = []
        for _ in range(self.settings.star_count):
            x = random.randint(0, self.settings.screen_width)
            y = random.randint(0, self.settings.screen_height)
            size = random.randint(1, 3)
            brightness = random.randint(150, 255)
            self.stars.append({
                'x': x,
                'y': y,
                'size': size,
                'color': (brightness, brightness, brightness)
            })
    
    def _draw_stars(self):
        """Draw stars on the screen."""
        for star in self.stars:
            pygame.draw.circle(self.screen, star['color'], (star['x'], star['y']), star['size'])

    def _load_sounds(self):
        """Load game sound effects and background music."""
        try:
            self.laser_sound = pygame.mixer.Sound('sounds/laser.wav')
            self.explosion_sound = pygame.mixer.Sound('sounds/explosion.wav')
            self.ship_hit_sound = pygame.mixer.Sound('sounds/ship_hit.wav')
            pygame.mixer.music.load('sounds/bg_music.wav')
            
            self._apply_volume()
            pygame.mixer.music.play(-1)
        except pygame.error as e:
            print(f"Warning: Audio system could not load sound files: {e}")
            self.laser_sound = None
            self.explosion_sound = None
            self.ship_hit_sound = None

    def run_game(self):
        while True:
            self._check_events()
            
            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
    
            self._update_screen()          
            self.clock.tick(60)
            
            
    def _check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if self.menu_active:
                    self._check_menu_buttons(mouse_pos)
                else:
                    self._check_play_button(mouse_pos)
            elif event.type == pygame.KEYDOWN:
               self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:            
                self._check_keyup_events(event)
            elif event.type == pygame.VIDEORESIZE:
                self._handle_screen_resize(event)
                
    def _check_keydown_events(self,event):
        if event.key in (pygame.K_RIGHT, pygame.K_d):
            self.ship.moving_right = True
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_ESCAPE:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
                 
    def _check_keyup_events(self,event):
        if event.key in (pygame.K_RIGHT, pygame.K_d):
            self.ship.moving_right = False
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            self.ship.moving_left = False
    
    def _handle_screen_resize(self, event):
        """Handle window resize events."""
        self.settings.screen_width = event.size[0]
        self.settings.screen_height = event.size[1]
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height), pygame.RESIZABLE)
        
        # Update ship screen rect
        self.ship.screen_rect = self.screen.get_rect()
        
        # Update button positions
        self._position_menu_buttons()
        
        # Regenerate stars for new screen size
        self._generate_stars()
            
    def _fire_bullet(self):
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)
            if self.laser_sound:
                self.laser_sound.play()
    
    def _update_screen(self):
        self.screen.fill(self.settings.bg_color)
        self._draw_stars()

        if self.menu_active:
            self._draw_menu()
            pygame.display.flip()
            return

        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)
        
        #Draw the score information.
        self.sb.show_score()
        
        #Draw the play button if the game is inactive.
        if not self.game_active and not self.menu_active:
            self.play_button.draw_button()
                    
        pygame.display.flip()

    def _position_menu_buttons(self):
        """Keep menu buttons centered after a window resize."""
        screen_center = self.screen.get_rect().center
        self.play_button.screen = self.screen
        self.settings_button.screen = self.screen
        self.back_button.screen = self.screen
        self.volume_down_button.screen = self.screen
        self.volume_up_button.screen = self.screen
        self.play_button.update_button_position()
        self.settings_button.update_button_position()
        self.back_button.update_button_position()
        self.volume_down_button.update_button_position()
        self.volume_up_button.update_button_position()

        self.play_button.rect.center = (screen_center[0], screen_center[1] - 10)
        self.settings_button.rect.center = (screen_center[0], screen_center[1] + 65)
        self.back_button.rect.center = (screen_center[0], screen_center[1] + 175)
        self.play_button.msg_image_rect.center = self.play_button.rect.center
        self.settings_button.msg_image_rect.center = self.settings_button.rect.center
        self.back_button.msg_image_rect.center = self.back_button.rect.center
        self.volume_down_button.rect.center = (screen_center[0] - 105, screen_center[1] + 75)
        self.volume_up_button.rect.center = (screen_center[0] + 105, screen_center[1] + 75)
        self.volume_down_button.msg_image_rect.center = self.volume_down_button.rect.center
        self.volume_up_button.msg_image_rect.center = self.volume_up_button.rect.center

    def _apply_volume(self):
        """Apply the master volume while preserving each sound's balance."""
        if self.laser_sound:
            self.laser_sound.set_volume(0.3 * self.settings.volume)
        if self.explosion_sound:
            self.explosion_sound.set_volume(0.4 * self.settings.volume)
        if self.ship_hit_sound:
            self.ship_hit_sound.set_volume(0.6 * self.settings.volume)
        pygame.mixer.music.set_volume(0.2 * self.settings.volume)

    def _draw_menu(self):
        """Draw the front window before gameplay begins."""
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((4, 8, 24, 175))
        self.screen.blit(overlay, (0, 0))

        title = self.menu_title_font.render("ALIEN INVASION", True, (235, 245, 255))
        title_rect = title.get_rect(center=(self.settings.screen_width // 2, 125))
        self.screen.blit(title, title_rect)

        if self.settings_open:
            panel = pygame.Rect(0, 0, 460, 300)
            panel.center = self.screen.get_rect().center
            panel.y -= 25
            pygame.draw.rect(self.screen, (18, 31, 58), panel, border_radius=8)
            pygame.draw.rect(self.screen, (83, 181, 212), panel, 2, border_radius=8)
            heading = self.menu_font.render("GAME SETTINGS", True, (116, 221, 235))
            self.screen.blit(heading, heading.get_rect(center=(panel.centerx, panel.y + 45)))
            lines = ("Move: Left / Right arrows", "Fire: Spacebar", "Quit: Q or Escape")
            for index, line in enumerate(lines):
                text = self.menu_font.render(line, True, (225, 232, 245))
                self.screen.blit(text, text.get_rect(center=(panel.centerx, panel.y + 95 + index * 35)))
            volume_text = self.menu_font.render(
                f"Volume: {round(self.settings.volume * 100)}%", True, (225, 232, 245)
            )
            self.screen.blit(volume_text, volume_text.get_rect(center=(panel.centerx, panel.y + 185)))
            self.volume_down_button.draw_button()
            self.volume_up_button.draw_button()
            self.back_button.draw_button()
            return

        self.play_button.draw_button()
        self.settings_button.draw_button()

    def _check_menu_buttons(self, mouse_pos):
        if self.settings_open:
            if self.volume_down_button.rect.collidepoint(mouse_pos):
                self.settings.volume = max(0.0, self.settings.volume - self.settings.volume_step)
                self._apply_volume()
            elif self.volume_up_button.rect.collidepoint(mouse_pos):
                self.settings.volume = min(1.0, self.settings.volume + self.settings.volume_step)
                self._apply_volume()
            elif self.back_button.rect.collidepoint(mouse_pos):
                self.settings_open = False
            return

        if self.play_button.rect.collidepoint(mouse_pos):
            self._check_play_button(mouse_pos)
            self.menu_active = False
        elif self.settings_button.rect.collidepoint(mouse_pos):
            self.settings_open = True
        
    def _update_bullets(self):
        self.bullets.update()
        
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
            print(len(self.bullets))
            
        self._check_bullet_alien_collisions()
            
            
    def _check_bullet_alien_collisions(self):
        #Remove any bullets and aliens that have collided.
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)
        if not self.aliens:
            #Destroy existing bullets and create new fleet.
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()
            
            self.stats.level += 1
            self.sb.prep_level()
            
        if collisions:
            if self.explosion_sound:
                self.explosion_sound.play()
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
                self.sb.prep_score()
                self.sb.check_high_score()
          
            
    def _create_fleet(self):
        #Create the fleet of aliens
        #Create an alien and keep adding aliens until there's no room left.
        #Spacing between aliens is one alien width and one alien height.
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        
        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x,current_y)
                current_x += 2 * alien_width
                
            # Finished a row; reset x value, and increment y value.
            current_x = alien_width
            current_y += 2 * alien_height
            
    def _create_alien(self,x_position,y_position):
        #Create an alien and place it in the fleet.
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)
        
    def _update_aliens(self):
        #Update the positions of all aliens in the fleet.
        self._check_fleet_edges()
        self.aliens.update()
        
        #Look for alien-ship collisions.
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
            print("Ship hit!!!")
        
    def _check_fleet_edges(self):
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break
            
    def _change_fleet_direction(self):
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1
        
    def _ship_hit(self):
        if self.ship_hit_sound:
            self.ship_hit_sound.play()
        pygame.mixer.music.pause()
        
        if self.stats.ships_left > 0:
            #decrement ships _left
            self.stats.ships_left -= 1
            self.sb.prep_ships()
        
            #Get rid of any remaining bullets and aliens.
            self.bullets.empty()
            self.aliens.empty()
        
            #Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()
        
            #Pause
            sleep(0.5)
            pygame.mixer.music.unpause()
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)
            pygame.mixer.music.stop()
            
    def _check_play_button(self, mouse_pos):
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            self.settings.initialize_dynamic_settings()
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.game_active = True
            pygame.mouse.set_visible(False)
            pygame.mixer.music.play(-1)
            
        self.bullets.empty()
        self.aliens.empty()
        
        self._create_fleet()
        self.ship.center_ship()
                 
if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()