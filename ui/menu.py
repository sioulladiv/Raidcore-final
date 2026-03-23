from __future__ import annotations

import pygame
import sys
import os
import json

from config.game_settings import game_settings


class Slider:
    def __init__(self, x: int, y: int, width: int, height: int, default_value: float = 50) -> None:
        """Create a Slider.

        Args:
            x: xcoordinate on screen
            y: ycoordinate on screen
            width:Track width 
            height:Track height
            default_value: Initial value
        """
        self.x = x
        self.y =y

        self.width = width

        self.height = height
        self.max_val = 100


        self.value = default_value
        self.handle_width = 20

        self.handle_height = height + 10
        self.dragging = False
        
        self.track_colour =(100, 100, 100)
        self.handle_colour = (255, 255, 255)
        self.handle_hover_colour = (200, 200, 200)

    def get_handle_x(self) -> float:
        """Return screen x-coordinate of left edge of the handle."""
        return self.x + (self.width - self.handle_width) * (self.value / self.max_val)

    def update(self, surface: pygame.Surface) -> None:
        """Process mouse input and redraw slider onto *surface*.

        Args:
            surface: Pygame surface to draw slider onto.
        """
        mouse_pos = pygame.mouse.get_pos()

        mouse_pressd = pygame.mouse.get_pressed()[0]
        
        # cehck if mouse is over handle or dragging the handle
        # If so then update the value based on mouse x possition relative to slider x position
        handle_x = self.get_handle_x()
        handl_rect = pygame.Rect(handle_x, self.y-5,  self.handle_width, self.handle_height)
        

        if handl_rect.collidepoint(mouse_pos) or self.dragging:
            if mouse_pressd:
                self.dragging = True
                # Calculate value based on mouse x position relative to slider x position
                relitive_x = mouse_pos[0] - self.x
                self.value = (relitive_x / self.width) * self.max_val
                self.value = max(0, min(self.value, self.max_val))
        
        if not mouse_pressd: self.dragging = False
            
        self.draw(surface)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the slider track and handle.

        Args:
            surface: Pygame surface to draw onto.
        """
        # Draw track as a grey rectangle

        track_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surface, self.track_colour, track_rect)
        
        handle_x = self.get_handle_x()
        handl_rect = pygame.Rect(handle_x, self.y - 5, self.handle_width, self.handle_height)
        
        mouse_pos = pygame.mouse.get_pos()
        colour = self.handle_hover_colour if handl_rect.collidepoint(mouse_pos) else self.handle_colour
        
        pygame.draw.rect(surface, colour, handl_rect)
        pygame.draw.rect(surface, (0, 0, 0), handl_rect, 2)  


class BunkerMenu:
    def __init__(self, screen_width: int, screen_height: int, displaySize: float, is_pause_menu: bool = False) -> None:
        """Create the main menu and initialise all sub screen assets.

        Args:
            screen_width: Screen width 
            screen_height: Screen height 
            displaySize: Scaling ratio  
            is_pause_menu:if true, replaces "Start Game" with "Continue"
        """
        pygame.init()
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.displaySize = displaySize
        self.is_pause_menu = is_pause_menu
        # Create a resizable window and set the caption based on menu type
        self.screen = pygame.display.set_mode((screen_width, screen_height), pygame.RESIZABLE)

        #set window title based on whether this is a pause menu or the main menu
        pygame.display.set_caption("Dungeon Escape - Pause Menu" if is_pause_menu else "Dungeon Escape - Main Menu")

        # Define menu options and fonts
        firstOption = "Continue" if is_pause_menu else "Start Game"
        self.menu_options = [firstOption, "Controls", "Settings", "Credits", "Exit"]
        self.selected_option = 0

        #deine some common colours that will be reused multiple times
        self.white = (255, 255, 255)
        self.black = (0, 0, 0)
        self.grey = (128, 128, 128)

        self.dark_grey = (64, 64, 64)
        self.red = (255, 0, 0)
        self.blue = (100, 150, 255)

        self.full_path_font = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Assets", "Fonts", "minecraft_font.ttf")


        self.title_font = pygame.font.Font(self.full_path_font, int(96*self.displaySize))
        self.subtitle_font = pygame.font.Font(self.full_path_font, int(48*self.displaySize))

        self.menu_font = pygame.font.Font(self.full_path_font, int(42*self.displaySize))
        self.small_font = pygame.font.Font(self.full_path_font, int(32*self.displaySize))

        self.button_width = int(350 * self.displaySize)

        self.button_height = int(70 * self.displaySize)
        self.button_spacing = int(20 * self.displaySize)

        self.sliders = []


        # Create sliders for master, music and SFX volume with default values from game_settings
        self.masterVolume_slider = Slider(

            x=screen_width // 2 - 150,
            y=screen_height // 2 + 150,
            width=300,
            height=20,
            default_value=game_settings.settings["master_volume"]
        )
        self.musicVolume_slider = Slider(
            x=screen_width //2- 150,
            y=screen_height // 2 + 270,
            width=300,
            height=20,
            default_value=game_settings.settings["music_volume"]
        )





        self.SFXVolume_slider = Slider(
            x=screen_width // 2 -150,
            y=screen_height // 2 + 390,
            width=300,
            height=20,
            default_value=game_settings.settings["sfx_volume"]
        )

        self.sliders.append(self.masterVolume_slider)


        self.sliders.append(self.musicVolume_slider)
        self.sliders.append(self.SFXVolume_slider)

        centreX = screen_width // 2
        start_y = screen_height // 2 - 50
        
        self.buttons = []
        # compute button rects for each menu option and store in self.buttons for mouse interaction
        for i in range(len(self.menu_options)):
            button_rect = pygame.Rect(
                centreX - self.button_width // 2,
                start_y + i * (self.button_height + self.button_spacing),
                self.button_width,
                self.button_height
            )
            self.buttons.append(button_rect)

        self.clock = pygame.time.Clock()
        # State variables for sub-screens
        self.show_controls = False
        self.show_credits = False
        self.show_settings = False
        self.player_data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "player.json")
        self.player_data = self.load_player_data()


    def load_player_data(self) -> dict:
        """Load player summary data from config/player.json."""
        fallback = {"highest_level":0, "time":0}
        try:
            with open(self.player_data_path, "r") as f:
                loaded = json.load(f)
                if isinstance(loaded, dict):
                    fallback.update(loaded)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            pass
        return fallback

    def draw_player_data(self) -> None:
        """Render a small player data summary in the main menu."""
        if self.is_pause_menu:
            return

        self.player_data = self.load_player_data()
        highest_level = int(self.player_data.get("highest_level", 0))
        completion_time = int(self.player_data.get("time", 0))

        info_lines = [
            f"Heighest Level: {highest_level}",
            f"Last Run Tmie: {completion_time}s",
        ]

        start_x = int(40 * self.displaySize)
        start_y = self.screen_height - int(120 * self.displaySize)
        for i, line in enumerate(info_lines):
            text = self.small_font.render(line, True, self.white)
            self.screen.blit(text, (start_x, start_y + i * int(34 * self.displaySize)))

    def handle_events(self) -> str | None:
        """Process all pending pygame events and return an action string.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:

                return "quit"

            # Handle keybord navigation and selection
            elif event.type == pygame.KEYDOWN:
                if self.show_controls or self.show_credits or self.show_settings:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        # Save settings when closing settings screen
                        if self.show_settings:
                            game_settings.update_from_sliders(
                                self.masterVolume_slider,
                                self.musicVolume_slider,
                                self.SFXVolume_slider
                            )
                        self.show_controls = False
                        self.show_credits = False
                        self.show_settings = False
                # Only allow menu navigation if not in a sub-screen
                elif event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.menu_options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.menu_options)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return self.handle_selection()
                elif event.key == pygame.K_ESCAPE:
                    return "continue_game" if self.is_pause_menu else "quit"

            # Handle mouse hvoer and clicks for menu options
            elif event.type == pygame.MOUSEMOTION:
                if not (self.show_controls or self.show_credits or self.show_settings):
                    mouse_pos = pygame.mouse.get_pos()
                    for i, button in enumerate(self.buttons):
                        if button.collidepoint(mouse_pos):
                            self.selected_option = i
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not (self.show_controls or self.show_credits or self.show_settings):
                    mouse_pos = pygame.mouse.get_pos()
                    for i, button in enumerate(self.buttons):
                        if button.collidepoint(mouse_pos):
                            self.selected_option = i
                            return self.handle_selection()
                elif event.button == 1 and (self.show_controls or self.show_credits):
                    self.show_controls = False
                    self.show_credits = False
        
        if self.show_settings:
            for slider in self.sliders:
                slider.update(self.screen)
        
        return None

    def handle_selection(self) -> str | None:
        """Act on the currently highlighted menu option.

        Returns:
            ``'start_game'``, ``'continue_game'``, ``'quit'``, or ``None``
            when a sub-screen is opened instead of returning to the caller.
        """
        selected = self.menu_options[self.selected_option]
        if selected == "Start Game":
            return "start_game"
        elif selected == "Continue":
            return "continue_game"
        elif selected == "Controls":
            self.show_controls = True
            return None
        elif selected == "Credits":
            self.show_credits = True
            return None
        elif selected == "Settings":
            self.show_settings = True
            return None
        elif selected == "Exit":
            return "quit"

    def draw_info_screen(self, title: str, content_lines: list[str]) -> None:
        """Render a generic info overlay used for Controls  Credits.
        """
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)

        overlay.fill(self.black)

        self.screen.blit(overlay, (0, 0))
        
        box_width = 800*self.displaySize

        box_hight = 600*self.displaySize
        box_x = (self.screen_width - box_width) // 2
        box_y = (self.screen_height - box_hight) // 2
        
        info_box = pygame.Rect(box_x, box_y, box_width, box_hight)
        pygame.draw.rect(self.screen, self.dark_grey, info_box)
        pygame.draw.rect(self.screen, self.white, info_box, 3)
        
        title_text = self.subtitle_font.render(title, True, self.blue)
        title_rect = title_text.get_rect(center=(self.screen_width // 2, box_y + 60*self.displaySize))
        self.screen.blit(title_text, title_rect)

        start_y = box_y + 120*self.displaySize
        for i, line in enumerate(content_lines):
            text = self.small_font.render(line, True, self.white)
            text_rect = text.get_rect(center=(self.screen_width // 2, start_y + i * 40*self.displaySize))
            self.screen.blit(text, text_rect)
        
        close_text = self.small_font.render("Press ESC or ENTER to close", True, self.grey)
        close_rect = close_text.get_rect(center=(self.screen_width // 2, box_y + box_hight - 40*self.displaySize))
        self.screen.blit(close_text, close_rect)


    def draw(self) -> None:

        """Render the main menu (or the currently active sub-screen)."""
        self.screen.fill(self.black)
        
        title_text = self.title_font.render("RAIDCORE", True, self.red)
        title_rect = title_text.get_rect(center=(self.screen_width // 2,200))
        
        self.screen.blit(title_text, title_rect)

        for i, (option, button_rect) in enumerate(zip(self.menu_options, self.buttons)):
            text_colour = self.white if i == self.selected_option else self.grey
        
            if i == self.selected_option: arrow_text = ">"
            else: arrow_text = ""
            text_surface = self.menu_font.render(f"{arrow_text} {option}", True, text_colour)
            text_rect = text_surface.get_rect(center=button_rect.center)
            self.screen.blit(text_surface, text_rect)

        self.draw_player_data()

        if self.show_controls:

            controls_content = [

                "WASD or Arrow Keys - Move",
                "",
                "Mouse - Aim weapon",
                "Left Click - Atack",
                "Scroll Wheel or 1/8 - Switch weapon",
                "ESC - Pause game and open menu",
                "E - Interact with chests and leverss",
            ]
            self.draw_info_screen("CONTROLS", controls_content)
        
    
        elif self.show_credits:
            credits_content = [
                "DUNGEON ESCAPE",
                "",
                "Developed by: pingpongmaster"

            ]

            self.draw_info_screen("CREDITS", credits_content)
        elif self.show_settings:
            self.draw_settings_screen()

    def draw_settings_screen(self) -> None:

        """Render the settings sub-screen with volume sliders."""

        overlay = pygame.Surface(( self.screen_width,self.screen_height))
        overlay.set_alpha(200)
        overlay.fill(self.black)
        self.screen.blit(overlay, (0, 0))
        
        box_width = 800

        box_hight = 600

        box_x= (self.screen_width - box_width)//2

        box_y= (self.screen_height - box_hight)//2
        
        # Draw settings background box
        info_box = pygame.Rect(box_x,box_y, box_width,box_hight)
        pygame.draw.rect(self.screen, self.dark_grey, info_box)
        pygame.draw.rect(self.screen, self.white, info_box, 3)
        
        #draw title and slider label
        title_text = self.subtitle_font.render("SETTINGS", True, self.blue)
        title_rect = title_text.get_rect(center=(self.screen_width // 2, box_y + 60))
        self.screen.blit(title_text, title_rect)
        
        labels = ["Master Volume", "Music Volume", "SFX Volume"]
        start_y = box_y + 150
        
        # Draw each slider with its label and position them vertically with spacing
        for i, (label, slider) in enumerate(zip(labels, self.sliders)):

            
            label_text = self.small_font.render(f"{label}: {int(slider.value)}%", True, self.white)
            #Centre label text above the slider
            label_rect = label_text.get_rect(center=(self.screen_width//2, start_y + i*120))
            self.screen.blit(label_text, label_rect)
            
            slider.y =start_y + i*120 + 30
            slider.draw(self.screen)
        
        close_text = self.small_font.render("Press ESC or ENTER to close", True, self.grey)
        close_rect = close_text.get_rect(center=(self.screen_width // 2, box_y + box_hight - 40))
        self.screen.blit(close_text, close_rect)

    def run(self) -> str | None:
        """Block and run the menu event loop until an action is selected.

        Returns:
            ``'start_game'`` when the player starts, or ``None`` when the
            player quits without starting.
        """
        while True:
            try:
                self.clock.tick(60)
                action = self.handle_events()

                if action:
                    if action in ["quit", "exit"]:
                        # In pause mode, return to the game loop so it can decide
                        # whether to continue, restart, or quit via its own overlay.
                        if self.is_pause_menu:
                            return "quit"
                        break
                    return action
                self.draw()
                pygame.display.flip()
            except KeyboardInterrupt:
                # dubug as I keep gettting menu interrupts
                continue
        # Let the caller decide when to quit pygame.
        return "quit"
