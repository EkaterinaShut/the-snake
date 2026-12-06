"""Модуль the_snake.py: игра 'Змейка' на pygame.

Содержит классы игровых объектов (змейка, яблоко, камень, плохая еда),
обработку управления с клавиатуры, обработку столкновений
и основной игровой цикл.
"""

from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (0, 255, 255)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (255, 195, 203)

# Цвет камня
STONE_COLOR = (128, 128, 128)

# Цвет плохой еды
BAD_FOOD_COLOR = (106, 90, 205)

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()

# Настройки таймера для камня и плохой еды:
SPAWN_DELAY = 3000
LIFE_TIME = 5000


class GameObject:
    """Базовый класс для всех игровых объектов.

    Содержит позицию и цвет объекта, а также общие методы:
    отрисовку одной ячейки и выбор случайной свободной позиции.
    """

    def __init__(self, body_color=None):
        """Инициализирует объект в центре игрового поля."""
        self.position = (GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.body_color = body_color

    def draw(self):
        """Отрисовывает объект на экране. Должен быть переопределен."""
        raise NotImplementedError(
            f'Метод draw() должен быть переопределен в {type(self).__name__}'
        )

    def randomize_position(self, occupied_positions):
        """Устанавливает случайную позицию среди свободных клеток.

        occupied_positions - набор занятых клеток, где объект
        появляться не должен.
        """
        while True:
            self.position = (randint(0, GRID_WIDTH - 1),
                             randint(0, GRID_HEIGHT - 1))
            if self.position not in occupied_positions:
                break

    def _draw_cell(self, position=None, color=None):
        """Отрисовывает одну ячейку с границей.

        Если позиция или цвет не переданы, берутся свои.
        """
        position = position or self.position
        color = color or self.body_color
        x, y = position
        rect = pg.Rect((x * GRID_SIZE, y * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class TimedObject(GameObject):
    """Объект, который появляется и исчезает по таймеру.

    Общая основа для камня и плохой еды.
    """

    def __init__(self, body_color=None):
        """Инициализирует объект и его таймеры."""
        super().__init__(body_color)
        self.active = False
        self.spawn_time = pg.time.get_ticks()  # Время создания.
        self.spawn_delay = SPAWN_DELAY
        self.life_time = LIFE_TIME

    def update(self, occupied_positions):
        """Управляет появлением и исчезновением объекта по времени."""
        current_time = pg.time.get_ticks()

        if not self.active:
            # Ждем задержку перед появлением.
            if current_time - self.spawn_time > self.spawn_delay:
                self.randomize_position(occupied_positions)
                self.active = True
                self.spawn_time = current_time
        elif current_time - self.spawn_time > self.life_time:
            # Объект активен, но время его жизни истекло.
            self.deactivate()

    def deactivate(self):
        """Убирает объект с поля и запускает таймер до нового появления."""
        self.active = False
        self.spawn_time = pg.time.get_ticks()

    def draw(self):
        """Отрисовывает объект на игровом поле."""
        self._draw_cell()


class Stone(TimedObject):
    """Класс камня, при столкновении змейка принимает исходное состояние."""

    def __init__(self, body_color=STONE_COLOR):
        """Инициализирует камень."""
        super().__init__(body_color)


class BadFood(TimedObject):
    """Класс плохой еды, при столкновении змейка уменьшается."""

    def __init__(self, body_color=BAD_FOOD_COLOR):
        """Инициализирует плохую еду."""
        super().__init__(body_color)


class Apple(GameObject):
    """Класс яблока, которое собирает змейка."""

    def __init__(self, occupied_positions=(), body_color=APPLE_COLOR):
        """Инициализирует яблоко и сразу выбирает ему свободную позицию."""
        super().__init__(body_color)
        self.randomize_position(occupied_positions)

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        self._draw_cell()


class Snake(GameObject):
    """Класс змейки, которой управляет игрок."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Инициализирует змейку начальными значениями и параметрами."""
        super().__init__(body_color)
        self.reset()

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def move(self):
        """Двигает змейку на одну клетку в текущем направлении.

        Если змейка выходит за границы поля, она появляется
        с противоположной стороны. Также обновляет хвост.
        """
        head_x, head_y = self.get_head_position()  # Координаты головы.
        dx, dy = self.direction  # Смещение в клетках.

        # Новая голова с учетом перехода через границы поля.
        new_position = ((head_x + dx) % GRID_WIDTH,
                        (head_y + dy) % GRID_HEIGHT)

        # Добавляем новую голову в начало списка.
        self.positions.insert(0, new_position)

        # Если змейка стала длиннее, чем должна быть, удаляем хвост.
        if len(self.positions) > self.length:
            self.positions.pop()

    def update_direction(self, next_direction=None):
        """Применяет новое направление движения, если оно задано."""
        if next_direction:
            self.direction = next_direction

    def grow(self):
        """Увеличивает змейку на один сегмент."""
        self.length += 1

    def shrink(self):
        """Уменьшает змейку на один сегмент, но не меньше одного."""
        if len(self.positions) > 1:
            self.positions.pop()
            self.length -= 1

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, RIGHT, LEFT])

    def draw(self):
        """Отрисовывает все сегменты змейки."""
        for position in self.positions:
            self._draw_cell(position)


def handle_keys(current_direction):
    """Обрабатывает нажатия клавиш и возвращает новое направление.

    Если направление не менялось, возвращает None.
    """
    next_direction = None
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and current_direction != DOWN:
                next_direction = UP
            elif event.key == pg.K_DOWN and current_direction != UP:
                next_direction = DOWN
            elif event.key == pg.K_LEFT and current_direction != RIGHT:
                next_direction = LEFT
            elif event.key == pg.K_RIGHT and current_direction != LEFT:
                next_direction = RIGHT
    return next_direction


def handle_collisions(snake, apple, stone, bad_food):
    """Обрабатывает последствия столкновений змейки с объектами."""
    need_new_apple = False

    # Змейка съела яблоко.
    if snake.get_head_position() == apple.position:
        snake.grow()
        need_new_apple = True

    # Змейка врезалась в себя.
    if snake.get_head_position() in snake.positions[1:]:
        snake.reset()
        need_new_apple = True

    # Змейка врезалась в камень.
    if stone.active and snake.get_head_position() == stone.position:
        snake.reset()
        stone.deactivate()
        need_new_apple = True

    # Змейка съела плохую еду.
    if bad_food.active and snake.get_head_position() == bad_food.position:
        snake.shrink()
        bad_food.deactivate()

    # Яблоко переносим один раз, с учетом итогового положения змейки.
    if need_new_apple:
        apple.randomize_position(snake.positions)


def main():
    """Запускает игру 'Змейка' и содержит основной игровой цикл."""
    pg.init()
    snake = Snake()
    apple = Apple(snake.positions)
    stone = Stone()
    bad_food = BadFood()

    while True:
        clock.tick(SPEED)

        snake.update_direction(handle_keys(snake.direction))
        snake.move()

        # Камень и плохая еда не должны появляться на змейке и яблоке.
        occupied_positions = set(snake.positions) | {apple.position}
        stone.update(occupied_positions)
        bad_food.update(occupied_positions)

        handle_collisions(snake, apple, stone, bad_food)

        # Отрисовка.
        screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw()
        apple.draw()
        if stone.active:
            stone.draw()
        if bad_food.active:
            bad_food.draw()

        pg.display.update()


if __name__ == '__main__':
    main()
