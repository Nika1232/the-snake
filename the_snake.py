"""Программа для запуска Змейки с управлением от клавиатуры."""

from random import choice

import pygame

# Константы
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
BAD_APPLE_COLOR = (137, 81, 41)
ROCK_COLOR = (128, 128, 128)
SNAKE_COLOR = (0, 255, 0)

# Скорость
SPEED = 5

# Глобальные переменные для экрана и часов
clock = pygame.time.Clock()
screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self, screen_width=SCREEN_WIDTH, screen_height=SCREEN_HEIGHT):
        """Инициализирует игровой объект и рассчитывает его стартовую позицию.

        Args:
            screen_width (int, optional): Ширина экрана игры.
                По умолчанию SCREEN_WIDTH.
            screen_height (int, optional): Высота экрана игры.
                По умолчанию SCREEN_HEIGHT.
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.grid_size = GRID_SIZE
        self.center_x = (screen_width // 2) // self.grid_size * self.grid_size
        self.center_y = (screen_height // 2) // self.grid_size * self.grid_size
        self.position = (self.center_x, self.center_y)
        self.body_color = None

    def randomize_position(self, occupied_positions=None):
        """Случайная позиция, исключая центр и занятые клетки."""
        # Пустой список для всех подходящих позиций
        available_positions = []

        # Проходим по всей сетке
        for x in range(GRID_WIDTH):
            for y in range(GRID_HEIGHT):
                # Вычисляем координаты клетки
                pos = (x * self.grid_size, y * self.grid_size)

                if pos != (self.center_x, self.center_y):
                    if (
                        occupied_positions is None
                        or pos not in occupied_positions
                    ):
                        available_positions.append(pos)

        # Выбираем cлучайную позицию из списка доступных
        if available_positions:
            self.position = choice(available_positions)

    def draw(self, screen):
        """Методы отрисовки объекта определена в дочернем классе."""
        pass


class Snake(GameObject):
    """Инициализирует змейку и её начальное состояние."""

    def __init__(self, screen_width=SCREEN_WIDTH, screen_height=SCREEN_HEIGHT):
        """Инициализирует змейку, настраивает ее цвет и сбрасывает позицию.

        Принимает размеры экрана и передает их в конструктор базового класса.
        """
        super().__init__(screen_width, screen_height)
        self.reset()
        self.body_color = SNAKE_COLOR
        self.last = None

    def reset(self):
        """Сброс змейки в начальное состояние."""
        self.positions = [(self.center_x, self.center_y)]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Возвращает текущие координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Применяет накопленное направление движения."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self, grow=False):
        """Логика движения змейки."""
        self.update_direction()
        head_x, head_y = self.positions[0]
        dx, dy = self.direction

        # Расчет новой головы с учетом "зацикливания" границ
        new_head_x = (head_x + dx * self.grid_size) % self.screen_width
        new_head_y = (head_y + dy * self.grid_size) % self.screen_height
        new_head = (new_head_x, new_head_y)

        self.positions.insert(0, new_head)

        if not grow:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self, screen):
        """Отрисовка сегментов змейки."""
        for pos in self.positions:
            rect = pygame.Rect(pos[0], pos[1], self.grid_size, self.grid_size)
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        if self.last:
            last_rect = pygame.Rect(
                self.last[0], self.last[1], self.grid_size, self.grid_size)
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


class Apple(GameObject):
    """Рандомно размещает яблоко, съел = +1 блок."""

    def __init__(self, occupied_positions=None):
        """Инициализирует яблоко, задает цвет и выбирает случайную позицию.

        Args:
            occupied_positions (list/set, optional): Список позиций, которые
                заняты другими объектами (например, змейкой).
        """
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied_positions)

    def draw(self, screen):
        """Отрисовывает яблоко на игровом экране.

        Args:
            screen (pygame.Surface): Поверхность, на которой рисуется объект.
        """
        rect = pygame.Rect(
            self.position[0], self.position[1], GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class BadApple(GameObject):
    """Рандомно размещает плохое яблоко, съел = -1 блок."""

    def __init__(self, occupied_positions=None):
        """Инициализирует плохое яблоко, задает цвет и случайную позицию.

        Args:
            occupied_positions (list/set, optional): Список занятых клеток,
                где нельзя спавнить объект.
        """
        super().__init__()
        self.body_color = BAD_APPLE_COLOR
        self.randomize_position(occupied_positions)

    def draw(self, screen):
        """Отрисовывает плохое яблоко на игровом экране.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        rect = pygame.Rect(
            self.position[0], self.position[1], GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Rock(GameObject):
    """Рандомно размещает камень, столкнулся = конец игры."""

    def __init__(self, occupied_positions=None):
        """Инициализирует камень, задает его цвет и случайную позицию.

        Args:
            occupied_positions (list/set, optional): Список занятых клеток,
                где нельзя спавнить объект.
        """
        super().__init__()
        self.body_color = ROCK_COLOR
        self.randomize_position(occupied_positions)

    def draw(self, screen):
        """Отрисовывает камень на игровом экране.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        rect = pygame.Rect(
            self.position[0], self.position[1], GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


def handle_keys(snake):
    """Функция со всеми доступными вводами."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            # Записываем намерение игрока в next_direction
            if (
                (event.key == pygame.K_UP or event.key == pygame.K_w)
                    and snake.direction != DOWN):
                snake.next_direction = UP
            elif (
                (event.key == pygame.K_DOWN or event.key == pygame.K_s)
                    and snake.direction != UP):
                snake.next_direction = DOWN
            elif (
                (event.key == pygame.K_LEFT or event.key == pygame.K_a)
                    and snake.direction != RIGHT):
                snake.next_direction = LEFT
            elif (
                (event.key == pygame.K_RIGHT or event.key == pygame.K_d)
                    and snake.direction != LEFT):
                snake.next_direction = RIGHT
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit


def main():
    """Основной цикл игры."""
    global screen  # Обновляем глобальный объект screen, не пересоздавая clock
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Змейка')

    # Создаем экземпляры классов.
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)
    bad_apple = BadApple(occupied_positions=snake.positions)
    rock = Rock(occupied_positions=[
                apple.position, bad_apple.position, snake.positions[0]])

    while True:
        clock.tick(SPEED)
        handle_keys(snake)

        # Берем направление, которое змейка применит следующим шагом.
        if snake.next_direction:
            dx, dy = snake.next_direction
        else:
            dx, dy = snake.direction

        head_x, head_y = snake.positions[0]
        next_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        )

        # Проверка столкновений
        if next_head == rock.position or next_head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            bad_apple.randomize_position(snake.positions)
            rock.randomize_position(snake.positions)
            continue

        elif next_head == apple.position:
            snake.move(grow=True)
            apple.randomize_position(snake.positions)

        elif next_head == bad_apple.position:
            snake.move(grow=False)
            if len(snake.positions) > 1:
                snake.positions.pop()  # Уменьшаем длину
            bad_apple.randomize_position(snake.positions)

        else:
            snake.move(grow=False)

        # Отрисовка
        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw(screen)
        bad_apple.draw(screen)
        rock.draw(screen)
        snake.draw(screen)
        pygame.display.update()


if __name__ == '__main__':
    main()
