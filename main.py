import pygame
import random
import math

# --- Initialization ---
pygame.init()

# --- Config ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PROJECT X: X-WARS (SHOOTER) 🚀💥")
clock = pygame.time.Clock()
FPS = 60

# Colors (Neon Theme)
BG_COLOR = (5, 5, 10)
CYAN = (0, 255, 255)
RED = (255, 50, 50)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)

# Fonts
font = pygame.font.SysFont("arial", 20, bold=True)
big_font = pygame.font.SysFont("arial", 60, bold=True)

# --- Classes ---

class Player:
    def __init__(self):
        self.width = 50
        self.height = 50
        self.x = WIDTH // 2 - 25
        self.y = HEIGHT - 80
        self.speed = 7
        self.hp = 100
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0: self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width: self.x += self.speed
        self.rect.x = self.x

    def draw(self, surface):
        # Draw Ship
        pygame.draw.polygon(surface, CYAN, [(self.x+25, self.y), (self.x, self.y+50), (self.x+50, self.y+50)])
        # Engine Flame
        pygame.draw.circle(surface, (0, 100, 255), (self.x+25, self.y+55), random.randint(5, 10))
        # Health Bar
        pygame.draw.rect(surface, RED, (self.x, self.y + 60, 50, 5))
        pygame.draw.rect(surface, (0, 255, 0), (self.x, self.y + 60, 50 * (self.hp/100), 5))

class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x + 22, y, 6, 15)
        self.speed = -15 # Fast bullets

    def move(self):
        self.rect.y += self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, YELLOW, self.rect)
        # Glow
        pygame.draw.rect(surface, (255, 255, 200), (self.rect.x-2, self.rect.y-2, 10, 20), 1)

class Enemy:
    def __init__(self):
        self.size = random.randint(40, 60)
        self.x = random.randint(0, WIDTH - self.size)
        self.y = -self.size
        self.speed = random.randint(3, 6)
        self.rect = pygame.Rect(self.x, self.y, self.size, self.size)
        self.angle = 0

    def move(self):
        self.y += self.speed
        self.rect.y = self.y
        self.angle += 5 

    def draw(self, surface):
        # Rotating X logic
        surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.line(surf, RED, (0,0), (self.size, self.size), 8)
        pygame.draw.line(surf, RED, (self.size, 0), (0, self.size), 8)
        rot_surf = pygame.transform.rotate(surf, self.angle)
        new_rect = rot_surf.get_rect(center=self.rect.center)
        surface.blit(rot_surf, new_rect.topleft)

class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = random.randint(4, 8)
        self.life = 20
        angle = random.uniform(0, 6.28)
        speed = random.uniform(2, 5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def move(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size -= 0.2

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, (255, random.randint(100, 200), 0), (int(self.x), int(self.y)), int(self.size))

# --- Game Loop ---
def game_loop():
    player = Player()
    bullets = []
    enemies = []
    particles = []
    
    score = 0
    spawn_timer = 0
    game_over = False

    while True:
        clock.tick(FPS)
        screen.fill(BG_COLOR)
        
        # Grid
        for i in range(0, HEIGHT, 80): pygame.draw.line(screen, (20, 20, 40), (0, i), (WIDTH, i))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); return
            
            if not game_over:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        bullets.append(Bullet(player.x, player.y))

            if game_over and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r: game_loop(); return

        if not game_over:
            keys = pygame.key.get_pressed()
            player.move(keys)

            # Spawning
            spawn_timer += 1
            if spawn_timer > 30: # Faster spawn
                enemies.append(Enemy())
                spawn_timer = 0

            # Bullets
            for b in bullets[:]:
                b.move()
                b.draw(screen)
                if b.rect.y < 0: bullets.remove(b)

            # Enemies
            for e in enemies[:]:
                e.move()
                e.draw(screen)
                
                # Collision: Bullet hitting Enemy
                for b in bullets[:]:
                    if e.rect.colliderect(b.rect):
                        # BOOM!
                        for _ in range(10): particles.append(Particle(e.rect.centerx, e.rect.centery))
                        if e in enemies: enemies.remove(e)
                        if b in bullets: bullets.remove(b)
                        score += 50
                        break
                
                # Collision: Enemy hitting Player
                if e.rect.colliderect(player.rect):
                    player.hp -= 20
                    for _ in range(10): particles.append(Particle(player.x+25, player.y+25))
                    enemies.remove(e)
                    if player.hp <= 0: game_over = True
                
                if e.y > HEIGHT: enemies.remove(e)

            # Particles
            for p in particles[:]:
                p.move()
                p.draw(screen)
                if p.life <= 0: particles.remove(p)

            player.draw(screen)
            
            # Score
            score_text = font.render(f"SCORE: {score}", True, WHITE)
            screen.blit(score_text, (10, 10))
            
            # Instructions
            inst_text = font.render("[SPACE] to Shoot  |  [ARROWS] to Move", True, (150, 150, 150))
            screen.blit(inst_text, (WIDTH//2 - 150, HEIGHT - 30))

        else:
            # Game Over
            over_text = big_font.render("GAME OVER", True, RED)
            score_text = font.render(f"Final Score: {score}", True, WHITE)
            restart_text = font.render("Press 'R' to Restart", True, CYAN)
            
            screen.blit(over_text, (WIDTH//2 - 150, HEIGHT//2 - 50))
            screen.blit(score_text, (WIDTH//2 - 60, HEIGHT//2 + 20))
            screen.blit(restart_text, (WIDTH//2 - 80, HEIGHT//2 + 60))

        pygame.display.update()

if __name__ == "__main__":
    game_loop()