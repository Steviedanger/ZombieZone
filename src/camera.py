"""Camera that follows the player across the scrolling world."""

import pygame

from . import settings


class Camera:
    """Tracks an offset that converts world coordinates to screen coordinates.

    The offset is the top-left world position currently shown at screen (0, 0).
    World point P is drawn at ``P - offset``. The camera centers on its target
    and is clamped so it never shows past the edges of the world.
    """

    def __init__(self, world_width=settings.WORLD_WIDTH,
                 world_height=settings.WORLD_HEIGHT):
        self.world_width = world_width
        self.world_height = world_height
        self.offset = pygame.math.Vector2(0, 0)

    def update(self, target_pos):
        """Center the view on ``target_pos`` (a world-space Vector2/tuple)."""
        x = target_pos[0] - settings.SCREEN_WIDTH / 2
        y = target_pos[1] - settings.SCREEN_HEIGHT / 2

        # Clamp so we never scroll past the world bounds.
        max_x = max(0, self.world_width - settings.SCREEN_WIDTH)
        max_y = max(0, self.world_height - settings.SCREEN_HEIGHT)
        self.offset.x = max(0, min(x, max_x))
        self.offset.y = max(0, min(y, max_y))

    def apply(self, world_pos):
        """Return screen coordinates (tuple) for a world position."""
        return (world_pos[0] - self.offset.x, world_pos[1] - self.offset.y)

    def apply_rect(self, rect):
        """Return a rect shifted into screen space."""
        return rect.move(-self.offset.x, -self.offset.y)

    def screen_to_world(self, screen_pos):
        """Convert a screen position (e.g. the mouse) back to world space."""
        return pygame.math.Vector2(screen_pos[0] + self.offset.x,
                                   screen_pos[1] + self.offset.y)

    def visible_rect(self):
        """The world-space rect currently visible on screen."""
        return pygame.Rect(int(self.offset.x), int(self.offset.y),
                           settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
