import pygame
import random
import sys

pygame.init()
start_time = pygame.time.get_ticks()
win_time = 0

width, height = 750, 800
win = pygame.display.set_mode((width, height))
pygame.display.set_caption("Memory Card Game")

row, column = 6, 6
card_size = 100
margin = 20

background = (30, 30, 30)
white = (255, 255, 255)
blue = (70, 130, 180)

font = pygame.font.SysFont(None, 48)
big_font = pygame.font.SysFont(None, 80)

values = list(range(1, row * column // 2 + 1)) * 2
random.shuffle(values)

cards = []
revealed = []
check_time = 0

flip_progress = [1] * (row * column)
flipping = [False] * (row * column)
flip_speed = 0.15

for i in range(row * column):
    cards.append(values[i])
    revealed.append(False)

flip_target = revealed[:]
selected = []
lock = False
game_over = False

def draw():
    win.fill(background)

    if game_over:
        win_text = big_font.render("YOU win!", True, white)
        time_text = font.render(f"Final Time: {win_time}s", True, white)
        
        win.blit(win_text, win_text.get_rect(center=(width//2, height//2 - 30)))
        win.blit(time_text, time_text.get_rect(center=(width//2, height//2 + 30)))

        pygame.display.update()
        return

    for r in range(row):
        for c in range(column):
            i = r * column + c
            x = c * (card_size + margin) + margin
            y = r * (card_size + margin) + margin
            p = flip_progress[i]
            w = max(2, int(card_size * p))
            rect = pygame.Rect(x + (card_size - w)//2, y, w, card_size)

            if flipping[i]:
                flip_progress[i] -= flip_speed
                if flip_progress[i] <= 0:
                    flip_progress[i] = 0
                    revealed[i] = flip_target[i]
                    flipping[i] = False
            elif flip_progress[i] < 1:
                flip_progress[i] += flip_speed
                if flip_progress[i] >= 1:
                    flip_progress[i] = 1
                    flipping[i] = False

            if revealed[i]:
                pygame.draw.rect(win, white, rect)
                text = font.render(str(cards[i]), True, background)
                if width > 20:
                    win.blit(text, text.get_rect(center=rect.center))
            else:
                pygame.draw.rect(win, blue, rect)

            if i in selected:
                pygame.draw.rect(win, (255, 215, 0), rect, 3)

    elapsed = (pygame.time.get_ticks() - start_time) // 1000
    timer_text = font.render(f"Time: {elapsed}s", True, white)
    win.blit(timer_text, (20, height - 50))

    pygame.display.update()

clock = pygame.time.Clock()

def is_win():
    return all(revealed)

while True:
    draw()
    clock.tick(60)

    if lock and pygame.time.get_ticks() - check_time > 700:
        a, b = selected
        if cards[a] != cards[b]:
            flip_progress[a] = 1
            flip_progress[b] = 1

            flip_target[a] = False
            flip_target[b] = False
            flipping[a] = True
            flipping[b] = True

        selected.clear()
        lock = False

    if is_win() and not game_over:
        game_over = True
        win_time = (pygame.time.get_ticks() - start_time) // 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN and not lock and not is_win():
            mx, my = pygame.mouse.get_pos()
            for r in range(row):
                for c in range(column):
                    i = r * column + c
                    x = c * (card_size + margin) + margin
                    y = r * (card_size + margin) + margin
                    rect = pygame.Rect(x, y, card_size, card_size)
                    if rect.collidepoint(mx, my) and not revealed[i] and not flipping[i]:
                        selected.append(i)
                        flip_progress[i] = 1
                        flipping[i] = True
                        flip_target[i] = True
                        if len(selected) == 2:
                            lock = True
                            check_time = pygame.time.get_ticks()
