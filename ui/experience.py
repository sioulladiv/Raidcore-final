import pygame


class ExperienceBar:
    """Vertical experience bar displayed in the bottom-right corner of the screen.

    Fills from the bottom upward as the player accumulates XP.
    """

    def __init__(self, x: float, y: float, width: int, height: int, displaySize: float) -> None:
        """Create an ExperienceBar.

        Args:
            x:screen x-coordinate 
            y:screen y-coordinate 
            width: Bar width 
            height: Bar height
            displaySize: Scaling ratio 
        """
        self.x =x
        self.y= y
        self.width = width*2

        self.height = height

        self.displaySize = displaySize

        self.experience = 100

        
        self.border_thickness = max(1, int(self.height * 0.07))

    def update(self, experience: float) -> None:
        """Set the current XP fill level ).
        Args:
            experience: XP value 
        """
        self.experience = max( 0, min(100,int(experience)))

    def update_animation(self, dt: float) -> None:
        """Reserved for future animation logic currently a no-op.
        Args:
            dt: Delta time in milliseconds.
        """
        pass

    def draw(self, screen: pygame.Surface) -> None:
        """Render the experience bar at its fixed screen position.

        Args:
            screen: The main display surface.
        """
        outerRect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, (200, 200, 200), outerRect, self.border_thickness)

        inner_x = self.x + self.border_thickness

        inner_y = self.y + self.border_thickness

        innerWidht = max(0, self.width - 2 * self.border_thickness)
        innerH = max(0, self.height - 2 * self.border_thickness)

        inner_bg = pygame.Rect(inner_x, inner_y, innerWidht, innerH)
        pygame.draw.rect (screen, (0, 0, 0), inner_bg)

        fill_h = int(innerH*(self.experience / 100.0))
        
        if fill_h > 0:
            fill_y = inner_y + innerH-fill_h  

            fill_rect = pygame.Rect(inner_x, fill_y, innerWidht, fill_h)
            pygame.draw.rect(screen, (150, 150, 150), fill_rect)
