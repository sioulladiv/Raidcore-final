from __future__ import annotations

import pygame
import math

from entities.player import Player


class Lever:
 2, pulling all four levers deactivates the spike traps.
    def __init__(self, x: float, y: float, task_type: str, height: int = 32, width: int = 32, lever_id: str | None = None) -> None:
        """Create a lever.

        Args:
            x:  x-coordinate
            y: y-coordinate 
            task_type: Type tag 
            height: Sprite height 
            width: Sprite width 
            lever_id: Unique identifier
        """
        
        self.type = task_type

        self.x = x
        self.y = y
        self.height = height
        self.width = width

        self.proximity_distance = 16
        self.interaction_distance = 16

        self.is_pulled = False
        self.lever_id = lever_id  

    def pull(self) -> bool:
        """Pull this lever.

        Returns:
            ``True`` if the lever was newly pulled, False if it was
            already in the pulled state.
        """
        if not self.is_pulled:
            self.is_pulled = True
            return True
        return False

    def get_rect(self) -> pygame.Rect:
        """Return the  rectangle for proximity testing
        """

        return pygame.Rect(self.x, self.y, self.width, self.height)

    def get_distance_to_player(self, player: Player) -> float:
        """
        Return the Euclidean distance between this levers centre and the
        player's centre.

        Args:
            player: The player entity.

        Returns:
            Distance in world pixels.
        """
        chestCentreX = self.x + self.width//2

        chestCentreY= self.y + self.height// 2
        playerCentreX= player.x + player.width// 2
        playerCentreY= player.y + player.height// 2
        
        dxx = chestCentreX - playerCentreX
        dyy = chestCentreY - playerCentreY

        return math.sqrt(dxx*dxx + dyy*dyy)

    def is_near_player(self,player: Player) -> bool:
        """Return True if the player is within the  range

        Args:
            player:The player entity.
        """
        return self.get_distance_to_player(player) <= self.proximity_distance

    def is_touching_player(self,player: Player) -> bool:
        """
        Return True if player within the interaction range.
        """
        return self.get_distance_to_player(player)<= self.interaction_distance

    def update(self, player: Player, dt: float, keys: pygame.key.ScancodeWrapper |None = None) -> bool:
        """always returns False"""
        return False