# game.py
import arcade
import random
import math
from constants import *
from states import *
from characters import AnimatedCharacter
from furniture import draw_pixel_furniture
from kitchen import CuttingGame
from utils import draw_rect, draw_rect_outline, draw_point, draw_door, draw_vegetable


class MyGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.LIGHT_GRAY)

        self.game_state = STATE_CORRIDOR

        # Игрок
        self.player = AnimatedCharacter(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, arcade.color.BLUE, "")
        self.player.speed = PLAYER_SPEED

        # Мебель
        self.furniture_list = []

        # Мусор
        self.trash_list = []
        self.total_trash = 6
        self.collected_count = 0

        # Метла
        self.broom_x = SCREEN_WIDTH - 300
        self.broom_y = SCREEN_HEIGHT - 200
        self.has_broom = False

        # Комендант
        self.comendant = AnimatedCharacter(SCREEN_WIDTH - 150, SCREEN_HEIGHT // 2, arcade.color.ORANGE, "Комендант")

        # Состояния коменданта
        self.comendant_entering = False
        self.comendant_bringing_furniture = False
        self.comendant_leaving = False
        self.furniture_to_bring = []
        self.bring_furniture_index = 0
        self.waiting_for_furniture_placement = False
        self.bring_timer = 0
        self.current_bringing_furniture = None

        # Диалоги
        self.dialogue_index = 0
        self.show_dialogue = True
        self.dialogue_lines = [
            "Добро пожаловать в общежитие!",
            "Твоя комната №42, я провожу тебя.",
            "Нужно будет убрать мусор и расставить мебель.",
            "Сначала возьми метлу (нажми E рядом с метлой).",
            "Следуй за мной, комната уже близко."
        ]

        # Сосед
        self.neighbor = AnimatedCharacter(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, arcade.color.PURPLE, "Сосед Валера",
                                          is_neighbor=True)
        self.neighbor_visible = False
        self.neighbor_dialogue = ""
        self.show_neighbor_dialogue = False
        self.waiting_for_response = False
        self.current_critic_furniture = None
        self.dialogue_timer = 0
        self.ignored_furniture = []
        self.neighbor_walking_to_furniture = False
        self.neighbor_leaving = False

        # Таймер для возвращения соседа
        self.timer_active = False
        self.timer_seconds = 60

        # Диалог приглашения на кухню
        self.kitchen_invite_active = False

        # Флаг, что все комментарии закончены
        self.all_comments_done = False

        # Флаг, активна ли дверь на кухню
        self.kitchen_door_active = False

        # Кухня и холодильник
        self.collected_ingredients = 0
        self.total_ingredients = 5
        self.ingredients = [
            {"name": "Помидор", "color": arcade.color.RED, "active": True},
            {"name": "Огурец", "color": arcade.color.GREEN, "active": True},
            {"name": "Сыр", "color": arcade.color.YELLOW, "active": True},
            {"name": "Хлеб", "color": arcade.color.BROWN, "active": True},
            {"name": "Масло", "color": arcade.color.GOLD, "active": True},
        ]
        self.selected_ingredient = None
        self.vegetables_on_table = []
        self.vegetables_chopped = False

        # Мини-игра нарезки
        self.cutting_game = None
        self.mouse_pressed = False

        # Счётчик
        self.commented_furniture_types = set()
        self.all_furniture_types = {"Кровать", "Стол", "Шкаф", "Стул", "Тумба"}

        self.critics = {
            "Кровать": ["Эта кровать ужасно стоит!", "Кровать переставь нормально!", "Кто так кровать ставит?"],
            "Стол": ["Стол криво стоит!", "Это не место для стола!", "Стол убери отсюда!"],
            "Шкаф": ["Шкаф перегородил проход!", "Шкаф вообще не вписывается!", "Шкаф убери в угол!"],
            "Стул": ["Стул на проходе!", "Стул мешает!", "Стул убери!"],
            "Тумба": ["Тумба здесь лишняя!", "Тумбу убери!", "Тумба не на месте!"],
        }

        self.responses = [
            "Отстань, мне нравится!",
            "А ты кто такой, чтобы указывать?",
            "Ладно, переставлю...",
        ]

        self.room_visible = False
        self.room_cleaned = False
        self.furniture_move_counter = 0
        self.pending_furniture_for_dialogue = None
        self._mouse_x = 0
        self._mouse_y = 0

        print("ИГРА ЗАПУЩЕНА! Поговори с комендантом")

    def _draw_vegetable(self, x, y, type_name, color):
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

    def _draw_rect(self, cx, cy, width, height, color):
        left = int(cx - width // 2)
        right = int(cx + width // 2)
        bottom = int(cy - height // 2)
        top = int(cy + height // 2)
        for rx in range(left, right, 3):
            arcade.draw_line(rx, bottom, rx, top, color, 3)

    def _draw_rect_outline(self, cx, cy, width, height, color, border_width=2):
        left = int(cx - width // 2)
        right = int(cx + width // 2)
        bottom = int(cy - height // 2)
        top = int(cy + height // 2)
        arcade.draw_line(left, bottom, right, bottom, color, border_width)
        arcade.draw_line(left, top, right, top, color, border_width)
        arcade.draw_line(left, bottom, left, top, color, border_width)
        arcade.draw_line(right, bottom, right, top, color, border_width)

    def _draw_point(self, x, y, color):
        arcade.draw_point(x, y, color, 3)

    def _draw_door(self, x, y, width, height, is_active):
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

    def _draw_broom(self, x, y):
        """Рисует метлу на полу"""
        for i in range(25):
            arcade.draw_line(x - 2, y - 25 + i, x + 2, y - 25 + i, arcade.color.BROWN, 3)
        for i in range(-18, 19, 3):
            arcade.draw_line(x, y - 8, x + i, y + 10, arcade.color.SAND, 2)
        draw_rect(x, y - 15, 8, 12, arcade.color.DARK_BROWN)

    def _draw_player_with_broom(self):
        """Рисует игрока с метлой в руках"""
        x, y = int(self.player.x), int(self.player.y)

        leg_offset = 0
        arm_offset = 0
        if self.player.walking:
            leg_offset = int(abs(math.sin(self.player.walk_cycle)) * 6)
            arm_offset = int(abs(math.sin(self.player.walk_cycle + 1.5)) * 6)

        draw_rect(x, y, 30, 35, arcade.color.BLUE)
        draw_rect(x, y + 22, 24, 18, arcade.color.LIGHT_BROWN)
        draw_rect(x - 8, y + 26, 4, 4, arcade.color.WHITE)
        draw_rect(x + 8, y + 26, 4, 4, arcade.color.WHITE)
        draw_rect(x - 7, y + 26, 2, 2, arcade.color.BLACK)
        draw_rect(x + 9, y + 26, 2, 2, arcade.color.BLACK)

        draw_rect(x - 22, y + 5 + arm_offset, 10, 25, arcade.color.BLUE)

        broom_x = x + 28
        broom_y = y + 8 - arm_offset

        for i in range(25):
            arcade.draw_line(broom_x - 2, broom_y - 15 + i, broom_x + 2, broom_y - 15 + i, arcade.color.BROWN, 3)
        for i in range(-18, 19, 3):
            arcade.draw_line(broom_x, broom_y + 2, broom_x + i, broom_y + 20, arcade.color.SAND, 2)
        draw_rect(broom_x, broom_y - 5, 8, 12, arcade.color.DARK_BROWN)

        draw_rect(x + 22, y + 5 - arm_offset, 10, 25, arcade.color.BLUE)
        draw_rect(x - 10, y - 15 - leg_offset, 10, 20, arcade.color.DARK_BLUE)
        draw_rect(x + 10, y - 15 + leg_offset, 10, 20, arcade.color.DARK_BLUE)

    def _draw_crumpled_paper(self, x, y):
        for i in range(5):
            offset = random.randint(-3, 3)
            arcade.draw_line(x - 8, y - 5 + offset, x + 8, y + 5 + offset, arcade.color.LIGHT_GRAY, 2)
            arcade.draw_line(x - 5, y - 8 + offset, x + 5, y + 8 + offset, arcade.color.LIGHT_GRAY, 2)
        arcade.draw_circle_filled(x, y, 10, arcade.color.WHITE)

    def _draw_cobweb(self, x, y):
        arcade.draw_circle_filled(x, y, 3, arcade.color.GRAY)
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            end_x = x + math.cos(rad) * 18
            end_y = y + math.sin(rad) * 18
            arcade.draw_line(x, y, end_x, end_y, arcade.color.LIGHT_GRAY, 1)
        for r in [6, 12, 18]:
            for angle in range(0, 360, 30):
                rad = math.radians(angle)
                px = x + math.cos(rad) * r
                py = y + math.sin(rad) * r
                arcade.draw_point(px, py, arcade.color.LIGHT_GRAY, 2)

    def _draw_pixel_furniture(self, x, y, type_name, color, size):
        draw_pixel_furniture(x, y, type_name, color, size)

    def _create_trash(self):
        trash_positions = [
            (SCREEN_WIDTH - 450, 200, "paper"),
            (SCREEN_WIDTH - 350, 150, "cobweb"),
            (SCREEN_WIDTH - 250, 650, "paper"),
            (SCREEN_WIDTH - 400, 700, "cobweb"),
            (SCREEN_WIDTH - 150, 300, "paper"),
            (SCREEN_WIDTH - 200, 500, "cobweb"),
        ]

        for x, y, trash_type in trash_positions[:self.total_trash]:
            self.trash_list.append({"x": x, "y": y, "type": trash_type, "active": True})

    def check_trash_collection(self):
        if not self.has_broom:
            return

        for trash in self.trash_list:
            if trash["active"]:
                dist = math.sqrt((self.player.x - trash["x"]) ** 2 + (self.player.y - trash["y"]) ** 2)
                if dist < PLAYER_SIZE // 2 + TRASH_RADIUS:
                    trash["active"] = False
                    self.collected_count += 1
                    print(f"Мусор убран! Осталось: {self.total_trash - self.collected_count}")

    def finish_cleaning(self):
        self.room_cleaned = True
        self.game_state = STATE_FURNISHING

        self.comendant_entering = True
        self.comendant.x = -100
        self.comendant.y = SCREEN_HEIGHT // 2
        self.comendant.move_to(SCREEN_WIDTH - 150, SCREEN_HEIGHT // 2)

        self.furniture_to_bring = [
            {"type": "Кровать", "color": arcade.color.BROWN, "size": FURNITURE_SIZE,
             "target_x": SCREEN_WIDTH - 500, "target_y": 200},
            {"type": "Стол", "color": arcade.color.SAND, "size": FURNITURE_SIZE,
             "target_x": SCREEN_WIDTH - 350, "target_y": 300},
            {"type": "Шкаф", "color": arcade.color.DARK_BROWN, "size": FURNITURE_SIZE,
             "target_x": SCREEN_WIDTH - 500, "target_y": 450},
            {"type": "Стул", "color": arcade.color.BEIGE, "size": FURNITURE_SIZE,
             "target_x": SCREEN_WIDTH - 200, "target_y": 200},
            {"type": "Тумба", "color": arcade.color.ASH_GREY, "size": FURNITURE_SIZE,
             "target_x": SCREEN_WIDTH - 200, "target_y": 450},
        ]

        self.bring_furniture_index = 0
        self.waiting_for_furniture_placement = False
        self.current_bringing_furniture = None

        print("Комната убрана! Комендант заходит с мебелью...")

    def start_bringing_furniture(self):
        if self.bring_furniture_index < len(self.furniture_to_bring):
            furniture = self.furniture_to_bring[self.bring_furniture_index]

            self.current_bringing_furniture = {
                "x": self.comendant.x,
                "y": self.comendant.y,
                "type": furniture["type"],
                "color": furniture["color"],
                "size": furniture["size"]
            }

            self.waiting_for_furniture_placement = True
            self.bring_timer = 60
            print(f"Комендант отдаёт {furniture['type']}...")

    def update_comendant_actions(self):
        if self.comendant_entering and self.comendant.target_x is None:
            self.comendant_entering = False
            self.comendant_bringing_furniture = True
            self.start_bringing_furniture()
            print("Комендант пришёл! Начинает отдавать мебель...")

        if self.comendant_bringing_furniture and self.waiting_for_furniture_placement:
            if hasattr(self, 'bring_timer'):
                self.bring_timer -= 1

                furniture = self.furniture_to_bring[self.bring_furniture_index]
                target_x = furniture["target_x"]
                target_y = furniture["target_y"]

                if self.bring_timer > 30:
                    self.current_bringing_furniture["x"] = self.comendant.x + (60 - self.bring_timer) * 5
                    self.current_bringing_furniture["y"] = self.comendant.y
                elif self.bring_timer > 0:
                    self.current_bringing_furniture["x"] += (target_x - self.current_bringing_furniture["x"]) * 0.1
                    self.current_bringing_furniture["y"] += (target_y - self.current_bringing_furniture["y"]) * 0.1
                else:
                    self.furniture_list.append({
                        "x": target_x, "y": target_y,
                        "type": furniture["type"],
                        "color": furniture["color"],
                        "size": FURNITURE_SIZE
                    })

                    self.bring_furniture_index += 1
                    self.waiting_for_furniture_placement = False
                    self.current_bringing_furniture = None

                    if self.bring_furniture_index < len(self.furniture_to_bring):
                        self.start_bringing_furniture()
                    else:
                        self.comendant_bringing_furniture = False
                        self.comendant_leaving = True
                        self.comendant.move_to(SCREEN_WIDTH + 100, self.comendant.y)
                        print("Комендант уходит вправо...")

        if self.comendant_leaving and self.comendant.target_x is None:
            self.comendant_leaving = False
            self.start_neighbor_entrance()

    def start_neighbor_entrance(self):
        self.neighbor_visible = True
        self.neighbor.x = -100
        self.neighbor.y = SCREEN_HEIGHT // 2
        self.neighbor.move_to(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        print("Сосед заходит...")

    def start_neighbor_go_to_kitchen(self):
        self.neighbor.move_to(SCREEN_WIDTH - 80, SCREEN_HEIGHT // 2)
        self.show_neighbor_dialogue = False
        print("Сосед пошёл к двери на кухню...")
        self.game_state = STATE_WAITING_FOR_PLAYER_AT_KITCHEN

    def check_player_at_kitchen_door(self):
        if self.kitchen_door_active:
            door_x = SCREEN_WIDTH - 80
            if abs(self.player.x - door_x) < 60 and abs(self.player.y - SCREEN_HEIGHT // 2) < 80:
                self.game_state = STATE_KITCHEN
                self.player.x = 100
                self.player.y = SCREEN_HEIGHT // 2
                self.player.change_x = 0
                self.player.change_y = 0
                self.player.walking = False
                self.player.face_direction = 1
                self.neighbor.x = SCREEN_WIDTH - 200
                self.neighbor.y = SCREEN_HEIGHT // 2
                self.neighbor.face_direction = -1
                print("Игрок зашёл на кухню! Теперь нужно приготовить ужин!")
                return True
        return False

    def start_cutting_game(self):
        if self.vegetables_on_table and not self.vegetables_chopped:
            self.cutting_game = CuttingGame(self.vegetables_on_table.copy(), self.on_cutting_complete)
            self.game_state = STATE_CUTTING

    def on_cutting_complete(self):
        self.vegetables_chopped = True
        self.cutting_game = None
        self.game_state = STATE_KITCHEN
        print("Все овощи порезаны! Ужин готов!")
        self.neighbor_dialogue = "Сосед: 'Отлично! Ужин готов! Ты отлично справился!'"
        self.show_neighbor_dialogue = True
        self.dialogue_timer = 180

    def show_kitchen_invite(self):
        self.kitchen_invite_active = True
        self.waiting_for_response = True
        self.game_state = STATE_DIALOGUE
        self.show_neighbor_dialogue = True
        self.neighbor_dialogue = "Сосед: 'Знаешь, я погорячился! У тебя отличный вкус! Пойдём на кухню, приготовим ужин?'"
        print("Сосед приглашает на кухню...")

    def check_furniture_collision(self):
        for furniture in self.furniture_list:
            if furniture in self.ignored_furniture:
                continue

            dist = math.sqrt((self.player.x - furniture["x"]) ** 2 + (self.player.y - furniture["y"]) ** 2)

            if dist < PLAYER_SIZE // 2 + furniture["size"] // 2:
                dx = self.player.x - furniture["x"]
                dy = self.player.y - furniture["y"]

                if abs(dx) > abs(dy):
                    direction = (1 if dx > 0 else -1, 0)
                else:
                    direction = (0, 1 if dy > 0 else -1)

                moving_toward = False
                if direction[0] > 0 and self.player.change_x > 0:
                    moving_toward = True
                elif direction[0] < 0 and self.player.change_x < 0:
                    moving_toward = True
                elif direction[1] > 0 and self.player.change_y > 0:
                    moving_toward = True
                elif direction[1] < 0 and self.player.change_y < 0:
                    moving_toward = True

                if moving_toward:
                    furniture["x"] += direction[0] * 3
                    furniture["y"] += direction[1] * 3
                    furniture["x"] = max(40 + furniture["size"] // 2,
                                         min(furniture["x"], SCREEN_WIDTH - 40 - furniture["size"] // 2))
                    furniture["y"] = max(40 + furniture["size"] // 2,
                                         min(furniture["y"], SCREEN_HEIGHT - 40 - furniture["size"] // 2))

                    self.furniture_move_counter += 1

                    if (not self.all_comments_done and
                            self.neighbor_visible and
                            not self.waiting_for_response and
                            not self.neighbor_walking_to_furniture and
                            furniture["type"] not in self.commented_furniture_types):

                        if self.neighbor.target_x is None:
                            self.start_neighbor_move_to_furniture(furniture)

    def start_neighbor_move_to_furniture(self, furniture):
        self.neighbor_walking_to_furniture = True
        self.pending_furniture_for_dialogue = furniture
        self.neighbor.move_to(furniture["x"] + 40, furniture["y"])

    def update_neighbor_movement(self):
        if self.neighbor_walking_to_furniture and self.neighbor.target_x is None:
            self.neighbor_walking_to_furniture = False
            if self.pending_furniture_for_dialogue:
                self.show_neighbor_dialogue_with_response(self.pending_furniture_for_dialogue)
                self.pending_furniture_for_dialogue = None

        if (self.neighbor_leaving and
                self.neighbor.target_x is None and
                self.neighbor_visible):
            self.neighbor.move_to(SCREEN_WIDTH + 100, self.neighbor.y)
        elif (self.neighbor_leaving and
              self.neighbor.target_x is not None and
              self.neighbor.x > SCREEN_WIDTH):
            self.neighbor_visible = False
            self.neighbor_leaving = False
            self.all_comments_done = True
            self.kitchen_door_active = True
            self.timer_active = True
            self.timer_seconds = 60
            print("Все комментарии закончены! Дверь на кухню открыта! Таймер запущен: 60 секунд...")

        if (self.all_comments_done and
                self.neighbor_visible and
                self.neighbor.target_x is None and
                not self.neighbor_leaving and
                not self.neighbor_walking_to_furniture and
                not self.kitchen_invite_active and
                not self.waiting_for_response):
            self.show_kitchen_invite()

    def check_timer_for_neighbor_return(self):
        if (self.all_comments_done and
                not self.neighbor_visible and
                self.timer_active and
                self.timer_seconds <= 0 and
                not self.neighbor_leaving and
                not self.kitchen_invite_active):
            self.neighbor_visible = True
            self.neighbor.x = -100
            self.neighbor.y = SCREEN_HEIGHT // 2
            self.neighbor.move_to(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            self.timer_active = False
            print("Сосед возвращается с предложением...")

    def show_neighbor_dialogue_with_response(self, furniture):
        if furniture["type"] in self.critics:
            comment = random.choice(self.critics[furniture["type"]])
        else:
            comment = "Что ты делаешь? Переставь нормально!"

        self.neighbor_dialogue = comment
        self.show_neighbor_dialogue = True
        self.waiting_for_response = True
        self.current_critic_furniture = furniture
        self.game_state = STATE_DIALOGUE
        print(f"Сосед: {comment}")

    def handle_neighbor_response(self, response_index):
        self.waiting_for_response = False

        if self.kitchen_invite_active:
            if response_index == 0:
                self.start_neighbor_go_to_kitchen()
            else:
                self.kitchen_invite_active = False
                self.show_neighbor_dialogue = False
                self.neighbor_dialogue = "Сосед: 'Ладно, подумай ещё. Я на кухне, если надумаешь!'"
                self.show_neighbor_dialogue = True
                self.dialogue_timer = 90
                self.neighbor.move_to(SCREEN_WIDTH + 100, self.neighbor.y)
                self.neighbor_leaving = True
                self.timer_active = True
                self.timer_seconds = 60
                self.all_comments_done = True
                self.kitchen_door_active = True
                print("Сосед ушёл, но дверь на кухню открыта! Таймер запущен: 60 секунд...")
        else:
            if response_index == 0:
                self.neighbor_dialogue = "Сосед обиделся: 'Ну и ладно! Делай что хочешь с этой мебелью!'"
                if self.current_critic_furniture:
                    self.commented_furniture_types.add(self.current_critic_furniture["type"])
                    if self.current_critic_furniture not in self.ignored_furniture:
                        self.ignored_furniture.append(self.current_critic_furniture)
                    print(f"Мебель '{self.current_critic_furniture['type']}' больше не трогаем!")
            elif response_index == 1:
                self.neighbor_dialogue = "Сосед разозлился и переставил мебель!"
                if self.current_critic_furniture:
                    self.current_critic_furniture["x"] = random.randint(100, SCREEN_WIDTH - 100)
                    self.current_critic_furniture["y"] = random.randint(100, SCREEN_HEIGHT - 100)
                    self.commented_furniture_types.add(self.current_critic_furniture["type"])
            elif response_index == 2:
                self.neighbor_dialogue = "Сосед: 'Вот так-то лучше!'"
                if self.current_critic_furniture:
                    if self.current_critic_furniture["type"] == "Кровать":
                        self.current_critic_furniture["x"], self.current_critic_furniture["y"] = 200, 200
                    elif self.current_critic_furniture["type"] == "Шкаф":
                        self.current_critic_furniture["x"], self.current_critic_furniture["y"] = SCREEN_WIDTH - 200, 200
                    elif self.current_critic_furniture["type"] == "Стол":
                        self.current_critic_furniture["x"], self.current_critic_furniture["y"] = SCREEN_WIDTH // 2, 300
                    else:
                        self.current_critic_furniture["x"], self.current_critic_furniture["y"] = 300, 500
                    self.commented_furniture_types.add(self.current_critic_furniture["type"])

            self.dialogue_timer = 60

            if self.commented_furniture_types == self.all_furniture_types:
                self.neighbor_dialogue = "Сосед: 'Ну, я пошёл, подумаю над твоим дизайном...'"
                self.dialogue_timer = 90
                self.neighbor_leaving = True
                self.kitchen_door_active = True

    def apply_boundaries(self):
        if self.game_state == STATE_CORRIDOR:
            min_x, max_x = PLAYER_SIZE // 2, SCREEN_WIDTH - PLAYER_SIZE // 2
            min_y, max_y = 150 + PLAYER_SIZE // 2, SCREEN_HEIGHT - 150 - PLAYER_SIZE // 2
            self.player.x = max(min_x, min(self.player.x, max_x))
            self.player.y = max(min_y, min(self.player.y, max_y))
        elif self.game_state in [STATE_CLEANING, STATE_FURNISHING, STATE_DIALOGUE, STATE_WAITING_FOR_PLAYER_AT_KITCHEN,
                                 STATE_KITCHEN]:
            min_x, max_x = 40 + PLAYER_SIZE // 2, SCREEN_WIDTH - 40 - PLAYER_SIZE // 2
            min_y, max_y = 40 + PLAYER_SIZE // 2, SCREEN_HEIGHT - 40 - PLAYER_SIZE // 2
            self.player.x = max(min_x, min(self.player.x, max_x))
            self.player.y = max(min_y, min(self.player.y, max_y))

    def on_draw(self):
        self.clear()

        if self.game_state == STATE_CUTTING and self.cutting_game:
            self.cutting_game.draw()
        else:
            if self.game_state == STATE_CORRIDOR:
                self._draw_corridor()
            elif self.game_state == STATE_CLEANING:
                self._draw_cleaning()
            elif self.game_state in [STATE_FURNISHING, STATE_DIALOGUE, STATE_WAITING_FOR_PLAYER_AT_KITCHEN]:
                self._draw_furnishing()
            elif self.game_state == STATE_KITCHEN:
                self._draw_kitchen()
            elif self.game_state == STATE_FRIDGE:
                self._draw_fridge()

    def _draw_kitchen(self):
        for x in range(40, SCREEN_WIDTH - 40, 50):
            arcade.draw_line(x, 40, x, SCREEN_HEIGHT - 40, arcade.color.GRAY, 1)
        for y in range(40, SCREEN_HEIGHT - 40, 50):
            arcade.draw_line(40, y, SCREEN_WIDTH - 40, y, arcade.color.GRAY, 1)

        arcade.draw_line(40, 40, SCREEN_WIDTH - 40, 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(40, SCREEN_HEIGHT - 40, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(40, 40, 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(SCREEN_WIDTH - 40, 40, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)

        draw_door(80, SCREEN_HEIGHT // 2, 60, 120, False)

        # Плита
        draw_rect(200, 200, 100, 100, arcade.color.DARK_GRAY)
        draw_rect_outline(200, 200, 100, 100, arcade.color.WHITE, 2)
        arcade.draw_text("ПЛИТА", 170, 160, arcade.color.WHITE, 14)
        for dx, dy in [(-25, 25), (25, 25), (-25, -25), (25, -25)]:
            draw_rect(200 + dx, 200 + dy, 20, 20, arcade.color.RED)
            for i in range(2):
                arcade.draw_line(200 + dx - 8, 200 + dy + i * 8, 200 + dx + 8, 200 + dy + i * 8, arcade.color.BLACK, 2)

        # Стол
        draw_rect(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 200, 100, arcade.color.BROWN)
        draw_rect_outline(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 200, 100, arcade.color.WHITE, 2)
        arcade.draw_text("СТОЛ", SCREEN_WIDTH // 2 - 20, SCREEN_HEIGHT // 2 - 5, arcade.color.WHITE, 14)

        # Разделочная доска на столе
        board_x = SCREEN_WIDTH // 2
        board_y = SCREEN_HEIGHT // 2 + 30
        draw_rect(board_x, board_y, 100, 60, arcade.color.WOOD_BROWN)
        draw_rect_outline(board_x, board_y, 100, 60, arcade.color.GOLD, 2)

        # Овощи на столе
        if self.vegetables_on_table and not self.vegetables_chopped:
            for i, veg in enumerate(self.vegetables_on_table):
                offset_x = -40 + i * 20
                self._draw_vegetable(board_x + offset_x, board_y + 10, veg["name"], veg["color"])

            dist_to_table = math.sqrt(
                (self.player.x - SCREEN_WIDTH // 2) ** 2 + (self.player.y - SCREEN_HEIGHT // 2) ** 2)
            if dist_to_table < 100:
                arcade.draw_text("Нажми E, чтобы начать нарезку овощей!",
                                 SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, arcade.color.GREEN, 16, anchor_x="center")
        elif self.vegetables_chopped:
            arcade.draw_text("✓ Овощи порезаны! Ужин готов!",
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50,
                             arcade.color.GREEN, 18, anchor_x="center")

        # Холодильник
        draw_rect(SCREEN_WIDTH - 200, 200, 80, 120, arcade.color.LIGHT_BLUE)
        draw_rect_outline(SCREEN_WIDTH - 200, 200, 80, 120, arcade.color.WHITE, 2)
        arcade.draw_text("ХОЛОДИЛЬНИК", SCREEN_WIDTH - 240, 150, arcade.color.WHITE, 10)

        arcade.draw_text(f"Ингредиенты в холодильнике: {self.collected_ingredients}/{self.total_ingredients}",
                         10, SCREEN_HEIGHT - 30, arcade.color.WHITE, 18)

        dist_to_fridge = math.sqrt((self.player.x - (SCREEN_WIDTH - 200)) ** 2 + (self.player.y - 200) ** 2)
        if dist_to_fridge < 100:
            arcade.draw_text("Нажми E, чтобы открыть холодильник",
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, arcade.color.GREEN, 16, anchor_x="center")

        self.player.draw()
        self.neighbor.draw()

        arcade.draw_text("КУХНЯ", SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40,
                         arcade.color.WHITE, 24, anchor_x="center")

    def _draw_fridge(self):
        for x in range(0, SCREEN_WIDTH, 10):
            arcade.draw_line(x, 0, x, SCREEN_HEIGHT, (0, 0, 0, 200), 10)

        fridge_width = 600
        fridge_height = 500
        fridge_x = SCREEN_WIDTH // 2
        fridge_y = SCREEN_HEIGHT // 2

        left = fridge_x - fridge_width // 2
        right = fridge_x + fridge_width // 2
        bottom = fridge_y - fridge_height // 2
        top = fridge_y + fridge_height // 2
        arcade.draw_line(left, bottom, right, bottom, arcade.color.WHITE, 5)
        arcade.draw_line(left, top, right, top, arcade.color.WHITE, 5)
        arcade.draw_line(left, bottom, left, top, arcade.color.WHITE, 5)
        arcade.draw_line(right, bottom, right, top, arcade.color.WHITE, 5)

        shelf_y = fridge_y + 150
        arcade.draw_line(fridge_x - fridge_width // 2 + 20, shelf_y,
                         fridge_x + fridge_width // 2 - 20, shelf_y, arcade.color.WHITE, 3)
        shelf_y = fridge_y
        arcade.draw_line(fridge_x - fridge_width // 2 + 20, shelf_y,
                         fridge_x + fridge_width // 2 - 20, shelf_y, arcade.color.WHITE, 3)
        shelf_y = fridge_y - 150
        arcade.draw_line(fridge_x - fridge_width // 2 + 20, shelf_y,
                         fridge_x + fridge_width // 2 - 20, shelf_y, arcade.color.WHITE, 3)

        arcade.draw_text("ХОЛОДИЛЬНИК", fridge_x, fridge_y + 220,
                         arcade.color.WHITE, 24, anchor_x="center")

        for i, ing in enumerate(self.ingredients):
            if ing["active"]:
                row = i // 2
                col = i % 2
                item_x = fridge_x - 150 + col * 300
                item_y = fridge_y + 100 - row * 150

                self._draw_vegetable(item_x, item_y, ing["name"], ing["color"])

                mx, my = self._mouse_x, self._mouse_y
                if abs(mx - item_x) < 30 and abs(my - item_y) < 30:
                    draw_rect_outline(item_x, item_y, 30, 30, arcade.color.YELLOW, 3)
                    self.selected_ingredient = ing

        arcade.draw_text("Кликни на продукт, чтобы взять его",
                         fridge_x, fridge_y - 230, arcade.color.WHITE, 14, anchor_x="center")
        arcade.draw_text("Нажми ESC, чтобы закрыть холодильник",
                         fridge_x, fridge_y - 260, arcade.color.LIGHT_GRAY, 12, anchor_x="center")
        arcade.draw_text("Когда соберёшь всё, нажми ПРОБЕЛ, чтобы выложить на стол!",
                         fridge_x, fridge_y - 290, arcade.color.YELLOW, 14, anchor_x="center")

        arcade.draw_text(f"Собрано: {self.collected_ingredients}/{self.total_ingredients}",
                         fridge_x, fridge_y - 320, arcade.color.YELLOW, 16, anchor_x="center")

    def _draw_corridor(self):
        arcade.draw_line(0, 150, SCREEN_WIDTH, 150, arcade.color.GRAY, 5)
        arcade.draw_line(0, SCREEN_HEIGHT - 150, SCREEN_WIDTH, SCREEN_HEIGHT - 150, arcade.color.GRAY, 5)

        for i in range(0, SCREEN_WIDTH, 100):
            arcade.draw_line(i, 150, i + 50, SCREEN_HEIGHT - 150, arcade.color.GRAY, 1)

        draw_rect(SCREEN_WIDTH - 80, SCREEN_HEIGHT // 2, 40, 60, arcade.color.DARK_BROWN)
        arcade.draw_text("КОМНАТА", SCREEN_WIDTH - 150, SCREEN_HEIGHT // 2 + 50, arcade.color.BLACK, 14)

        if self.room_visible:
            arcade.draw_text(">>> ИДИ К ДВЕРИ >>>", SCREEN_WIDTH - 250, SCREEN_HEIGHT // 2 - 50, arcade.color.GREEN, 16)

        self.comendant.draw()
        self.player.draw()

        draw_rect(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, 800, 80, arcade.color.WHITE)
        draw_rect_outline(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, 800, 80, arcade.color.BLACK, 2)

        if self.show_dialogue and self.dialogue_index < len(self.dialogue_lines):
            arcade.draw_text(self.dialogue_lines[self.dialogue_index], SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100,
                             arcade.color.BLACK, 16, anchor_x="center")
            arcade.draw_text("Нажми ПРОБЕЛ", SCREEN_WIDTH // 2, SCREEN_HEIGHT - 130,
                             arcade.color.DARK_GRAY, 12, anchor_x="center")

        arcade.draw_text("Подойди к коменданту и нажми ПРОБЕЛ", 10, SCREEN_HEIGHT - 30, arcade.color.BLACK, 14)

    def _draw_cleaning(self):
        for x in range(40, SCREEN_WIDTH - 40, 50):
            arcade.draw_line(x, 40, x, SCREEN_HEIGHT - 40, arcade.color.GRAY, 1)
        for y in range(40, SCREEN_HEIGHT - 40, 50):
            arcade.draw_line(40, y, SCREEN_WIDTH - 40, y, arcade.color.GRAY, 1)

        arcade.draw_line(40, 40, SCREEN_WIDTH - 40, 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(40, SCREEN_HEIGHT - 40, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(40, 40, 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(SCREEN_WIDTH - 40, 40, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)

        if not self.has_broom:
            self._draw_broom(self.broom_x, self.broom_y)

        for trash in self.trash_list:
            if trash["active"]:
                if trash["type"] == "paper":
                    self._draw_crumpled_paper(trash["x"], trash["y"])
                else:
                    self._draw_cobweb(trash["x"], trash["y"])

        if self.has_broom:
            self._draw_player_with_broom()
        else:
            self.player.draw()

        dist_to_broom = math.sqrt((self.player.x - self.broom_x) ** 2 + (self.player.y - self.broom_y) ** 2)
        if dist_to_broom < 60 and not self.has_broom:
            arcade.draw_text("Нажми E, чтобы взять метлу",
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, arcade.color.GREEN, 16, anchor_x="center")

        if self.has_broom:
            remaining = sum(1 for t in self.trash_list if t["active"])
            arcade.draw_text(f"Мусор осталось: {remaining}/{self.total_trash}", 10, SCREEN_HEIGHT - 30,
                             arcade.color.BLACK, 18)
            arcade.draw_text("Подойди к мусору и нажми E, чтобы убрать", 10, 10, arcade.color.DARK_GRAY, 14)
        else:
            arcade.draw_text("Возьми метлу, чтобы убрать мусор", 10, 10, arcade.color.DARK_GRAY, 14)

        draw_door(SCREEN_WIDTH - 80, SCREEN_HEIGHT // 2, 60, 120, False)

    def _draw_furnishing(self):
        for x in range(40, SCREEN_WIDTH - 40, 50):
            arcade.draw_line(x, 40, x, SCREEN_HEIGHT - 40, arcade.color.GRAY, 1)
        for y in range(40, SCREEN_HEIGHT - 40, 50):
            arcade.draw_line(40, y, SCREEN_WIDTH - 40, y, arcade.color.GRAY, 1)

        arcade.draw_line(40, 40, SCREEN_WIDTH - 40, 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(40, SCREEN_HEIGHT - 40, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(40, 40, 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)
        arcade.draw_line(SCREEN_WIDTH - 40, 40, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40, arcade.color.DARK_GRAY, 5)

        draw_door(SCREEN_WIDTH - 80, SCREEN_HEIGHT // 2, 60, 120, self.kitchen_door_active)

        if self.current_bringing_furniture:
            self.comendant.draw()
            f = self.current_bringing_furniture
            self._draw_pixel_furniture(f["x"], f["y"], f["type"], f["color"], f["size"])
        elif self.comendant_entering or self.comendant_bringing_furniture or self.comendant_leaving:
            self.comendant.draw()

        for furniture in self.furniture_list:
            self._draw_pixel_furniture(furniture["x"], furniture["y"], furniture["type"], furniture["color"],
                                       furniture["size"])

        if self.neighbor_visible:
            self.neighbor.draw()

        self.player.draw()

        if self.kitchen_door_active and self.game_state != STATE_WAITING_FOR_PLAYER_AT_KITCHEN:
            dist_to_door = abs(self.player.x - (SCREEN_WIDTH - 80))
            if dist_to_door < 100:
                arcade.draw_text("Дверь на кухню открыта! Подойди к двери",
                                 SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80,
                                 arcade.color.GREEN, 18, anchor_x="center")

        if self.game_state == STATE_WAITING_FOR_PLAYER_AT_KITCHEN:
            arcade.draw_text("Иди к двери на кухню (направо)!",
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80,
                             arcade.color.GREEN, 20, anchor_x="center")
            arcade.draw_text("Сосед уже ждёт тебя там!",
                             SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120,
                             arcade.color.ORANGE, 16, anchor_x="center")

        if self.show_neighbor_dialogue and not self.kitchen_invite_active:
            draw_rect(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120, 900, 100, arcade.color.WHITE)
            draw_rect_outline(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120, 900, 100, arcade.color.BLACK, 2)
            arcade.draw_text(self.neighbor_dialogue, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 110,
                             arcade.color.BLACK, 18, anchor_x="center")

            if self.waiting_for_response:
                y_start = SCREEN_HEIGHT - 170
                for i, response in enumerate(self.responses):
                    draw_rect(SCREEN_WIDTH // 2, y_start - i * 35, 700, 30, arcade.color.LIGHT_GRAY)
                    draw_rect_outline(SCREEN_WIDTH // 2, y_start - i * 35, 700, 30, arcade.color.BLACK, 1)
                    arcade.draw_text(f"{i + 1}. {response}", SCREEN_WIDTH // 2, y_start - i * 35,
                                     arcade.color.BLACK, 14, anchor_x="center")
                arcade.draw_text("Нажми 1, 2 или 3 для ответа", SCREEN_WIDTH // 2, SCREEN_HEIGHT - 290,
                                 arcade.color.DARK_GRAY, 12, anchor_x="center")

        if self.kitchen_invite_active and self.show_neighbor_dialogue:
            draw_rect(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120, 900, 100, arcade.color.WHITE)
            draw_rect_outline(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120, 900, 100, arcade.color.BLACK, 2)
            arcade.draw_text(self.neighbor_dialogue, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 110,
                             arcade.color.BLACK, 18, anchor_x="center")

            y_start = SCREEN_HEIGHT - 170
            draw_rect(SCREEN_WIDTH // 2, y_start, 700, 30, arcade.color.LIGHT_GRAY)
            draw_rect_outline(SCREEN_WIDTH // 2, y_start, 700, 30, arcade.color.BLACK, 1)
            arcade.draw_text("1. Да, пойдём!", SCREEN_WIDTH // 2, y_start,
                             arcade.color.BLACK, 14, anchor_x="center")

            draw_rect(SCREEN_WIDTH // 2, y_start - 35, 700, 30, arcade.color.LIGHT_GRAY)
            draw_rect_outline(SCREEN_WIDTH // 2, y_start - 35, 700, 30, arcade.color.BLACK, 1)
            arcade.draw_text("2. Нет, давай ещё подумаем...", SCREEN_WIDTH // 2, y_start - 35,
                             arcade.color.BLACK, 14, anchor_x="center")

            arcade.draw_text("Нажми 1 или 2 для ответа", SCREEN_WIDTH // 2, SCREEN_HEIGHT - 260,
                             arcade.color.DARK_GRAY, 12, anchor_x="center")

        if self.timer_active and not self.kitchen_invite_active:
            minutes = int(self.timer_seconds // 60)
            seconds = int(self.timer_seconds % 60)
            arcade.draw_text(f"Сосед вернётся через: {minutes:02d}:{seconds:02d}",
                             10, SCREEN_HEIGHT - 60, arcade.color.RED, 16)

        arcade.draw_text("Подойди к мебели и толкай её!", 10, SCREEN_HEIGHT - 30, arcade.color.BLACK, 14)
        arcade.draw_text("Расставь мебель по своему вкусу!", 10, 10, arcade.color.DARK_GRAY, 16)

    def on_update(self, delta_time):
        self.player.update()
        self.apply_boundaries()

        self.comendant.update()
        if self.neighbor_visible:
            self.neighbor.update()
            if self.game_state != STATE_WAITING_FOR_PLAYER_AT_KITCHEN:
                self.update_neighbor_movement()

        if self.game_state == STATE_CUTTING and self.cutting_game:
            self.cutting_game.update(self._mouse_x, self._mouse_y, self.mouse_pressed)

        self.update_comendant_actions()

        if self.timer_active and not self.waiting_for_response and self.game_state not in [STATE_FRIDGE, STATE_CUTTING]:
            self.timer_seconds -= delta_time
            if self.timer_seconds < 0:
                self.timer_seconds = 0

        self.check_timer_for_neighbor_return()

        if self.dialogue_timer > 0:
            self.dialogue_timer -= 1
            if self.dialogue_timer <= 0:
                self.show_neighbor_dialogue = False
                self.waiting_for_response = False
                if self.game_state == STATE_DIALOGUE:
                    self.game_state = STATE_FURNISHING
                print("Диалог закрыт, можно продолжать")

        if self.game_state == STATE_WAITING_FOR_PLAYER_AT_KITCHEN:
            self.check_player_at_kitchen_door()

        if self.game_state == STATE_CORRIDOR:
            if self.room_visible and self.player.x > SCREEN_WIDTH - 150:
                self.game_state = STATE_CLEANING
                self.player.x = SCREEN_WIDTH // 2
                self.player.y = SCREEN_HEIGHT // 2
                self._create_trash()
                self.room_visible = False
                print("Вход в комнату! Начинаем уборку")

        elif self.game_state == STATE_CLEANING:
            remaining = sum(1 for t in self.trash_list if t["active"])
            if remaining == 0 and not self.room_cleaned:
                self.finish_cleaning()

        elif self.game_state == STATE_FURNISHING and not self.waiting_for_response:
            self.check_furniture_collision()

    def on_key_press(self, key, modifiers):
        if not self.waiting_for_response and self.game_state not in [STATE_FRIDGE, STATE_DIALOGUE, STATE_CUTTING]:
            if key == arcade.key.UP or key == arcade.key.W:
                self.player.change_y = 1
            elif key == arcade.key.DOWN or key == arcade.key.S:
                self.player.change_y = -1
            elif key == arcade.key.LEFT or key == arcade.key.A:
                self.player.change_x = -1
            elif key == arcade.key.RIGHT or key == arcade.key.D:
                self.player.change_x = 1

        if self.game_state == STATE_CLEANING and key == arcade.key.E:
            if not self.has_broom:
                dist_to_broom = math.sqrt((self.player.x - self.broom_x) ** 2 + (self.player.y - self.broom_y) ** 2)
                if dist_to_broom < 60:
                    self.has_broom = True
                    print("Метла взята! Теперь можно убирать мусор")
            else:
                self.check_trash_collection()

        if self.game_state == STATE_KITCHEN and key == arcade.key.E:
            dist_to_fridge = math.sqrt((self.player.x - (SCREEN_WIDTH - 200)) ** 2 + (self.player.y - 200) ** 2)
            if dist_to_fridge < 100:
                self.game_state = STATE_FRIDGE
                self.selected_ingredient = None
                print("Холодильник открыт!")

            dist_to_table = math.sqrt(
                (self.player.x - SCREEN_WIDTH // 2) ** 2 + (self.player.y - SCREEN_HEIGHT // 2) ** 2)
            if dist_to_table < 100 and self.vegetables_on_table and not self.vegetables_chopped:
                self.start_cutting_game()
                print("Начинаем нарезку овощей!")

        if self.game_state == STATE_KITCHEN and key == arcade.key.SPACE and self.cutting_game is None:
            if not self.vegetables_on_table and self.collected_ingredients >= self.total_ingredients:
                self.vegetables_on_table = [ing.copy() for ing in self.ingredients if not ing["active"]]
                for veg in self.vegetables_on_table:
                    veg["active"] = False
                self.collected_ingredients = 0
                print("Овощи выложены на стол! Подойди к столу и нажми E, чтобы начать нарезку!")

        if self.game_state == STATE_FRIDGE and key == arcade.key.ESCAPE:
            self.game_state = STATE_KITCHEN
            print("Холодильник закрыт!")

        if self.kitchen_invite_active and self.waiting_for_response:
            if key == arcade.key.KEY_1:
                self.handle_neighbor_response(0)
            elif key == arcade.key.KEY_2:
                self.handle_neighbor_response(1)

        if self.waiting_for_response and not self.kitchen_invite_active:
            if key == arcade.key.KEY_1:
                self.handle_neighbor_response(0)
            elif key == arcade.key.KEY_2:
                self.handle_neighbor_response(1)
            elif key == arcade.key.KEY_3:
                self.handle_neighbor_response(2)

        if key == arcade.key.SPACE and self.game_state == STATE_CORRIDOR and self.show_dialogue:
            self.dialogue_index += 1
            if self.dialogue_index >= len(self.dialogue_lines):
                self.show_dialogue = False
                self.room_visible = True
                print("Диалог закончен! Иди к двери комнаты (направо)")

    def on_key_release(self, key, modifiers):
        if key == arcade.key.UP or key == arcade.key.W:
            self.player.change_y = 0
        elif key == arcade.key.DOWN or key == arcade.key.S:
            self.player.change_y = 0
        elif key == arcade.key.LEFT or key == arcade.key.A:
            self.player.change_x = 0
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.player.change_x = 0

    def on_mouse_motion(self, x, y, dx, dy):
        self._mouse_x = x
        self._mouse_y = y

    def on_mouse_press(self, x, y, button, modifiers):
        if self.game_state == STATE_FRIDGE and self.selected_ingredient and self.selected_ingredient["active"]:
            self.selected_ingredient["active"] = False
            self.collected_ingredients += 1
            print(
                f"Взял {self.selected_ingredient['name']}! Осталось: {self.total_ingredients - self.collected_ingredients}")
            self.selected_ingredient = None

            if self.collected_ingredients >= self.total_ingredients:
                print("Все ингредиенты собраны! Нажми ПРОБЕЛ, чтобы выложить их на стол!")

        if self.game_state == STATE_CUTTING:
            self.mouse_pressed = True

    def on_mouse_release(self, x, y, button, modifiers):
        if self.game_state == STATE_CUTTING:
            self.mouse_pressed = False