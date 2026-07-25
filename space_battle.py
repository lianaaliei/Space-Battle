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


# --- کلاس‌های بازی ---
class Player:
    def __init__(self):
        self.w, self.h = 46, 40
        self.x = WIDTH // 2 - self.w // 2
        self.y = HEIGHT - 90
        self.speed = 6
        self.lives = 3
        self.shield = 0
        self.rapid = 0
        self.multi = 0
        self.cooldown = 0

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        self.x = max(0, min(WIDTH - self.w, self.x))

    def draw(self):
        cx = self.x + self.w // 2
        points = [(cx, self.y), (self.x, self.y + self.h), (self.x + self.w, self.y + self.h)]
        pygame.draw.polygon(screen, CYAN, points)
        pygame.draw.polygon(screen, WHITE, points, width=2)
        flame_h = random.randint(6, 14)
        pygame.draw.polygon(screen, YELLOW, [
            (cx - 8, self.y + self.h),
            (cx + 8, self.y + self.h),
            (cx, self.y + self.h + flame_h),
        ])
        if self.shield > 0:
            pygame.draw.circle(screen, PURPLE, (cx, self.y + self.h // 2), 34, width=2)


class Bullet:
    def __init__(self, x, y, vy, color=YELLOW, enemy=False):
        self.x, self.y, self.vy = x, y, vy
        self.color = color
        self.enemy = enemy
