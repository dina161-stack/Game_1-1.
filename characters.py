import arcade
import math
from constants import *


class AnimatedCharacter:
    """Базовый класс для всех персонажей с анимацией ходьбы"""

    def __init__(self, x, y, body_color, name="", is_neighbor=False):
        self.x = x
        self.y = y
        self.name = name
        self.body_color = body_color
        self.is_neighbor = is_neighbor
        self.change_x = 0
        self.change_y = 0
        self.face_direction = 1
        self.walk_cycle = 0
        self.walking = False
        self.target_x = None
        self.target_y = None
        self.speed = 3

    def update(self):
        if self.target_x is not None:
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < self.speed:
                self.x = self.target_x
                self.y = self.target_y
                self.target_x = None
                self.target_y = None
                self.walking = False
            else:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
                self.walking = True
                if dx > 0:
                    self.face_direction = 1
                elif dx < 0:
                    self.face_direction = -1
        else:
            self.x += self.change_x * self.speed
            self.y += self.change_y * self.speed
            self.walking = (self.change_x != 0 or self.change_y != 0)
            if self.change_x > 0:
                self.face_direction = 1
            elif self.change_x < 0:
                self.face_direction = -1

        if self.walking:
            self.walk_cycle += 0.3
            if self.walk_cycle > math.pi * 2:
                self.walk_cycle = 0
        else:
            self.walk_cycle = 0

    def move_to(self, target_x, target_y):
        self.target_x = target_x
        self.target_y = target_y

    def draw(self):
        base_x = int(self.x)
        base_y = int(self.y)

        if self.walking:
            leg_offset = int(abs(math.sin(self.walk_cycle)) * 8)
            arm_offset = int(abs(math.sin(self.walk_cycle + 1.5)) * 8)
            bounce = int(abs(math.sin(self.walk_cycle * 2)) * 2)
            y = base_y - bounce
        else:
            leg_offset = 0
            arm_offset = 0
            bounce = 0
            y = base_y

        x = base_x

        # Тело
        self._draw_rect(x, y, 30, 35, self.body_color)
        # Голова
        self._draw_rect(x, y + 22, 24, 18, arcade.color.LIGHT_BROWN)
        # Глаза
        self._draw_rect(x - 8, y + 26, 4, 4, arcade.color.WHITE)
        self._draw_rect(x + 8, y + 26, 4, 4, arcade.color.WHITE)
        self._draw_rect(x - 7, y + 26, 2, 2, arcade.color.BLACK)
        self._draw_rect(x + 9, y + 26, 2, 2, arcade.color.BLACK)

        # Очки для соседа
        if self.is_neighbor:
            arcade.draw_line(x - 14, y + 28, x - 2, y + 28, arcade.color.BLACK, 2)
            arcade.draw_line(x - 14, y + 20, x - 2, y + 20, arcade.color.BLACK, 2)
            arcade.draw_line(x - 14, y + 20, x - 14, y + 28, arcade.color.BLACK, 2)
            arcade.draw_line(x - 2, y + 20, x - 2, y + 28, arcade.color.BLACK, 2)
            arcade.draw_line(x + 2, y + 28, x + 14, y + 28, arcade.color.BLACK, 2)
            arcade.draw_line(x + 2, y + 20, x + 14, y + 20, arcade.color.BLACK, 2)
            arcade.draw_line(x + 2, y + 20, x + 2, y + 28, arcade.color.BLACK, 2)
            arcade.draw_line(x + 14, y + 20, x + 14, y + 28, arcade.color.BLACK, 2)
            arcade.draw_line(x - 2, y + 24, x + 2, y + 24, arcade.color.BLACK, 2)

        # Руки
        if self.face_direction == 1:
            self._draw_rect(x - 22, y + 5 + arm_offset, 10, 25, self.body_color)
            self._draw_rect(x + 22, y + 5 - arm_offset, 10, 25, self.body_color)
        else:
            self._draw_rect(x - 22, y + 5 - arm_offset, 10, 25, self.body_color)
            self._draw_rect(x + 22, y + 5 + arm_offset, 10, 25, self.body_color)

        # Ноги
        self._draw_rect(x - 10, y - 15 - leg_offset, 10, 20, arcade.color.DARK_GRAY)
        self._draw_rect(x + 10, y - 15 + leg_offset, 10, 20, arcade.color.DARK_GRAY)

        if self.name:
            arcade.draw_text(self.name, x - 25, y - 35, arcade.color.BLACK, 10)

    def _draw_rect(self, cx, cy, width, height, color):
        left = cx - width // 2
        right = cx + width // 2
        bottom = cy - height // 2
        top = cy + height // 2
        for rx in range(left, right, 4):
            arcade.draw_line(rx, bottom, rx, top, color, 4)