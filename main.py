import random
import sys

import pygame
import pygame.freetype

import algorithm

WIDTH, HEIGHT = 700, 750
LEFT_CENTER = WIDTH // 2
ROWS, COLS = 6, 5
TILE_SIZE = 60
GAP = 8

BG = (18, 18, 19)
WHITE = (255, 255, 255)
LIGHT_GRAY = (170, 170, 170)
GRAY = (80, 80, 80)
GREEN = (83, 141, 78)
YELLOW = (181, 159, 59)
DARK_GRAY = (40, 40, 42)

COLOR_DICTIONARY = {"G": GREEN, "Y": YELLOW, "X": GRAY}

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Wordle 解題器")
clock = pygame.time.Clock()

font_file = "assets/notosanstc-bold.ttf"
title_font  = pygame.freetype.Font(font_file, size=36)
letter_font = pygame.freetype.Font(font_file, size=32)
body_font   = pygame.freetype.Font(font_file, size=18)

letters = [[""] * COLS for _ in range(ROWS)]
colors: list[list[tuple[int, int, int]]] = [[DARK_GRAY] * COLS for _ in range(ROWS)]
current_row = 0
current_col = 0

mode = "guessing"
answer = random.choice(algorithm.all_answers)
info = [
    "最佳開局：",
    "tares"
]
last_pressed = False


def clear_board():
    global letters, colors, current_row, current_col, answer
    letters = [[""] * COLS for _ in range(ROWS)]
    colors = [[DARK_GRAY] * COLS for _ in range(ROWS)]
    current_row = 0
    current_col = 0
    answer = random.choice(algorithm.all_answers) if mode == "guessing" else None
    request_calculation()


def build_board():
    rows = range(current_row) if mode == "guessing" else range(ROWS)
    board = []
    for r in rows:
        guess = "".join(letters[r]).lower()
        if not guess.isalpha() or len(guess) != COLS:
            continue
        pattern = "".join(color_to_code(c) for c in colors[r])
        board.append({"guess": guess, "pattern": pattern})
    return board


def set_mode(new_mode):
    global mode
    if mode == new_mode:
        return
    mode = new_mode
    clear_board()


def cycle_color(c):
    return {GRAY: YELLOW, YELLOW: GREEN}.get(c, GRAY)


def color_to_code(c):
    return {GREEN: "G", YELLOW: "Y"}.get(c, "X")


