
"""Base class for all equippable items in the gaemn """

class Items:


    def __init__(self, x: float, y: float, item: str, height: int = 16, width: int = 16) -> None:
        """Initialise an item at the given possition.

        Args:
            x: World x-coordinate.
            y: World y-coordinate.
            item: String identifier /type name of the item
            height: Sprite height 
            width: Sprite width
        """
        self.type = item
        self.x = x
        self.y = y
        self.height = height
        self.width = width