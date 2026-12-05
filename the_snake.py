from random import choice, randint

import pygame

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
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()

# Настройки таймера для камня:
SPAWN_DELAY = 3000
LIFE_TIME = 5000


class GameObject:
    """
    Базовый класс для всех игровых объектов.
    Содержит начальную позицию и цвет объекта.
    """

    def __init__(self):
        """Инициализирует объект в центре игрового поля."""
        self.position = (GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.body_color = None

    def draw(self):
        """Отрисовывает объект на экране. Должен быть переопределен."""
        pass


class Stone(GameObject):
    """Класс камня, при столкновении змейка принимает исходное состояние."""

    def __init__(self):
        """Инициализирует камень, цвет, и таймеры."""
        super().__init__()
        self.body_color = STONE_COLOR
        self.active = False
        self.spawn_time = pygame.time.get_ticks()  # Время создания.
        self.spawn_delay = SPAWN_DELAY
        self.life_time = LIFE_TIME

    def randomize_position(self, snake_positions, apple_pos):
        """Устанавливает случайную позицию, избегая змейки и яблока."""
        self.position = (randint(0, GRID_WIDTH - 1),
                         randint(0, GRID_HEIGHT - 1))
        while self.position in snake_positions or self.position == apple_pos:
            self.position = (randint(0, GRID_WIDTH - 1),
                             randint(0, GRID_HEIGHT - 1))

    def update(self, snake, apple):
        """Управляет появлением, исчезновением и столкновением камня."""
        current_time = pygame.time.get_ticks()

        if not self.active:
            # Ждем задержку перед появлением.
            if current_time - self.spawn_time > self.spawn_delay:
                self.randomize_position(snake.positions, apple.position)
                self.active = True
                self.spawn_time = current_time

        else:
            # Камень активен. Проверяем, не истекло ли время жизни.
            if current_time - self.spawn_time > self.life_time:
                self.active = False
                self.spawn_time = current_time
            # Проверяем столкновение змейки с камнем.
            elif snake.get_head_position() == self.position:
                # Столкновение.
                snake.reset()
                self.active = False
                self.spawn_time = current_time
                return True  # True, если было столкновение.

        return False  # Столкновения не было.

    def draw(self):
        """Отрисовывает камня на игровом поле."""
        rect = pygame.Rect(
            (self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE),
            (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class BadFood(GameObject):
    """
    Класс плохой еды,
    при столкновении змейка уменьшается на один сегмент.
    """

    def __init__(self):
        """Инициализирует плохую еду."""
        super().__init__()
        self.body_color = BAD_FOOD_COLOR
        self.spawn_time = pygame.time.get_ticks()  # Время создания.
        self.spawn_delay = SPAWN_DELAY
        self.life_time = LIFE_TIME
        self.active = False

    def randomize_position(self, snake_positions, apple_pos):
        """Устанавливает случайную позицию, избегая змейки и яблока."""
        self.position = (randint(0, GRID_WIDTH - 1),
                         randint(0, GRID_HEIGHT - 1))
        while self.position in snake_positions or self.position == apple_pos:
            self.position = (randint(0, GRID_WIDTH - 1),
                             randint(0, GRID_HEIGHT - 1))

    def update(self, snake, apple):
        """Управляет появлением, исчезновением и столкновением плохой еды."""
        current_time = pygame.time.get_ticks()

        if not self.active:
            # Ждем задержку перед появлением.
            if current_time - self.spawn_time > self.spawn_delay:
                self.randomize_position(snake.positions, apple.position)
                self.active = True
                self.spawn_time = current_time

        else:
            # Еда активена. Проверяем, не истекло ли время жизни
            if current_time - self.spawn_time > self.life_time:
                self.active = False
                self.spawn_time = current_time
            # Проверяем столкновение змейки с едой.
            elif snake.get_head_position() == self.position:
                # Уменьшаем длину змейки, но не сбрасываем её полностью.
                if len(snake.positions) > 1:
                    snake.positions.pop()
                    snake.length -= 1
                self.active = False
                self.spawn_time = current_time
                return True  # True, если было столкновение.

        return False  # Столкновения не было.

    def draw(self):
        """Отрисовывает едe на игровом поле."""
        rect = pygame.Rect(
            (self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE),
            (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс яблока, которое собирает змейка."""

    def __init__(self):
        """Инициализирует яблоко с заданным цветом."""
        super().__init__()
        self.body_color = APPLE_COLOR

    def randomize_position(self):
        """Устанавливает случайную позицию."""
        self.position = (randint(0, GRID_WIDTH - 1),
                         randint(0, GRID_HEIGHT - 1))

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        rect = pygame.Rect(
            (self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE),
            (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс змейки, которой управляет игрок."""

    def __init__(self):
        """Инициализирует змейку начальными значениями и параметрами."""
        super().__init__()
        self.length = 1  # Длина змейки.
        self.positions = [self.position]  # Список сегментов.
        self.direction = RIGHT  # Текущее направление движения.
        self.next_direction = None  # Следующее направление.
        self.body_color = SNAKE_COLOR

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    # Движение змейки.
    def move(self):
        """
        Двигает змейку на одну клетку в текущем направлении.
        Если змейка выходит за границы поля, она появляется
        с противоположной стороны. Также обновляет хвост.
        """
        head_x, head_y = self.get_head_position()  # Текущие координаты головы.
        dx, dy = self.direction  # Смещение в клетках.

        # Новые логические координаты головы.
        new_head_x = (head_x + dx) % GRID_WIDTH
        new_head_y = (head_y + dy) % GRID_HEIGHT

        # Переводим логические координаты в пиксельные.
        new_position = (new_head_x, new_head_y)

        # Добавляем новую голову в начало списка.
        self.positions.insert(0, new_position)

        # Проверяем длину змейки и если надо удаляем хвост и сохраняем его.
        if len(self.positions) > self.length:
            self.positions.pop()

    # Метод обновления направления после нажатия на кнопку.
    def update_direction(self):
        """Применяет новое направление движения, выбранное пользователем."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def reset(self):
        """Сбрасывает змейку в начальное состояние после проигрыша."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, RIGHT, LEFT])
        self.next_direction = None

    def draw(self):
        """Отрисовывает все сегменты змейки и её голову."""
        for position in self.positions:
            rect = pygame.Rect(
                (position[0] * GRID_SIZE, position[1] * GRID_SIZE),
                (GRID_SIZE, GRID_SIZE)
            )
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш для управления змейкой."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Запускает игру 'Змейка' и содержит основной игровой цикл."""
    pygame.init()
    snake = Snake()
    apple = Apple()
    stone = Stone()
    bad_food = BadFood()
    apple.randomize_position()  # Сразу задаем яблоку случайную позицию.

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()  # Обновляем направление движения.
        snake.move()  # Двигаем змейку.

        # Проверяем столкновение с яблоком
        # Если голова змейки совпадает с позицией яблока:
        if snake.get_head_position() == apple.position:
            snake.length += 1  # Увеличиваем длину.
            apple.randomize_position()  # Перемещаем яблоко.
            while apple.position in snake.positions:
                apple.randomize_position()

        # Проверяем столкновение змейки с собой
        # Если голова пересекается с любым другим сегментом
        # тела (кроме первого):
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        if stone.update(snake, apple):
            screen.fill(BOARD_BACKGROUND_COLOR)

        if bad_food.update(snake, apple):
            pass

        # Отрисовка.
        screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw()
        apple.draw()
        if stone.active:
            stone.draw()
        if bad_food.active:
            bad_food.draw()

        pygame.display.update()


if __name__ == '__main__':
    main()
