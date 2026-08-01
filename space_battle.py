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

    @property
    def rect(self):
        return pygame.Rect(self.x - 3, self.y - 8, 6, 16)

    def update(self):
        self.y += self.vy

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=3)


class Enemy:
    def __init__(self, x, y, kind="basic"):
        self.x, self.y = x, y
        self.kind = kind
        self.w, self.h = 34, 28
        self.hp = 3 if kind == "tough" else 1
        self.t = random.uniform(0, 6.28)
        self.base_x = x
        self.shoot_cd = random.randint(60, 160)

    @property
    def rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

    def update(self, speed):
        self.t += 0.05
        self.y += speed
        self.x = self.base_x + math.sin(self.t) * 25
        self.shoot_cd -= 1

    def draw(self):
        color = RED if self.kind == "basic" else PURPLE
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.w // 2)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.w // 2, width=2)
        eye_y = int(self.y) + 4
        pygame.draw.circle(screen, BLACK, (int(self.x) - 7, eye_y), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x) + 7, eye_y), 3)


class Boss:
    def __init__(self, level):
        self.w, self.h = 160, 80
        self.x = WIDTH // 2 - self.w // 2
        self.y = -100
        self.max_hp = 60 + level * 20
        self.hp = self.max_hp
        self.dir = 1
        self.t = 0
        self.shoot_cd = 40

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def update(self):
        self.t += 1
        if self.y < 60:
            self.y += 2
        else:
            self.x += self.dir * 3
            if self.x <= 0 or self.x + self.w >= WIDTH:
                self.dir *= -1
        self.shoot_cd -= 1

    def draw(self):
        pygame.draw.rect(screen, PURPLE, self.rect, border_radius=14)
        pygame.draw.rect(screen, WHITE, self.rect, width=3, border_radius=14)
        pygame.draw.circle(screen, RED, (int(self.x + 40), int(self.y + 35)), 12)
        pygame.draw.circle(screen, RED, (int(self.x + self.w - 40), int(self.y + 35)), 12)
        bar_w = self.w
        ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(screen, GRAY, (self.x, self.y - 14, bar_w, 8))
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 14, bar_w * ratio, 8))


class PowerUp:
    def __init__(self, x, y, kind):
        self.x, self.y, self.kind = x, y, kind

    @property
    def rect(self):
        return pygame.Rect(self.x - 12, self.y - 12, 24, 24)

    def update(self):
        self.y += 2.5

    def draw(self):
        color = {"shield": PURPLE, "rapid": YELLOW, "multi": GREEN, "life": RED}[self.kind]
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        letter = {"shield": "S", "rapid": "R", "multi": "M", "life": "+"}[self.kind]
        txt = font.render(letter, True, BLACK)
        screen.blit(txt, txt.get_rect(center=self.rect.center))


