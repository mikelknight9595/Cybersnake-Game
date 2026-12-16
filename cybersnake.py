
#!/usr/bin/env python3
import curses
import random
import time
import json
import os

SAVE_FILE = "cybersnake_scores.json"

GREEN = 1
CYAN = 2
RED = 3
YELLOW = 4
WHITE = 5
MAGENTA = 6

def load_scores():
    try:
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    except:
        return {"best": 0}

def save_scores(score):
    data = load_scores()
    if score > data["best"]:
        data["best"] = score
        with open(SAVE_FILE, "w") as f:
            json.dump(data, f)

def center(stdscr, y, text, color=0):
    h, w = stdscr.getmaxyx()
    x = max(0, (w - len(text)) // 2)
    try:
        stdscr.addstr(y, x, text[:max(0, w-x)], color)
    except curses.error:
        pass

def setup_colors():
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(GREEN, curses.COLOR_GREEN, -1)
    curses.init_pair(CYAN, curses.COLOR_CYAN, -1)
    curses.init_pair(RED, curses.COLOR_RED, -1)
    curses.init_pair(YELLOW, curses.COLOR_YELLOW, -1)
    curses.init_pair(WHITE, curses.COLOR_WHITE, -1)
    curses.init_pair(MAGENTA, curses.COLOR_MAGENTA, -1)

def menu(stdscr):
    stdscr.clear()
    center(stdscr, 3, "================================", curses.color_pair(CYAN))
    center(stdscr, 5, "C Y B E R   S N A K E", curses.color_pair(GREEN) | curses.A_BOLD)
    center(stdscr, 7, "NEON ARCADE SYSTEM", curses.color_pair(MAGENTA))
    center(stdscr, 10, "[ ENTER ] START GAME", curses.color_pair(YELLOW))
    center(stdscr, 12, "[ Q ] QUIT", curses.color_pair(RED))
    center(stdscr, 15, "WASD / ARROW KEYS TO MOVE", curses.color_pair(CYAN))
    center(stdscr, 18, "COLLECT DATA GEMS. AVOID YOURSELF.", curses.color_pair(GREEN))
    center(stdscr, 21, "================================", curses.color_pair(CYAN))
    stdscr.refresh()

    while True:
        key = stdscr.getch()
        if key in (10, 13, curses.KEY_ENTER, ord(" ")):
            return True
        if key in (ord("q"), ord("Q")):
            return False

def game(stdscr):
    h, w = stdscr.getmaxyx()
    if h < 12 or w < 30:
        center(stdscr, h//2, "ENLARGE TERMINAL", curses.color_pair(RED))
        stdscr.refresh()
        time.sleep(2)
        return

    snake = [(h//2, w//2), (h//2, w//2-1), (h//2, w//2-2)]
    direction = (0, 1)
    next_direction = direction
    gem = (random.randint(2, h-3), random.randint(2, w-3))
    enemies = []
    score = 0
    level = 1
    paused = False
    tick = 0.13

    stdscr.nodelay(True)
    stdscr.keypad(True)
    stdscr.timeout(0)

    while True:
        h, w = stdscr.getmaxyx()
        if h < 12 or w < 30:
            stdscr.erase()
            center(stdscr, h//2, "ENLARGE TERMINAL", curses.color_pair(RED))
            stdscr.refresh()
            time.sleep(0.1)
            continue

        key = stdscr.getch()

        moves = {
            curses.KEY_UP: (-1, 0),
            curses.KEY_DOWN: (1, 0),
            curses.KEY_LEFT: (0, -1),
            curses.KEY_RIGHT: (0, 1),
            ord("w"): (-1, 0),
            ord("s"): (1, 0),
            ord("a"): (0, -1),
            ord("d"): (0, 1),
        }

        if key in moves:
            candidate = moves[key]
            if candidate != (-direction[0], -direction[1]):
                next_direction = candidate

        if key in (ord("p"), ord("P")):
            paused = not paused

        if key in (ord("q"), ord("Q")):
            break

        if paused:
            stdscr.erase()
            center(stdscr, h//2, "SYSTEM PAUSED - PRESS P", curses.color_pair(YELLOW))
            stdscr.refresh()
            time.sleep(0.05)
            continue

        direction = next_direction
        head = (snake[0][0] + direction[0],
                snake[0][1] + direction[1])

        if head[0] <= 0 or head[0] >= h-2 or head[1] <= 0 or head[1] >= w-1:
            break

        growing = head == gem
        body = snake if growing else snake[:-1]

        if head in body:
            break

        snake.insert(0, head)

        if growing:
            score += 10
            level = 1 + score // 100
            tick = max(0.045, 0.13 - level * 0.006)

            while True:
                gem = (random.randint(2, h-3),
                       random.randint(2, w-3))
                if gem not in snake and gem not in enemies:
                    break
        else:
            snake.pop()

        # Enemy spawn every 100 points
        if score and score % 100 == 0 and len(enemies) < 4:
            if random.random() < 0.03:
                enemies.append((random.randint(2, h-3),
                                random.randint(2, w-3)))

        # Move enemies toward the snake
        moved_enemies = []
        for ey, ex in enemies:
            hy, hx = snake[0]
            if random.random() < 0.65:
                if abs(hy-ey) > abs(hx-ex):
                    ey += 1 if hy > ey else -1
                else:
                    ex += 1 if hx > ex else -1
            ey = max(1, min(h-3, ey))
            ex = max(1, min(w-2, ex))
            moved_enemies.append((ey, ex))

        enemies = moved_enemies

        if head in enemies:
            break

        stdscr.erase()

        # HUD
        hud = f" CYBER SNAKE | SCORE: {score} | LEVEL: {level} | BEST: {load_scores()['best']} "
        try:
            stdscr.addstr(0, 1, hud[:w-2], curses.color_pair(CYAN) | curses.A_BOLD)
        except curses.error:
            pass

        # Border
        for x in range(w-1):
            try:
                stdscr.addch(1, x, curses.ACS_HLINE, curses.color_pair(CYAN))
                stdscr.addch(h-2, x, curses.ACS_HLINE, curses.color_pair(CYAN))
            except curses.error:
                pass

        for y in range(1, h-1):
            try:
                stdscr.addch(y, 0, curses.ACS_VLINE, curses.color_pair(CYAN))
                stdscr.addch(y, w-2, curses.ACS_VLINE, curses.color_pair(CYAN))
            except curses.error:
                pass

        # Gems
        try:
            stdscr.addstr(gem[0], gem[1], "◆",
                          curses.color_pair(YELLOW) | curses.A_BOLD)
        except curses.error:
            pass

        # Enemies
        for ey, ex in enemies:
            try:
                stdscr.addstr(ey, ex, "X", curses.color_pair(RED) | curses.A_BOLD)
            except curses.error:
                pass

        # Snake
        for i, (sy, sx) in enumerate(snake):
            try:
                char = "●" if i == 0 else "■"
                color = GREEN if i == 0 else CYAN
                stdscr.addstr(sy, sx, char,
                              curses.color_pair(color) | curses.A_BOLD)
            except curses.error:
                pass

        stdscr.refresh()
        time.sleep(tick)

    stdscr.nodelay(False)
    save_scores(score)

    stdscr.erase()
    center(stdscr, 5, "!!! SYSTEM FAILURE !!!", curses.color_pair(RED) | curses.A_BOLD)
    center(stdscr, 8, f"FINAL SCORE: {score}", curses.color_pair(YELLOW))
    center(stdscr, 10, f"LEVEL REACHED: {level}", curses.color_pair(CYAN))
    center(stdscr, 13, "PRESS R TO RESTART", curses.color_pair(GREEN))
    center(stdscr, 15, "PRESS Q TO QUIT", curses.color_pair(RED))
    stdscr.refresh()

    while True:
        key = stdscr.getch()
        if key in (ord("r"), ord("R")):
            return True
        if key in (ord("q"), ord("Q"), 27):
            return False

def main(stdscr):
    curses.curs_set(0)
    stdscr.keypad(True)
    setup_colors()

    while True:
        if not menu(stdscr):
            break
        if not game(stdscr):
            break

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