def draw_text_centered(text, font: pygame.freetype.Font, color, x, y):
    surface, rect_offset = font.render(text, color)
    screen.blit(surface, (x - rect_offset.width // 2, y - rect_offset.y + font.get_rect("o").height // 2))


def draw_text(text, font: pygame.freetype.Font, color, x, y):
    surface, rect_offset = font.render(text, color)
    screen.blit(surface, (x, y - rect_offset.y + font.get_rect("o").height))


def button(rect, text, active=False, bg_color=None, font=None):
    mouse_x, mouse_y = pygame.mouse.get_pos()
    is_hover = rect.collidepoint(mouse_x, mouse_y)

    if font is None:
        font = body_font

    bg = bg_color if bg_color is not None else (GRAY if active else DARK_GRAY)
    border = WHITE if active else (LIGHT_GRAY if is_hover else GRAY)

    pygame.draw.rect(screen, bg, rect, border_radius=4)
    pygame.draw.rect(screen, border, rect, 2, border_radius=4)
    draw_text_centered(text, font, WHITE, rect.centerx, rect.centery)

    return is_hover and clicked


def request_calculation():
    global info
    import time

    start = time.perf_counter()

    board = build_board()

    if len(board) == 0:
        info = [
            "最佳開局：",
            "tares"
        ]
        return

    result = algorithm.get_ranked_guesses_by_board(board)
    possible_answers = algorithm.get_possible_answers(board)

    elapsed = time.perf_counter() - start

    answer_count = len(possible_answers)
    info = []

    info.append("最優猜測:")
    info.append(result[0][0])
    info.append("")
    info.append("綜合評分:")
    info.extend(f"{w} - {b:.2f}" for w, b in result[:5])
    info.append("")
    info.append(f"可能答案: {answer_count} 個")
    info.extend(list(possible_answers)[:10])
    if answer_count > 10:
        info.append("...")

    info.append("")
    info.append("計算耗時:")
    info.append(f"{elapsed:.3f} 秒")


def handle_key(key):
    global current_col, current_row

    if mode == "guessing":
        if current_row >= ROWS:
            return
        if key == pygame.K_RETURN:
            guess = "".join(letters[current_row]).lower()
            if len(guess) < COLS or not answer:
                return
            pattern = algorithm.get_feedback_pattern(guess, answer)
            colors[current_row] = [COLOR_DICTIONARY[c] for c in pattern]
            current_row += 1
            current_col = 0
            request_calculation()
            if pattern == "GGGGG":
                current_col = 0
                current_row = ROWS
        elif key == pygame.K_BACKSPACE:
            if current_col > 0:
                current_col -= 1
                letters[current_row][current_col] = ""
        elif pygame.K_a <= key <= pygame.K_z:
            if current_col >= COLS or current_row >= ROWS:
                return
            letters[current_row][current_col] = chr(key).lower()
            current_col += 1
    else:
        if key == pygame.K_BACKSPACE:
            if current_col > 0:
                current_col -= 1
            elif current_row > 0:
                current_row -= 1
                current_col = COLS - 1
            else:
                return

            letters[current_row][current_col] = ""
            colors[current_row][current_col] = DARK_GRAY

        elif pygame.K_a <= key <= pygame.K_z:
            if current_col >= COLS or current_row >= ROWS:
                return

            letters[current_row][current_col] = chr(key).lower()
            colors[current_row][current_col] = GRAY

            if current_col < COLS - 1:
                current_col += 1
            elif current_row < ROWS:
                current_row += 1
                current_col = 0
            else:
                return


def draw_info():
    y_current = 120
    for guess in info:
        draw_text(guess, body_font, WHITE, 30, y_current)
        y_current += 20


def draw_tabs():
    tab_width, tab_height, tab_gap = 160, 40, 16
    y = 80

    if button(
        pygame.Rect(LEFT_CENTER - tab_width - tab_gap, y, tab_width, tab_height),
        "遊戲模式",
        active=(mode == "guessing"),
    ):
        set_mode("guessing")

    if button(
        pygame.Rect(LEFT_CENTER + tab_gap, y, tab_width, tab_height),
        "破解模式",
        active=(mode == "customizing"),
    ):
        set_mode("customizing")

    subtitle = (
        "復刻 Wordle，一旁有輔助分析" if mode == "guessing" else "自行輸入單字與顏色"
    )
    draw_text_centered(
        subtitle, body_font, LIGHT_GRAY, LEFT_CENTER, y + tab_height + 20
    )


def draw_board():
    start_x = LEFT_CENTER - (COLS * TILE_SIZE + (COLS - 1) * GAP) // 2
    start_y = 160

    for r in range(ROWS):
        for c in range(COLS):
            x = start_x + c * (TILE_SIZE + GAP)
            y = start_y + r * (TILE_SIZE + GAP)
            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

            is_highlighted = (
                r == current_row
                and c == current_col
                and (pygame.time.get_ticks() // 500) % 2 == 0
            )

            if (
                button(
                    rect,
                    letters[r][c],
                    active=is_highlighted,
                    bg_color=colors[r][c],
                    font=letter_font,
                )
                and mode == "customizing"
                and letters[r][c] != ""
            ):
                colors[r][c] = cycle_color(colors[r][c])

    button_width, button_height, button_gap = 160, 40, 16

    if button(
        pygame.Rect(
            LEFT_CENTER - button_width - button_gap, 580, button_width, button_height
        ),
        "分析",
    ):
        request_calculation()
    if button(
        pygame.Rect(LEFT_CENTER + button_gap, 580, button_width, button_height),
        "重開一局",
    ):
        clear_board()


set_mode("guessing")

running = True
while running:
    screen.fill(BG)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            handle_key(event.key)

    # mouse
    left_mouse_button = pygame.mouse.get_pressed()[0]
    clicked = left_mouse_button and last_pressed != left_mouse_button
    last_pressed = left_mouse_button

    # render
    draw_text_centered("Wordle 解題機", title_font, WHITE, LEFT_CENTER, 50)
    draw_board()
    draw_tabs()
    draw_info()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
