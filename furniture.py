from utils import draw_rect, draw_rect_outline
import arcade


def draw_pixel_furniture(x, y, type_name, color, size):
    """Рисует детализированную пиксельную мебель"""
    x, y = int(x), int(y)

    if type_name == "Кровать":
        draw_rect(x, y, size, size - 10, color)
        draw_rect(x, y + 5, size - 8, size - 20, arcade.color.LIGHT_BROWN)
        draw_rect(x - 12, y + 8, 20, 15, arcade.color.WHITE)
        for i in range(-8, 9, 4):
            draw_rect(x + i, y - 5, 10, 12, arcade.color.BLUE)
        draw_rect(x - 18, y - 18, 8, 15, color)
        draw_rect(x + 18, y - 18, 8, 15, color)

    elif type_name == "Стол":
        draw_rect(x, y + 5, size + 10, 12, color)
        draw_rect(x - 15, y - 12, 10, 25, color)
        draw_rect(x + 15, y - 12, 10, 25, color)
        for i in range(-20, 21, 5):
            draw_rect(x + i, y + 1, 5, 5, arcade.color.RED)

    elif type_name == "Шкаф":
        draw_rect(x, y, size, size - 5, color)
        draw_rect(x - 12, y + 5, 18, size - 15, arcade.color.LIGHT_BROWN)
        draw_rect(x + 12, y + 5, 18, size - 15, arcade.color.LIGHT_BROWN)
        draw_rect(x - 12, y - 5, 6, 4, arcade.color.GOLD)
        draw_rect(x + 12, y - 5, 6, 4, arcade.color.GOLD)
        draw_rect(x - 15, y - 20, 8, 12, color)
        draw_rect(x + 15, y - 20, 8, 12, color)

    elif type_name == "Стул":
        draw_rect(x, y + 5, size - 10, 10, color)
        for i in range(-12, 13, 4):
            draw_rect(x + i, y + 15, 4, 18, color)
        draw_rect(x - 12, y - 10, 8, 20, color)
        draw_rect(x + 12, y - 10, 8, 20, color)

    elif type_name == "Тумба":
        draw_rect(x, y, size - 5, size - 10, color)
        draw_rect(x, y + 5, size - 15, 15, arcade.color.LIGHT_GRAY)
        draw_rect(x, y + 5, 12, 4, arcade.color.GOLD)
        draw_rect(x - 12, y - 15, 6, 10, color)
        draw_rect(x + 12, y - 15, 6, 10, color)

    arcade.draw_text(type_name, x - 20, y - 35, arcade.color.BLACK, 10, anchor_x="center")