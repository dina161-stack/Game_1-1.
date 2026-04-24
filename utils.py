import arcade
import random
import math


def draw_rect(cx, cy, width, height, color):
    """Рисует закрашенный прямоугольник пиксельными линиями"""
    left = int(cx - width // 2)
    right = int(cx + width // 2)
    bottom = int(cy - height // 2)
    top = int(cy + height // 2)
    for rx in range(left, right, 3):
        arcade.draw_line(rx, bottom, rx, top, color, 3)


def draw_rect_outline(cx, cy, width, height, color, border_width=2):
    """Рисует рамку прямоугольника"""
    left = int(cx - width // 2)
    right = int(cx + width // 2)
    bottom = int(cy - height // 2)
    top = int(cy + height // 2)
    arcade.draw_line(left, bottom, right, bottom, color, border_width)
    arcade.draw_line(left, top, right, top, color, border_width)
    arcade.draw_line(left, bottom, left, top, color, border_width)
    arcade.draw_line(right, bottom, right, top, color, border_width)


def draw_point(x, y, color):
    """Рисует точку"""
    arcade.draw_point(x, y, color, 3)


def draw_door(x, y, width, height, is_active):
    """Рисует дверь"""
    door_x = x
    door_y = y
    door_width = width
    door_height = height

    for dx in range(door_x - door_width // 2, door_x + door_width // 2, 2):
        arcade.draw_line(dx, door_y - door_height // 2, dx, door_y + door_height // 2, arcade.color.DARK_BROWN, 2)

    left = door_x - door_width // 2
    right = door_x + door_width // 2
    bottom = door_y - door_height // 2
    top = door_y + door_height // 2
    arcade.draw_line(left, bottom, right, bottom, arcade.color.GOLD, 3)
    arcade.draw_line(left, top, right, top, arcade.color.GOLD, 3)
    arcade.draw_line(left, bottom, left, top, arcade.color.GOLD, 3)
    arcade.draw_line(right, bottom, right, top, arcade.color.GOLD, 3)

    arcade.draw_circle_filled(door_x + door_width // 2 - 10, door_y, 5, arcade.color.GOLD)
    arcade.draw_text("КУХНЯ", door_x - 25, door_y - 10, arcade.color.WHITE, 12)

    if is_active:
        for i in range(2):
            glow_width = door_width + i * 10
            glow_height = door_height + i * 10
            left_glow = door_x - glow_width // 2
            right_glow = door_x + glow_width // 2
            bottom_glow = door_y - glow_height // 2
            top_glow = door_y + glow_height // 2
            arcade.draw_line(left_glow, bottom_glow, right_glow, bottom_glow, arcade.color.GREEN, 1)
            arcade.draw_line(left_glow, top_glow, right_glow, top_glow, arcade.color.GREEN, 1)
            arcade.draw_line(left_glow, bottom_glow, left_glow, top_glow, arcade.color.GREEN, 1)
            arcade.draw_line(right_glow, bottom_glow, right_glow, top_glow, arcade.color.GREEN, 1)


def draw_vegetable(x, y, type_name, color):
    """Рисует пиксельные овощи"""
    if type_name == "Помидор":
        for i in range(-15, 16, 3):
            arcade.draw_line(x + i, y - 10, x + i, y + 10, color, 3)
        arcade.draw_line(x, y + 12, x, y + 18, arcade.color.GREEN, 3)
        arcade.draw_line(x, y + 18, x - 5, y + 22, arcade.color.GREEN, 2)
        arcade.draw_line(x, y + 18, x + 5, y + 22, arcade.color.GREEN, 2)
        draw_rect(x - 5, y + 2, 4, 4, arcade.color.LIGHT_GRAY)

    elif type_name == "Огурец":
        for i in range(-8, 9, 2):
            arcade.draw_line(x - 12, y + i, x + 12, y + i, color, 3)
        draw_point(x - 8, y - 2, arcade.color.DARK_GREEN)
        draw_point(x + 5, y + 3, arcade.color.DARK_GREEN)
        draw_point(x, y - 5, arcade.color.DARK_GREEN)

    elif type_name == "Сыр":
        points = [(x - 12, y - 8), (x + 12, y - 8), (x, y + 12)]
        for i in range(len(points)):
            arcade.draw_line(points[i][0], points[i][1],
                             points[(i + 1) % 3][0], points[(i + 1) % 3][1], color, 3)
        arcade.draw_circle_filled(x - 3, y - 2, 3, arcade.color.GOLD)
        arcade.draw_circle_filled(x + 5, y + 2, 2, arcade.color.GOLD)

    elif type_name == "Хлеб":
        for i in range(-12, 13, 3):
            arcade.draw_line(x + i, y - 8, x + i, y + 8, color, 3)
        arcade.draw_line(x - 12, y - 8, x + 12, y - 8, arcade.color.GOLD, 3)
        arcade.draw_line(x - 12, y + 8, x + 12, y + 8, arcade.color.GOLD, 3)

    elif type_name == "Масло":
        for i in range(-10, 11, 3):
            arcade.draw_line(x - 10, y + i, x + 10, y + i, color, 3)
        draw_rect_outline(x, y, 24, 24, arcade.color.GOLD, 2)