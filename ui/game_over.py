import pygame


class GameOverScreen:
    """
    Full-screen overlay shown when the plaeyr dies.

    Displays a title, optional message, and action buttons that respond
    to both keyboard and mouse input.
    """
    def __init__(self, screen_width: int, screen_height: int) -> None:
        """Create the game-over scren.

        Args:
            screen_width: Screen width in pixels.
            screen_height: Screen height in pixels.
        """
        self.screen_width = screen_width
        self.screen_height = screen_height

        self.font_large = pygame.font.Font(None,72)

        self.font_medium = pygame.font.Font(None,48)
        self.font_small = pygame.font.Font(None,32)        
        self.button_width = 300
        self.button_height = 60
        self.button_spacing = 20
        self.mode="game_over"
        self.button_actions =[]
        self.button_rects =[]
        self.selectd_button = 0

        self.set_mode("game_over")
        self.refresh_layout(screen_width, screen_height)

    def set_mode(self, mode: str) -> None:
        """Switch overlay mode and update available button actions."""

        self.mode= mode
        if mode =="exit_prompt":
            self.button_actions = [

                ("continue", "CONTINUE"),
                ("restart", "RESTART"),
                ("quit", "QUIT"),
            ]
        else:

            self.button_actions = [

                ("restart", "RESTART"),
                ("quit", "QUIT"),
            ]
        self.selectd_button =0
        self.refresh_layout( self.screen_width,self.screen_height)

    def refresh_layout(self, screen_width: int, screen_height: int) -> None:
        """Update button positions for the current window size."""
        self.screen_width = screen_width
        self.screen_height = screen_height

        centreX = self.screen_width // 2

        centreY = self.screen_height // 2
        start_y = centreY+50
        self.button_rects =[]

        for index, i in enumerate(self.button_actions):
            button_rect = pygame.Rect(
                centreX - self.button_width // 2,
                start_y + index * (self.button_height + self.button_spacing),
                self.button_width,
                self.button_height,
            )
            self.button_rects.append(button_rect)
        
    def handle_events(self, events: list[pygame.event.Event]) -> str | None:
        """
        Process pygame events and return an action string.
        Args:
            events: List of objects to process.

        """

        display_surface = pygame.display.get_surface()

        if display_surface is not None:
            self.refresh_layout(display_surface.get_width(), display_surface.get_height())

        # Handle keyboard navigation and selection
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selectd_button = (self.selectd_button - 1) % len(self.button_actions)
                elif event.key == pygame.K_DOWN:
                    self.selectd_button = (self.selectd_button + 1) % len(self.button_actions)

                # Enter or Space activates the selected button

                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return self.button_actions[self.selectd_button][0]

                elif event.key == pygame.K_ESCAPE:
                    if self.mode == "exit_prompt":
                        return "continue"

                    return "quit"

            #handle mouse movement to update selected button and click to activate
            elif event.type == pygame.MOUSEMOTION:
                mouse_pos = event.pos

                for index, button_rect in enumerate(self.button_rects):
                    
                    if button_rect.collidepoint(mouse_pos):
                        self.selectd_button = index
                        break


            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: 
                    mouse_pos = event.pos

                    for index, button_rect in enumerate(self.button_rects):
                        if button_rect.collidepoint(mouse_pos):
                            return self.button_actions[index][0]
       
       
        return None

    def draw(self, screen: pygame.Surface, level: int) -> None:
        """Render the game over overlay onto screen

        Args:
            screen: The main display surface
            level: Current level index for message selctt
        """

        self.refresh_layout(screen.get_width() ,screen.get_height())
        overlay = pygame.Surface((self.screen_width, self.screen_height))

        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        if self.mode == "exit_prompt":
            title =  "GAME OVER"
        else:
            title ="EXIT GAME"

        game_over_text = self.font_large.render(title, True, (255, 0, 0))
        game_over_rect = game_over_text.get_rect(( self.screen_width //2,self.screen_height // 2 -100))
        screen.blit(game_over_text, game_over_rect)
        if self.mode == "exit_prompt":
            message = "Pause hear, then choose what to do next."
        elif level < 3:
            message = "The quit button is just there"
        elif level < 4:
            message = "Three whole levels. Slow down, champ, your scaring me."
        elif level < 5:
            message = "Read the tutorial again."
        elif level < 6:
            message = "Seriously, just read the tutorial."
        elif level < 7:
            message = "Not bad. Almost like you know what you're doing."
        else:
            message = "One more try."

        instruction_text = self.font_small.render(message, True,(255, 255, 255))

        instruction_rect = instruction_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 30))
        screen.blit(instruction_text, instruction_rect)

        # Draw buttons
        for index, ((_, label), button_rect) in enumerate(zip(self.button_actions, self.button_rects)):
            is_selected = self.selectd_button == index
            border_colour = (255, 255, 255) if is_selected else (128, 128, 128)
            bg_colour = (64, 64, 64) if is_selected else (0, 0, 0)
            pygame.draw.rect(screen, bg_colour, button_rect)
            
            pygame.draw.rect(screen, border_colour, button_rect, 3)
            button_text = self.font_medium.render(label, True, border_colour)
            button_text_rect = button_text.get_rect(center=button_rect.center)
            screen.blit(button_text, button_text_rect)
