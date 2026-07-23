import pygame
import random

import settings as cfg

pygame.font.init()
POWERUP_FONT = pygame.font.Font(None, 20)


class Paddle:
    """ Our main player, Paddle, moves only horizontally. """

    def __init__(self) -> None:
        self.original_width = cfg.PADDLE_WIDTH
        self.width = self.original_width
        self.rect = pygame.Rect(0, 0, self.width, cfg.PADDLE_HEIGHT)
        self.rect.midbottom = (cfg.WIDTH // 2, cfg.HEIGHT - 20)
        self.speed = cfg.PADDLE_SPEED
        self.vx = 0

        self.power_up_timers = {
            'extend': 0,
            'shrink': 0,
            'laser': 0,
        }
        self.has_laser = False

    def reset(self):
        self.width = self.original_width
        self.rect.width = self.width
        self.rect.midbottom = (cfg.WIDTH // 2, cfg.HEIGHT - 20)
        self.has_laser = False
        for key in self.power_up_timers:
            self.power_up_timers[key] = 0

    def move(self, keys: pygame.key.ScancodeWrapper):
        """ Moves the Paddle if the key is pressed. """
        self.vx = 0
        if keys[pygame.K_LEFT]:
            self.vx = -self.speed
        elif keys[pygame.K_RIGHT]:
            self.vx = self.speed

        self.rect.x += self.vx

        if self.rect.left < cfg.FIELD_LEFT:
            self.rect.left = cfg.FIELD_LEFT
        if self.rect.right > cfg.FIELD_RIGHT:
            self.rect.right = cfg.FIELD_RIGHT

        self._update_power_ups()

    def activate_power_up(self, power_type):
        duration = 600
        if power_type == 'extend':
            if self.power_up_timers['extend'] <= 0:
                center = self.rect.centerx
                self.width = 150
                self.rect.width = self.width
                self.rect.centerx = center
            self.power_up_timers['extend'] = duration
        elif power_type == 'shrink':
            if self.power_up_timers['shrink'] <= 0:
                center = self.rect.centerx
                self.width = 60
                self.rect.width = self.width
                self.rect.centerx = center
            self.power_up_timers['shrink'] = duration
        elif power_type == 'laser':
            self.has_laser = True
            self.power_up_timers['laser'] = duration

    def _update_power_ups(self):
        if self.power_up_timers['extend'] > 0:
            self.power_up_timers['extend'] -= 1
            if self.power_up_timers['extend'] <= 0:
                center = self.rect.centerx
                self.width = self.original_width
                self.rect.width = self.width
                self.rect.centerx = center
        if self.power_up_timers['shrink'] > 0:
            self.power_up_timers['shrink'] -= 1
            if self.power_up_timers['shrink'] <= 0:
                center = self.rect.centerx
                self.width = self.original_width
                self.rect.width = self.width
                self.rect.centerx = center
        if self.power_up_timers['laser'] > 0:
            self.power_up_timers['laser'] -= 1
            if self.power_up_timers['laser'] <= 0:
                self.has_laser = False

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders the Paddle on the screen. """
        pygame.draw.rect(screen, cfg.PADDLE_COLOR, self.rect, border_radius=5)


class Brick:
    """
        Class for Game's brick.

        HP = -1: Level Boundary
        HP = 0: Indestructable
        HP = 1, 2: One / Two hit
    """

    def __init__(self, col: int, row: int, hp: int) -> None:
        self.hp = hp
        self.color = cfg.BRICK_COLORS[hp]
        self.rect = pygame.Rect(
            cfg.FIELD_LEFT + col * cfg.BRICK_WIDTH,
            cfg.TOP_OFFSET + row * cfg.BRICK_HEIGHT,
            cfg.BRICK_WIDTH,
            cfg.BRICK_HEIGHT,
        )

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders a Brick in a certain row and col. """
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, cfg.DARK_GRAY, self.rect, 2)

    def hit(self):
        """ Handles the Brick Hit. Returns bonus type or None. """
        if self.hp > 0:
            self.hp -= 1
            if self.hp > 0:
                self.color = cfg.BRICK_COLORS[self.hp]
                return None
        if random.random() < cfg.BONUS_PROBABILITY:
            return random.choice(list(PowerUp.PROPERTIES.keys()))
        return None


class Ball:
    """ Ball Actor class. """

    def __init__(self, x: int, y: int) -> None:
        self.radius = cfg.BALL_RADIUS
        self.rect = pygame.Rect(
            x - self.radius,
            y - self.radius,
            2 * self.radius,
            2 * self.radius,
        )
        self.fx = float(self.rect.x)
        self.fy = float(self.rect.y)
        self.base_speed_x = cfg.BALL_SPEED_X
        self.base_speed_y = cfg.BALL_SPEED_Y
        self.vx = float(self.base_speed_x)
        self.vy = float(self.base_speed_y)

        self.speed_up_timer = 0
        self.speed_down_timer = 0
        self.is_speed_up = False
        self.is_speed_down = False

    def reset(self, x: int, y: int) -> None:
        self.rect.center = (x, y)
        self.fx = float(self.rect.x)
        self.fy = float(self.rect.y)
        self.vx = float(self.base_speed_x) * random.choice((1, -1))
        self.vy = float(self.base_speed_y)
        self.is_speed_up = False
        self.is_speed_down = False
        self.speed_up_timer = 0
        self.speed_down_timer = 0

    def activate_power_up(self, power_type):
        if power_type == 'speed_up' and not self.is_speed_up:
            self.vx *= 1.5
            self.vy *= 1.5
            self.is_speed_up = True
            self.speed_up_timer = 600
        elif power_type == 'speed_down' and not self.is_speed_down:
            self.vx *= 0.6
            self.vy *= 0.6
            self.is_speed_down = True
            self.speed_down_timer = 600

    def update(self) -> None:
        """ Updates the Ball's position for the each frame. """
        if self.is_speed_up:
            self.speed_up_timer -= 1
            if self.speed_up_timer <= 0:
                self.vx /= 1.5
                self.vy /= 1.5
                self.is_speed_up = False

        if self.is_speed_down:
            self.speed_down_timer -= 1
            if self.speed_down_timer <= 0:
                self.vx /= 0.6
                self.vy /= 0.6
                self.is_speed_down = False

        self.fx += self.vx
        self.fy += self.vy
        self.rect.x = int(self.fx)
        self.rect.y = int(self.fy)

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders the Ball. """
        pygame.draw.circle(screen, cfg.BALL_COLOR, self.rect.center, self.radius)


class PowerUp:
    """
        Power-Up class that drops from destroyed bricks.

        Each power-up has a unique color, letter icon, and effect.
    """

    PROPERTIES = {
        'extend': {'color': (60, 60, 255), 'char': 'E', 'message': 'PADDLE EXTEND'},
        'laser': {'color': (255, 60, 60), 'char': 'L', 'message': 'LASER CANNONS'},
        'extra_life': {'color': (255, 105, 180), 'char': '1', 'message': 'EXTRA LIFE'},
        'shrink': {'color': (148, 0, 211), 'char': 'K', 'message': 'PADDLE SHRINK'},
        'speed_up': {'color': (255, 69, 0), 'char': 'F', 'message': 'BALL SPEED UP'},
        'speed_down': {'color': (0, 191, 255), 'char': 'D', 'message': 'BALL SPEED DOWN'},
    }

    def __init__(self, x: int, y: int, power_type: str) -> None:
        self.width = 30
        self.height = 15
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.speed_y = 3
        self.type = power_type
        self.color = self.PROPERTIES[power_type]['color']
        self.char = self.PROPERTIES[power_type]['char']

    def update(self) -> None:
        self.rect.y += self.speed_y

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.color, self.rect, border_radius=3)
        text_surf = POWERUP_FONT.render(self.char, True, cfg.WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)


class Laser:
    """ Laser projectile fired from the paddle. """

    def __init__(self, x: int, y: int) -> None:
        self.width = 4
        self.height = 12
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.color = cfg.YELLOW
        self.speed_y = -8

    def update(self) -> None:
        self.rect.y += self.speed_y

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.color, self.rect)
