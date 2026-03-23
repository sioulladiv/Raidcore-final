
import pygame
from game import Game
from ui.menu import BunkerMenu
from ui.music import Music

if __name__ == "__main__":
    pygame.init()
   
    info = pygame.display.Info()
    # get screen dimensions for scaling for wlaterw
    screen_width: int = info.current_w
    screen_height: int = info.current_h
    #screen size of pc used to ddesing game 
    baseWidht = 2560
    baseHeigth = 1440
    displaySize= screen_width / baseWidht
    music = Music()
    #initialise menu and run it, then start the game if the player selectes "Start Game"
    menu = BunkerMenu(screen_width, screen_height, displaySize)
    menu_result = menu.run()
    if menu_result == "start_game":
        game = Game(screen_width, screen_height, displaySize, zoom_level=1.0, music=music)
        game.run()
    else:
        print("Exiting gaem")

    pygame.quit()


