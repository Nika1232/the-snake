"""Программа для запуска Змейки с управлением от клавиатуры."""

from random import choice

import pygame

# Константы:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
BAD_APPLE_COLOR = (137, 81, 41)
ROCK_COLOR = (128, 128, 128)
SNAKE_COLOR = (0, 255, 0)

# Скорость:
SPEED = 5

# Глобальные переменные для экрана и часов (требование pytest):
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

    def randomize_position(self, occupied_positions):
        """Случайная позиция, исключая центр и занятые клетки."""
        # Пустой список для всех подходящих позиций
        available_positions = []

        # Проходим по всей сетке
        for col_index in range(GRID_WIDTH):
            for row_index in range(GRID_HEIGHT):
                # Вычисляем координаты клетки
                pos = (col_index * self.grid_size, row_index * self.grid_size)

                if pos != (self.center_x, self.center_y):
                    if (
                        occupied_positions is None
                        or pos not in occupied_positions
                    ):
                        available_positions.append(pos)

        # Выбираем cлучайную позицию из списка доступных
        if available_positions:
            self.position = choice(available_positions)

    def draw_cell(self, screen, position, color=None, border=True):
        """Отрисовывает одну клетку объекта с рамкой."""
        col_position, row_position = position
        rect = pygame.Rect(
            col_position, row_position, self.grid_size, self.grid_size
        )
        if color is None:
            color = self.body_color
        pygame.draw.rect(screen, color, rect)
        if border:
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self, screen):
        """Отрисовка объекта. Должен быть переопределён в дочерних классах."""
        raise NotImplementedError(
            'Метод draw должен быть переопределён в дочернем классе'
        )


class Snake(GameObject):
    """Инициализирует змейку и её начальное состояние."""

    def __init__(self, screen_width=SCREEN_WIDTH, screen_height=SCREEN_HEIGHT):
        """Инициализирует змейку, настраивает ее цвет и сбрасывает позицию.

        Принимает размеры экрана и передает их в конструктор базового класса.
        """
        super().__init__(screen_width, screen_height)
        self.reset()
        self.body_color = SNAKE_COLOR

    def reset(self):
        """Сброс змейки в начальное состояние."""
        self.positions = [(self.center_x, self.center_y)]
        self.direction = choice([RIGHT, UP, DOWN, LEFT])
        self.next_direction = None
        self.removed_tail = []   # список позиций, которые нужно затереть

    def get_head_position(self):
        """Возвращает текущие координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Применяет накопленное направление движения."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        # Расчет новой головы с учетом "зацикливания" границ
        new_head_x = (head_x + dx * self.grid_size) % self.screen_width
        new_head_y = (head_y + dy * self.grid_size) % self.screen_height
        new_head = (new_head_x, new_head_y)

        self.positions.insert(0, new_head)
        if len(self.positions) > 1:
            self.removed_tail.append(self.positions.pop())

    def grow(self):
        """Добавляет сегмент в хвост (эффект обычного яблока)."""
        if self.removed_tail:
            # Возвращаем последний удалённый хвост
            self.positions.append(self.removed_tail.pop())
        else:
            # Если удалённых нет, дублируем последний сегмент
            if self.positions:
                self.positions.append(self.positions[-1])

    def shrink(self):
        """Удаляет один сегмент с хвоста (эффект плохого яблока)."""
        if len(self.positions) > 1:
            self.removed_tail.append(self.positions.pop())

    def draw(self, screen):
        """Отрисовка сегментов змейки и затирание удалённых хвостов."""
        for pos in self.positions:
            self.draw_cell(screen, pos)
        # Затираем все клетки, которые были удалены в этом кадре
        for tail_pos in self.removed_tail:
            self.draw_cell(
                screen, tail_pos,
                color=BOARD_BACKGROUND_COLOR, border=False
            )
        self.removed_tail.clear()


class Food(GameObject):
    """Базовый класс для съедобных объектов (яблок и плохих яблок)."""

    def __init__(self, body_color, occupied_positions=None):
        """Инициализирует еду, задаёт цвет и выбирает случайную позицию.

        Args:
            body_color (tuple): Цвет объекта.
            occupied_positions (list/set, optional): Список позиций, которые
                заняты другими объектами (например, змейкой).
        """
        super().__init__()
        self.body_color = body_color
        self.previous_position = None
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions):
        """Перед сменой позиции запоминает старую для последующей затирки."""
        self.previous_position = self.position
        super().randomize_position(occupied_positions)

    def draw(self, screen):
        """Отрисовывает объект еды, затирая старую позицию."""
        if self.previous_position is not None:
            self.draw_cell(
                screen, self.previous_position,
                color=BOARD_BACKGROUND_COLOR, border=False
            )
            self.previous_position = None
        self.draw_cell(screen, self.position)


class Apple(Food):
    """Рандомно размещает яблоко: съел = +1 блок."""

    def __init__(self, occupied_positions=None):
        """Инициализирует яблоко, задает цвет и выбирает случайную позицию.

        Args:
            occupied_positions (list/set, optional): Список позиций, которые
                заняты другими объектами (например, змейкой).
        """
        super().__init__(
            body_color=APPLE_COLOR, occupied_positions=occupied_positions)


class BadApple(Food):
    """Плохое яблоко: съел — -1 блок."""

    def __init__(self, occupied_positions=None):
        """Инициализирует плохое яблоко, задает цвет и случайную позицию.

        Args:
            occupied_positions (list/set, optional): Список занятых клеток,
                где нельзя спавнить объект.
        """
        super().__init__(
            body_color=BAD_APPLE_COLOR, occupied_positions=occupied_positions)


class Rock(GameObject):
    """Камень: столкновение — конец игры."""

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
        self.draw_cell(screen, self.position)


def handle_keys(snake):
    """Обрабатывает нажатия клавиш, обновляя next_direction змейки."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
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
    pygame.init()
    # Создаём окно игры
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Змейка')

    # Создаем экземпляры классов.
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)
    bad_apple = BadApple(
        occupied_positions=snake.positions + [apple.position]
    )
    rock = Rock(
        occupied_positions=(
            snake.get_head_position(), apple.position, bad_apple.position
        )
    )

    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)

        # Ввод:
        handle_keys(snake)
        # Применение накопленного направления перед движением:
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()

        # Проверка столкновений
        if head == rock.position or head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            bad_apple.randomize_position(
                snake.positions + [apple.position]
            )
            rock.randomize_position(
                (snake.get_head_position(), apple.position, bad_apple.position)
            )
            screen.fill(BOARD_BACKGROUND_COLOR)
            continue

        if head == apple.position:
            snake.grow()
            apple.randomize_position(snake.positions)
        elif head == bad_apple.position:
            snake.shrink()
            bad_apple.randomize_position(
                snake.positions + [apple.position]
            )

        # Отрисовка всех объектов/Вывод:
        apple.draw(screen)
        bad_apple.draw(screen)
        rock.draw(screen)
        snake.draw(screen)

        pygame.display.update()


if __name__ == '__main__':
    main()
