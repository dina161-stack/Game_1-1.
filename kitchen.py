import arcade
from constants import SCREEN_WIDTH, SCREEN_HEIGHT
from utils import draw_rect, draw_rect_outline, draw_vegetable


class CuttingGame:
    """Мини-игра для нарезки овощей"""

    def __init__(self, vegetables, on_complete_callback):
        self.vegetables = vegetables
        self.current_index = 0
        self.on_complete = on_complete_callback
        self.knife_x = 0
        self.knife_y = 0
        self.cutting = False
        self.cut_progress = 0
        self.game_active = True

    def update(self, mouse_x, mouse_y, mouse_pressed):
        if not self.game_active:
            return

        self.knife_x = mouse_x
        self.knife_y = mouse_y

        if mouse_pressed and not self.cutting:
            self.cutting = True
            self.cut_progress = 0
        elif not mouse_pressed and self.cutting:
            self.cutting = False
            if self.cut_progress > 50:
                self.current_index += 1
                if self.current_index >= len(self.vegetables):
                    self.game_active = False
                    if self.on_complete:
                        self.on_complete()
            self.cut_progress = 0

        if self.cutting:
            self.cut_progress += 5
            if self.cut_progress > 100:
                self.cut_progress = 100

    def draw(self):
        if not self.game_active or self.current_index >= len(self.vegetables):
            return

        vegetable = self.vegetables[self.current_index]

        # Затемнение фона
        for x in range(0, SCREEN_WIDTH, 10):
            arcade.draw_line(x, 0, x, SCREEN_HEIGHT, (0, 0, 0, 200), 10)

        # Разделочная доска
        board_x = SCREEN_WIDTH // 2
        board_y = SCREEN_HEIGHT // 2
        board_width = 400
        board_height = 300

        # Рисуем доску линиями
        for i in range(board_width):
            arcade.draw_line(board_x - board_width // 2 + i, board_y - board_height // 2,
                             board_x - board_width // 2 + i, board_y + board_height // 2,
                             arcade.color.WOOD_BROWN, 2)

        # Рамка доски
        left = board_x - board_width // 2
        right = board_x + board_width // 2
        bottom = board_y - board_height // 2
        top = board_y + board_height // 2
        arcade.draw_line(left, bottom, right, bottom, arcade.color.GOLD, 3)
        arcade.draw_line(left, top, right, top, arcade.color.GOLD, 3)
        arcade.draw_line(left, bottom, left, top, arcade.color.GOLD, 3)
        arcade.draw_line(right, bottom, right, top, arcade.color.GOLD, 3)

        # Овощ на доске
        self._draw_vegetable_on_board(board_x, board_y, vegetable)

        # Нож
        knife_x = self.knife_x
        knife_y = self.knife_y

        # Лезвие ножа
        arcade.draw_line(knife_x, knife_y, knife_x + 30, knife_y, arcade.color.GRAY, 4)
        arcade.draw_line(knife_x + 30, knife_y, knife_x + 35, knife_y - 8, arcade.color.GRAY, 3)
        arcade.draw_line(knife_x + 30, knife_y, knife_x + 35, knife_y + 8, arcade.color.GRAY, 3)
        # Ручка ножа
        arcade.draw_line(knife_x - 20, knife_y, knife_x, knife_y, arcade.color.DARK_BROWN, 6)

        # Прогресс нарезки
        if self.cutting:
            progress_width = int(self.cut_progress * 3)
            bar_x = board_x
            bar_y = board_y - 100
            bar_width = 300
            bar_height = 20

            # Рамка прогресс-бара
            arcade.draw_line(bar_x - bar_width // 2, bar_y - bar_height // 2,
                             bar_x + bar_width // 2, bar_y - bar_height // 2, arcade.color.WHITE, 2)
            arcade.draw_line(bar_x - bar_width // 2, bar_y + bar_height // 2,
                             bar_x + bar_width // 2, bar_y + bar_height // 2, arcade.color.WHITE, 2)
            arcade.draw_line(bar_x - bar_width // 2, bar_y - bar_height // 2,
                             bar_x - bar_width // 2, bar_y + bar_height // 2, arcade.color.WHITE, 2)
            arcade.draw_line(bar_x + bar_width // 2, bar_y - bar_height // 2,
                             bar_x + bar_width // 2, bar_y + bar_height // 2, arcade.color.WHITE, 2)

            # Заливка прогресса
            fill_width = min(progress_width, bar_width)
            for i in range(fill_width):
                arcade.draw_line(bar_x - bar_width // 2 + i, bar_y - bar_height // 2,
                                 bar_x - bar_width // 2 + i, bar_y + bar_height // 2,
                                 arcade.color.GREEN, 2)

            arcade.draw_text(f"Режем: {self.cut_progress}%", board_x, board_y - 120,
                             arcade.color.WHITE, 14, anchor_x="center")

        # Инструкция
        arcade.draw_text("Нажми и удерживай ЛКМ, чтобы резать овощ!",
                         SCREEN_WIDTH // 2, 50,
                         arcade.color.YELLOW, 16, anchor_x="center")
        arcade.draw_text(f"Овощ {self.current_index + 1} из {len(self.vegetables)}",
                         SCREEN_WIDTH // 2, 80,
                         arcade.color.WHITE, 14, anchor_x="center")

    def _draw_vegetable_on_board(self, x, y, vegetable):
        """Рисует овощ на разделочной доске"""
        name = vegetable["name"]
        color = vegetable["color"]

        if name == "Помидор":
            for i in range(-20, 21, 3):
                arcade.draw_line(x + i, y - 15, x + i, y + 15, color, 4)
            arcade.draw_line(x, y + 17, x, y + 25, arcade.color.GREEN, 4)
            arcade.draw_line(x, y + 25, x - 8, y + 30, arcade.color.GREEN, 3)
            arcade.draw_line(x, y + 25, x + 8, y + 30, arcade.color.GREEN, 3)

        elif name == "Огурец":
            for i in range(-10, 11, 3):
                arcade.draw_line(x - 18, y + i, x + 18, y + i, color, 4)

        elif name == "Сыр":
            points = [(x - 18, y - 12), (x + 18, y - 12), (x, y + 18)]
            for i in range(len(points)):
                arcade.draw_line(points[i][0], points[i][1],
                                 points[(i + 1) % 3][0], points[(i + 1) % 3][1], color, 4)

        elif name == "Хлеб":
            for i in range(-18, 19, 3):
                arcade.draw_line(x + i, y - 12, x + i, y + 12, color, 4)

        elif name == "Масло":
            for i in range(-15, 16, 3):
                arcade.draw_line(x - 15, y + i, x + 15, y + i, color, 4)