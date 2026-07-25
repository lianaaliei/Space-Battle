import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 480, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("جنگ فضایی 🚀")
clock = pygame.time.Clock()

# --- رنگ‌ها ---
BLACK = (8, 8, 20)
WHITE = (240, 240, 240)
CYAN = (60, 220, 255)
RED = (255, 70, 70)
YELLOW = (255, 210, 60)
GREEN = (80, 230, 120)
PURPLE = (200, 90, 255)
GRAY = (90, 90, 110)

font = pygame.font.SysFont("arial", 24, bold=True)
big_font = pygame.font.SysFont("arial", 48, bold=True)

# --- پس‌زمینه ستاره‌ای ---
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2.5)] for _ in range(90)]


def update_stars():
    for s in stars:
        s[1] += s[2]
        if s[1] > HEIGHT:
            s[1] = 0
            s[0] = random.randint(0, WIDTH)


def draw_stars():
    for s in stars:
        size = 1 if s[2] < 1.5 else 2
        pygame.draw.circle(screen, WHITE, (int(s[0]), int(s[1])), size)