class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        angle = random.uniform(0, 6.28)
        speed = random.uniform(1, 5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 25
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self):
        if self.life > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), max(1, self.life // 6))


def spawn_wave(level):
    enemies = []
    rows = min(2 + level // 2, 5)
    cols = 6
    for r in range(rows):
        for c in range(cols):
            kind = "tough" if (level >= 3 and random.random() < 0.2) else "basic"
            x = 50 + c * 65
            y = -40 - r * 60
            enemies.append(Enemy(x, y, kind))
    return enemies


def show_text_center(text, font_obj, color, y_offset=0):
    surf = font_obj.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
    screen.blit(surf, rect)


def start_screen():
    while True:
        screen.fill(BLACK)
        draw_stars()
        update_stars()
        show_text_center("جنگ فضایی 🚀", big_font, CYAN, -80)
        show_text_center("چپ/راست: حرکت    Space: شلیک", font, WHITE, -10)
        show_text_center("پاورآپ‌ها رو بگیر و باس رو شکست بده!", font, YELLOW, 30)
        show_text_center("برای شروع Space بزن", font, GREEN, 90)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return
        clock.tick(60)


def game_over_screen(score, win):
    while True:
        screen.fill(BLACK)
        draw_stars()
        title = "بردی! 🏆" if win else "باختی! 💥"
        color = GREEN if win else RED
        show_text_center(title, big_font, color, -40)
        show_text_center(f"امتیاز: {score}", font, WHITE, 20)
        show_text_center("Space برای شروع دوباره", font, YELLOW, 60)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return
        clock.tick(60)


def main():
    start_screen()
    while True:
        player = Player()
        bullets = []
        enemy_bullets = []
        powerups = []
        particles = []
        level = 1
        enemies = spawn_wave(level)
        boss = None
        score = 0
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

            keys = pygame.key.get_pressed()
            player.move(keys)
            if player.cooldown > 0:
                player.cooldown -= 1
            if keys[pygame.K_SPACE] and player.cooldown == 0:
                cx = player.x + player.w // 2
                if player.multi > 0:
                    bullets.append(Bullet(cx - 14, player.y, -10))
                    bullets.append(Bullet(cx, player.y, -10))
                    bullets.append(Bullet(cx + 14, player.y, -10))
                else:
                    bullets.append(Bullet(cx, player.y, -10))
                player.cooldown = 6 if player.rapid > 0 else 14

            if player.shield > 0: player.shield -= 1
            if player.rapid > 0: player.rapid -= 1
            if player.multi > 0: player.multi -= 1

            update_stars()

            for b in bullets[:]:
                b.update()
                if b.y < -20:
                    bullets.remove(b)

            for b in enemy_bullets[:]:
                b.update()
                if b.y > HEIGHT + 20:
                    enemy_bullets.remove(b)

            speed = 0.6 + level * 0.1
            if boss is None:
                for e in enemies[:]:
                    e.update(speed)
                    if e.shoot_cd <= 0 and random.random() < 0.02:
                        enemy_bullets.append(Bullet(e.x, e.y, 5, RED, enemy=True))
                        e.shoot_cd = random.randint(80, 160)
                    if e.y > HEIGHT + 30:
                        enemies.remove(e)

                if not enemies:
                    if level % 3 == 0:
                        boss = Boss(level)
                    else:
                        level += 1
                        enemies = spawn_wave(level)
            else:
                boss.update()
                if boss.shoot_cd <= 0:
                    for offset in (-40, 0, 40):
                        enemy_bullets.append(Bullet(boss.x + boss.w // 2 + offset, boss.y + boss.h, 6, RED, enemy=True))
                    boss.shoot_cd = random.randint(50, 90)

            for p in powerups[:]:
                p.update()
                if p.y > HEIGHT + 20:
                    powerups.remove(p)
                elif p.rect.colliderect(player.rect):
                    if p.kind == "shield": player.shield = 300
                    elif p.kind == "rapid": player.rapid = 300
                    elif p.kind == "multi": player.multi = 300
                    elif p.kind == "life": player.lives += 1
                    powerups.remove(p)

            for p in particles[:]:
                p.update()
                if p.life <= 0:
                    particles.remove(p)

            for b in bullets[:]:
                hit = False
                if boss:
                    if b.rect.colliderect(boss.rect):
                        boss.hp -= 1
                        hit = True
                        for _ in range(4):
                            particles.append(Particle(b.x, b.y, PURPLE))
                        if boss.hp <= 0:
                            score += 500
                            for _ in range(40):
                                particles.append(Particle(boss.x + boss.w/2, boss.y + boss.h/2, PURPLE))
                            boss = None
                            level += 1
                            enemies = spawn_wave(level)
                else:
                    for e in enemies[:]:
                        if b.rect.colliderect(e.rect):
                            e.hp -= 1
                            hit = True
                            for _ in range(6):
                                particles.append(Particle(e.x, e.y, RED))
                            if e.hp <= 0:
                                score += 20 if e.kind == "basic" else 50
                                if random.random() < 0.18:
                                    kind = random.choice(["shield", "rapid", "multi", "life"])
                                    powerups.append(PowerUp(e.x, e.y, kind))
                                enemies.remove(e)
                            break
                if hit and b in bullets:
                    bullets.remove(b)

            for eb in enemy_bullets[:]:
                if eb.rect.colliderect(player.rect):
                    enemy_bullets.remove(eb)
                    if player.shield <= 0:
                        player.lives -= 1
                        for _ in range(10):
                            particles.append(Particle(player.x + player.w/2, player.y, CYAN))
                        if player.lives <= 0:
                            running = False

            if boss is None:
                for e in enemies:
                    if e.rect.colliderect(player.rect) and player.shield <= 0:
                        player.lives -= 1
                        enemies.remove(e)
                        if player.lives <= 0:
                            running = False
                        break

            screen.fill(BLACK)
            draw_stars()
            for p in particles: p.draw()
            for b in bullets: b.draw()
            for eb in enemy_bullets: eb.draw()
            for pu in powerups: pu.draw()
            if boss:
                boss.draw()
            else:
                for e in enemies: e.draw()
            player.draw()

            hud = font.render(f"امتیاز: {score}   جون: {player.lives}   مرحله: {level}", True, WHITE)
            screen.blit(hud, (10, 10))
            if player.shield > 0:
                screen.blit(font.render("سپر فعال", True, PURPLE), (10, 40))

            pygame.display.flip()
            clock.tick(60)

        game_over_screen(score, win=False)


if __name__ == "__main__":
    main()
