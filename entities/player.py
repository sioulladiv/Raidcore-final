from __future__ import annotations

import pygame
import os
from typing import TYPE_CHECKING
from config.game_settings import game_settings

from world.camera import Camera
if TYPE_CHECKING:
    from game import Game

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Player:

    def __init__(self, x: float, y: float, width: int, height: int, colour: tuple[int, int, int], displaySize: float) -> None:
        """Create a Player instance and load sprites / sounds.

        Args:
            x: world x-coordinate.
            y: y-coordinate.
            width: Sprite width
            height: Sprite heigh
            colour: Fallback colour
        """
        self.x =x
        self.y = y

        self.speed= 1 
        self.colour =( 255, 0, 0)

        self.displaySize =displaySize

        self.width,self.height =width ,height

        self.current_frame = 0

        self.animation_timer = 0
        self.animation_speed = 80 
        self.is_moving = False

        self.facing_dir = 0
        self.walking_sound_playing = False

        self.collision_width = int(width *0.7)
        self.collision_height = int(height* 0.6)

        self.collisionoffset_x= (width -self.collision_width)// 2
        self.collision_offset_y= height- self.collision_height - 2

        # Load sprites
        pygame.mixer.init()
        self.walking_sound = pygame.mixer.Sound("Assets/Sounds/Player/footsteps.mp3")
        self.idle_frames = []

        for i in range(21):
            #get the path to the image and laod it
            img_path = os.path.join(project_root, "Dungeon", "frames", f"agent_idle{'0' + str(i) if i < 10 else str(i)}.png")
            img = pygame.image.load(img_path)
            img = pygame.transform.scale(img, (width, height))

            self.idle_frames.append(img)  
            self.idle_frames.append(img)  

        # Load walking frames (4 frames, looped)
        self.walk_frames = []
        for i in range(4):

            img_path = os.path.join(project_root, "Dungeon", "frames", f"agent_running{i}.png")
            img = pygame.image.load(img_path)
            img = pygame.transform.scale(img, (width, height))
            self.walk_frames.append(img)

    def update(self, keys: pygame.key.ScancodeWrapper, tiles: list[pygame.Rect], endlevel_tiles: list[pygame.Rect], game: Game, spike_tiles: list[pygame.Rect], dt: float = 16.67) -> None:
        """Update player position, handle input and check tile collisions.

        Args:
            keys: Current keyboard state
            tiles: List of wall collision rect
            endlevel_tiles: Rects that trigger a level transition on overlap.
            game: Game instance 
            spike_tiles: Rects of active spike
            dt: Delta time
        """
        # Calculate delta time factor (normalized to 60 FPS)
        dtFactor = dt / 16.67  # 16.67ms = 1 frame at 60 FPS
        

        #debug when creating map and placing enemies
        # if keys[pygame.K_p]:
        #     print("Player position:", self.x, self.y)
        self.is_moving = False
        dx, dy = 0, 0

        mouse_x, mouse_y = pygame.mouse.get_pos()

        playerCentarX = self.x + (self.width / 2)

        playerCentarY = self.y + (self.height / 2)
        
        camera = pygame.Surface.get_rect(pygame.display.get_surface()).center
        # determine which way facing based on mouse position compared to player
        if mouse_x < camera[0]:  self.facing_dir = 0  
        else:self.facing_dir = 1  
        
        # Handle keybord input for movement and actions
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
            self.is_moving = True
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
            self.is_moving = True
            
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed
            self.is_moving = True
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed
            self.is_moving = True

        # Handle walking sound playback

        if self.is_moving and not self.walking_sound_playing:
            volume = 0.3 * game_settings.get_sfx_volume()
            self.walking_sound.set_volume(volume)
            self.walking_sound.play(-1)
            self.walking_sound_playing = True

        elif not self.is_moving and self.walking_sound_playing:
            self.walking_sound.stop()
            self.walking_sound_playing = False

        #normalise diagronal movement
        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071
        
        # Apply delta time factor for framerate independence
        #otherwise home pc runs much faster than school pc and makes testing difficult
        dx*=dtFactor

        dy*=dtFactor
        
        self.move_and_collide(dx, dy, tiles, game, spike_tiles)

        # Check for level transition
        for tile in endlevel_tiles:
            if self.get_rect(self.x, self.y).colliderect(tile):
                game.next_level()

    def move_and_collide(self, dx: float, dy: float, tiles: list[pygame.Rect], game: Game, spike_tiles: list[pygame.Rect]) -> None:
        """Move the player by

        Axes are processed separately so the player slides along walls rather
        than stopping dead

        Args:
            dx: Horizontal movement 
            dy: Vertical movement 
            tiles: Wall collision rect
            game: Game instance
            spike_tiles: Active spike
        """
        self.x+=dx
        playerRect= self.get_rect(self.x, self.y)
        
        # Check horizontal collisions
        for wall in tiles:
            if playerRect.colliderect(wall):
                if dx > 0:  

                    self.x = wall.left - self.collision_width - self.collisionoffset_x
                elif dx < 0:  
                    self.x = wall.right - self.collisionoffset_x
                break
        
        # Check horizontal spike collisions
        if spike_tiles:
            playerRect = self.get_rect(self.x,self.y)
            for spike in spike_tiles:
                if playerRect.colliderect(spike):
                    game.player_damage(80)
                    if dx > 0: 
                        self.x = spike.left - self.collision_width - self.collisionoffset_x
                    elif dx < 0: 

                        self.x = spike.right - self.collisionoffset_x
                    break
        
        self.y += dy
        playerRect = self.get_rect(self.x, self.y)
        # Check vertical collisions
        for wall in tiles:
            if playerRect.colliderect(wall):
                if dy > 0:  
                    self.y = wall.top - self.collision_height - self.collision_offset_y
                elif dy < 0: 
                    self.y = wall.bottom - self.collision_offset_y
                break
        # Check vertical spike collisions
        if spike_tiles:
            playerRect = self.get_rect(self.x, self.y)
            for spike in spike_tiles:
                if playerRect.colliderect(spike):
                    game.player_damage(80)
                    if dy > 0: 
                        self.y = spike.top - self.collision_height - self.collision_offset_y
                    elif dy < 0:  
                        self.y = spike.bottom - self.collision_offset_y
                    break

    def get_rect(self, x: float, y: float) -> pygame.Rect:
        """Return the player's collision rectangle

        The collision box is smaller than sprite so
        player can squeeze past tight gaps

        Args:
            x: World x-coordinate to use for the calculation.
            y: World y-coordinate to use for the calculation.

        Returns:
            ``pygame.Rect`` representing the collision bounds.
        """
        return pygame.Rect(
            x + self.collisionoffset_x,
            y + self.collision_offset_y,

            self.collision_width,
            self.collision_height
        )

    def update_animation(self, dt: float) -> None:
        """Advance the sprite animation timer and flip to the next frame.

        Args:
            dt: Delta time
        """
        self.animation_timer += dt
        
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            
            #cache frame counts for better performence
            if self.is_moving:
                frameCount= len(self.walk_frames)
                if frameCount > 0: self.current_frame=(self.current_frame+ 1)% frameCount
            else:
                frameCount = len(self.idle_frames)
                if frameCount >0: self.current_frame =(self.current_frame + 1)% frameCount

    def draw(self, surface: pygame.Surface, camera: Camera | None = None) -> None:
        """Render the player sprite to surface

        Args:
            surface: Pygame surface to draw onto
            camera: Optional camera
        """
        # Get current frame
        if self.is_moving: frames = self.walk_frames
        else: frames = self.idle_frames
        
        # if no frames skip to avoid errors
        #if len(frames) == 0:return
        
        # Ensure current_frame is within bounds
        if self.current_frame >= len(frames): self.current_frame = 0
            
        current_img = frames[self.current_frame]
        
        # Apply horizontal flip if facing left
        if self.facing_dir == 0:

            current_img = pygame.transform.flip(current_img, True, False)
        
        # Position the sprite
        if camera:
            
            draw_x = self.x*camera.zoom+camera.offset_x
            draw_y = self.y*camera.zoom+camera.offset_y

            scaled_img = pygame.transform.scale(
                current_img, 
                (int(self.width *camera.zoom),int(self.height   * camera.zoom))
            )
            surface.blit( scaled_img, (draw_x, draw_y))
        else:
            surface.blit(current_img ,(self.x,self.y))