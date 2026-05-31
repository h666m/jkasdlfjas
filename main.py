import pygame
import sys
import numpy as np

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
BOARD_SIZE = 3
CELL_SIZE = WINDOW_WIDTH // BOARD_SIZE
LINE_WIDTH = 5
CIRCLE_RADIUS = CELL_SIZE // 3
CIRCLE_WIDTH = 15
CROSS_WIDTH = 20
INFO_PANEL_HEIGHT = 80
GAME_WIDTH = WINDOW_WIDTH
GAME_HEIGHT = WINDOW_HEIGHT - INFO_PANEL_HEIGHT

# Цвета (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
LIGHT_BLUE = (173, 216, 230)
DARK_GRAY = (64, 64, 64)


class TicTacToe:
    """Основной класс игры Крестики-нолики"""

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Крестики-нолики")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        self.reset_game()

    def reset_game(self):
        """Сброс игры"""
        self.board = np.full((BOARD_SIZE, BOARD_SIZE), '', dtype=str)
        self.current_player = 'X'  # X начинает первым
        self.game_over = False
        self.winner = None
        self.winning_cells = []
        self.game_mode = 'player_vs_player'  # 'player_vs_player' или 'player_vs_ai'
        self.ai_difficulty = 'medium'  # 'easy', 'medium', 'hard'
        self.show_mode_selection = True

    def check_winner(self):
        """Проверка победителя и возврат выигрышных клеток"""
        # Проверка строк
        for i in range(BOARD_SIZE):
            if self.board[i][0] == self.board[i][1] == self.board[i][2] != '':
                return self.board[i][0], [(i, 0), (i, 1), (i, 2)]

        # Проверка столбцов
        for j in range(BOARD_SIZE):
            if self.board[0][j] == self.board[1][j] == self.board[2][j] != '':
                return self.board[0][j], [(0, j), (1, j), (2, j)]

        # Проверка диагоналей
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != '':
            return self.board[0][0], [(0, 0), (1, 1), (2, 2)]

        if self.board[0][2] == self.board[1][1] == self.board[2][0] != '':
            return self.board[0][2], [(0, 2), (1, 1), (2, 0)]

        # Ничья
        if np.all(self.board != ''):
            return 'tie', []

        return None, []

    def update_game_state(self):
        """Обновление состояния игры"""
        winner_info = self.check_winner()
        if winner_info[0] is not None:
            self.game_over = True
            self.winner = winner_info[0]
            self.winning_cells = winner_info[1]

    def make_move(self, row, col):
        """Совершение хода"""
        if not self.game_over and self.board[row][col] == '':
            self.board[row][col] = self.current_player
            self.update_game_state()

            if not self.game_over:
                # Смена игрока
                self.current_player = 'O' if self.current_player == 'X' else 'X'
            return True
        return False

    def ai_move(self):
        """AI делает ход в зависимости от сложности"""
        if self.game_over or self.current_player != 'O':
            return

        if self.ai_difficulty == 'easy':
            move = self.get_random_move()
        elif self.ai_difficulty == 'medium':
            # 70% умный ход, 30% случайный
            if np.random.random() < 0.7:
                move = self.get_best_move()
            else:
                move = self.get_random_move()
        else:  # hard
            move = self.get_best_move()

        if move:
            self.make_move(move[0], move[1])

    def get_random_move(self):
        """Случайный ход"""
        empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE)
                       if self.board[i][j] == '']
        if empty_cells:
            return random.choice(empty_cells)
        return None

    def minimax(self, board, depth, is_maximizing, alpha, beta):
        """Алгоритм Minimax с альфа-бета отсечением"""
        winner_info = self.check_winner_board(board)

        if winner_info[0] == 'O':  # AI выиграл
            return 10 - depth
        elif winner_info[0] == 'X':  # Игрок выиграл
            return -10 + depth
        elif winner_info[0] == 'tie':
            return 0

        if is_maximizing:
            max_eval = -float('inf')
            for i in range(BOARD_SIZE):
                for j in range(BOARD_SIZE):
                    if board[i][j] == '':
                        board[i][j] = 'O'
                        eval = self.minimax(board, depth + 1, False, alpha, beta)
                        board[i][j] = ''
                        max_eval = max(max_eval, eval)
                        alpha = max(alpha, eval)
                        if beta <= alpha:
                            break
            return max_eval
        else:
            min_eval = float('inf')
            for i in range(BOARD_SIZE):
                for j in range(BOARD_SIZE):
                    if board[i][j] == '':
                        board[i][j] = 'X'
                        eval = self.minimax(board, depth + 1, True, alpha, beta)
                        board[i][j] = ''
                        min_eval = min(min_eval, eval)
                        beta = min(beta, eval)
                        if beta <= alpha:
                            break
            return min_eval

    def check_winner_board(self, board):
        """Проверка победителя на переданной доске"""
        # Строки
        for i in range(BOARD_SIZE):
            if board[i][0] == board[i][1] == board[i][2] != '':
                return board[i][0], []

        # Столбцы
        for j in range(BOARD_SIZE):
            if board[0][j] == board[1][j] == board[2][j] != '':
                return board[0][j], []

        # Диагонали
        if board[0][0] == board[1][1] == board[2][2] != '':
            return board[0][0], []

        if board[0][2] == board[1][1] == board[2][0] != '':
            return board[0][2], []

        # Ничья
        if np.all(board != ''):
            return 'tie', []

        return None, []

    def get_best_move(self):
        """Получение лучшего хода для AI"""
        best_score = -float('inf')
        best_move = None

        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if self.board[i][j] == '':
                    # Пробуем ход
                    self.board[i][j] = 'O'
                    score = self.minimax(self.board, 0, False, -float('inf'), float('inf'))
                    self.board[i][j] = ''

                    if score > best_score:
                        best_score = score
                        best_move = (i, j)

        return best_move

    def draw_board(self):
        """Отрисовка игрового поля"""
        # Линии сетки
        for i in range(1, BOARD_SIZE):
            # Вертикальные линии
            pygame.draw.line(self.screen, WHITE,
                             (i * CELL_SIZE, 0),
                             (i * CELL_SIZE, GAME_HEIGHT), LINE_WIDTH)
            # Горизонтальные линии
            pygame.draw.line(self.screen, WHITE,
                             (0, i * CELL_SIZE),
                             (WINDOW_WIDTH, i * CELL_SIZE), LINE_WIDTH)

        # Отрисовка X и O
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                center_x = j * CELL_SIZE + CELL_SIZE // 2
                center_y = i * CELL_SIZE + CELL_SIZE // 2

                if self.board[i][j] == 'X':
                    # Рисуем X
                    offset = CELL_SIZE // 3
                    pygame.draw.line(self.screen, BLUE,
                                     (center_x - offset, center_y - offset),
                                     (center_x + offset, center_y + offset), CROSS_WIDTH)
                    pygame.draw.line(self.screen, BLUE,
                                     (center_x + offset, center_y - offset),
                                     (center_x - offset, center_y + offset), CROSS_WIDTH)

                elif self.board[i][j] == 'O':
                    # Рисуем O
                    pygame.draw.circle(self.screen, RED,
                                       (center_x, center_y),
                                       CIRCLE_RADIUS, CIRCLE_WIDTH)

        # Подсветка выигрышных клеток
        if self.winning_cells:
            for cell in self.winning_cells:
                i, j = cell
                rect = pygame.Rect(j * CELL_SIZE, i * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, YELLOW, rect, 5)

    def draw_info_panel(self):
        """Отрисовка информационной панели"""
        panel_rect = pygame.Rect(0, GAME_HEIGHT, WINDOW_WIDTH, INFO_PANEL_HEIGHT)
        pygame.draw.rect(self.screen, DARK_GRAY, panel_rect)
        pygame.draw.line(self.screen, WHITE, (0, GAME_HEIGHT), (WINDOW_WIDTH, GAME_HEIGHT), 2)

        if self.show_mode_selection:
            # Экран выбора режима
            title = self.font_medium.render("Выберите режим игры:", True, WHITE)
            pvp_text = self.font_small.render("1 - Игрок vs Игрок", True, LIGHT_BLUE)
            pve_text = self.font_small.render("2 - Игрок vs Компьютер", True, LIGHT_BLUE)

            self.screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, GAME_HEIGHT + 10))
            self.screen.blit(pvp_text, (WINDOW_WIDTH // 2 - pvp_text.get_width() // 2, GAME_HEIGHT + 45))
            self.screen.blit(pve_text, (WINDOW_WIDTH // 2 - pve_text.get_width() // 2, GAME_HEIGHT + 65))

        elif self.game_over:
            # Экран окончания игры
            if self.winner == 'tie':
                message = "Ничья!"
                color = WHITE
            else:
                message = f"Победил игрок {self.winner}!"
                color = GREEN if self.winner == 'X' else ORANGE

            result_text = self.font_large.render(message, True, color)
            restart_text = self.font_small.render("Нажмите R для новой игры, ESC для выхода", True, WHITE)

            self.screen.blit(result_text, (WINDOW_WIDTH // 2 - result_text.get_width() // 2, GAME_HEIGHT + 15))
            self.screen.blit(restart_text, (WINDOW_WIDTH // 2 - restart_text.get_width() // 2, GAME_HEIGHT + 55))

        else:
            # Информация о текущем ходе
            player_text = f"Ход игрока: {self.current_player}"
            color = BLUE if self.current_player == 'X' else RED
            turn_text = self.font_medium.render(player_text, True, color)

            mode_text = "PvP" if self.game_mode == 'player_vs_player' else f"PvE ({self.ai_difficulty})"
            mode_info = self.font_small.render(mode_text, True, GRAY)

            self.screen.blit(turn_text, (20, GAME_HEIGHT + 25))
            self.screen.blit(mode_info, (WINDOW_WIDTH - 100, GAME_HEIGHT + 30))

            # Подсказки
            hint_text = self.font_small.render("R - Новая игра | M - Сменить режим | ESC - Выход", True, GRAY)
            self.screen.blit(hint_text, (WINDOW_WIDTH // 2 - hint_text.get_width() // 2, GAME_HEIGHT + 5))

    def draw_mode_selection(self):
        """Отрисовка экрана выбора сложности (для режима PvE)"""
        if self.game_mode != 'player_vs_ai' or self.show_mode_selection:
            return

        # Прозрачный фон
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        # Меню выбора сложности
        menu_width = 300
        menu_height = 200
        menu_x = (WINDOW_WIDTH - menu_width) // 2
        menu_y = (GAME_HEIGHT - menu_height) // 2

        pygame.draw.rect(self.screen, DARK_GRAY, (menu_x, menu_y, menu_width, menu_height))
        pygame.draw.rect(self.screen, WHITE, (menu_x, menu_y, menu_width, menu_height), 2)

        title = self.font_medium.render("Сложность AI", True, WHITE)
        easy_text = self.font_small.render("1 - Лёгкий", True, GREEN)
        medium_text = self.font_small.render("2 - Средний", True, YELLOW)
        hard_text = self.font_small.render("3 - Сложный", True, RED)

        self.screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, menu_y + 20))
        self.screen.blit(easy_text, (WINDOW_WIDTH // 2 - easy_text.get_width() // 2, menu_y + 70))
        self.screen.blit(medium_text, (WINDOW_WIDTH // 2 - medium_text.get_width() // 2, menu_y + 105))
        self.screen.blit(hard_text, (WINDOW_WIDTH // 2 - hard_text.get_width() // 2, menu_y + 140))

        pygame.display.flip()

        # Ожидание выбора сложности
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.ai_difficulty = 'easy'
                        waiting = False
                    elif event.key == pygame.K_2:
                        self.ai_difficulty = 'medium'
                        waiting = False
                    elif event.key == pygame.K_3:
                        self.ai_difficulty = 'hard'
                        waiting = False
                    elif event.key == pygame.K_ESCAPE:
                        return False
                elif event.type == pygame.QUIT:
                    return False

        return True

    def handle_events(self):
        """Обработка событий"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if self.show_mode_selection:
                    if event.key == pygame.K_1:
                        self.game_mode = 'player_vs_player'
                        self.show_mode_selection = False
                        self.reset_game()
                    elif event.key == pygame.K_2:
                        self.game_mode = 'player_vs_ai'
                        self.show_mode_selection = False
                        self.reset_game()
                        # Если начинает AI, делаем ход
                        if self.current_player == 'O':
                            self.ai_move()

                elif self.game_over:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        if self.game_mode == 'player_vs_ai' and self.current_player == 'O':
                            self.ai_move()

                else:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        if self.game_mode == 'player_vs_ai' and self.current_player == 'O':
                            self.ai_move()
                    elif event.key == pygame.K_m:
                        self.show_mode_selection = True
                        self.reset_game()

            if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over and not self.show_mode_selection:
                mouse_x, mouse_y = event.pos

                # Проверяем, что клик в пределах игрового поля
                if mouse_y < GAME_HEIGHT:
                    row = mouse_y // CELL_SIZE
                    col = mouse_x // CELL_SIZE

                    if self.make_move(row, col):
                        # Если режим PvE и игра не закончена, AI делает ход
                        if self.game_mode == 'player_vs_ai' and not self.game_over:
                            self.ai_move()

        return True

    def run(self):
        """Главный игровой цикл"""
        running = True
        while running:
            running = self.handle_events()

            if not self.show_mode_selection and self.game_mode == 'player_vs_ai' and not self.game_over:
                if self.current_player == 'O':
                    # Небольшая задержка для реализма
                    pygame.time.delay(300)
                    self.ai_move()

            self.screen.fill(BLACK)
            self.draw_board()
            self.draw_info_panel()

            if not self.show_mode_selection and self.game_mode == 'player_vs_ai':
                self.draw_mode_selection()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


def main():
    """Точка входа"""
    import random  # Импортируем для AI
    game = TicTacToe()
    game.run()


if __name__ == "__main__":
    main()