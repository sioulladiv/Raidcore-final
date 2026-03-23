"""Bullet projectile for the gun weapon."""
from __future__ import annotations

import math
import pygame

from world.camera import Camera


class Bullet:
    def __init__(
        self,
        x: float,

        y: float,
        angle: float,
        speed: float,
        damage: float,
        radius: float = 4,

    ) -> None:
        """Create a bullet

        Args:
            x: x-coordinate.
            y: y-coordinate.
            angle: Travel direction
            speed: speed
            damage: Hit-points removed from target impact
            radius: Collision radius in pixels 
        """

        self.x = x 
        self.y = y  
        self.angle = angle
        self.speed = speed
        self.damage = damage

        self.radius = radius
        self.alive = True
        self.trail = []  

        self.trail_length = 3  
        self.trailCounter = 0  
        self.trailSpacing = 2  
        
        pygame.mixer.init()

        self.bullet_impact_sound = pygame.mixer.Sound("Assets/Sounds/bullet_impact.mp3")
        
    def update(self, dt: float = 16.67, collision_tiles: list[pygame.Rect]|None=None)-> None:

        """
        Advance the bullet position and update its trail

        Args:
            dt: Delta time in milliseconds.
            collision_tiles: Wall rectangles

        """
        if self.alive:
            # Calculate delta time factor for 60 FPS 
            dtFactor = dt / 16.67  # 16.67ms = 1 frame at 60 FPS
            
            # move bullet
            dx = math.cos(self.angle) * self.speed * dtFactor
            dy = math.sin(self.angle) * self.speed * dtFactor
            
            # check for collisions with walls
            if collision_tiles:
                self.move_and_collide(dx, dy, collision_tiles)
            else:
                self.x += dx
                self.y += dy
            
            #Update trail
            self.trailCounter += 1
            if self.trailCounter >= self.trailSpacing:
                #add current position to trail and reset the counter
                self.trail.append((self.x, self.y))
                self.trailCounter = 0
                if len( self.trail) > self.trail_length:
                    self.trail.pop(0)
        else:
            self.trail.clear()

    def draw(self, surface: pygame.Surface, camera: Camera)-> None:

        """
        Render bullet and it's trail.

        Args:
            surface: Pygame surface to draw onto
            camera: Camera for world toscreen transformation

        """                           

        # Don't draw if bullet dead or trail empty
        if not self.alive and not self.trail:return
        
        # Draw trailing pixels (just smaller white squares behind the main bullet)
        if len(self.trail) > 1:
            for i in range(len(self.trail)- 1):  

                trail_x, tral_y = self.trail[i]
                
                # transform to screen coordinates
                screen_x= trail_x*camera.zoom + camera.offset_x
                screen_y= tral_y*camera.zoom + camera.offset_y
                
                # Smaller pixel size for trail smaller for older trail position
                size_factor =(i +1) /len(self.trail)  

                trailPixleSize = max(1,int(camera.zoom * 2 * size_factor*0.7))  # 70% of main bullet
                
                # Draw white square for trail pixel
                trail_rect = pygame.Rect(

                    int(screen_x - trailPixleSize // 2),
                    int(screen_y - trailPixleSize // 2),
                    trailPixleSize,
                    trailPixleSize

                )
                pygame.draw.rect(surface, (255, 255, 255), trail_rect)  
                # White trail pixels
        
        # Draw main bullet as a larger white squaere
        if self.alive:
            screen_x = self.x * camera.zoom + camera.offset_x
            screen_y = self.y * camera.zoom + camera.offset_y
            # Main bullet is white and larger
            bullet_colour = (255, 255, 255)  
            
            # Main bullet pixel size
            pixel_size = max(1, int(camera.zoom * 1.5))
            bulet_rect = pygame.Rect( int(screen_x- pixel_size// 2), int(screen_y -pixel_size//2),pixel_size,pixel_size
            )
            pygame.draw.rect( surface, bullet_colour, bulet_rect)
    
    def move_and_collide(self, dx: float, dy: float, tiles: list[pygame.Rect]) -> None:
        """
        Move the bullet along each axis and mark dead on impact with wall

        Args:
            dx: Horizontal movement 
            dy: Vertical movement 
            tiles: Wall collision rect
        """

        # move horizontally and check for collisions
        new_x = self.x + dx

        bulet_rect = pygame.Rect(new_x - self.radius, self.y-self.radius,self.radius*2, self.radius  *2)
        
        # chheck for collision with any wall tiles
        collision = False
        for wall in tiles:
            if bulet_rect.colliderect(wall):
                collision = True
                self.bullet_impact_sound.set_volume(0.3)
                #self.bullet_impact_sound.play()
                break
        
        # If no collision, update position else  mark bullet as dead
        if not collision: self.x= new_x
        else:
            self.alive = False
            return
            
        new_y=self.y +dy

        
        bulet_rect= pygame.Rect(self.x -self.radius  ,new_y-self.radius , self.radius*2, self.radius * 2)
        
        
        for wall in tiles:
            if bulet_rect.colliderect(wall):
                self.alive = False
                return
        
        self.y = new_y

    def get_rect(self) -> pygame.Rect:
        """
        Return a rect for hit test
        """
        return pygame.Rect(self.x- self.radius,self.y -  self.radius, self.radius * 2,self.radius * 2)

    def is_completely_dead(self) -> bool:
        #true if bullet is dead and trail empy
        return not self.alive