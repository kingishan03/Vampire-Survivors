from settings import *
from player import Player
from sprites import *
from random import choice
from pytmx.util_pygame import load_pygame
from groups import AllSprite

class Game:
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        pygame.display.set_caption("Vampire Survivors")
        self.clock=pygame.time.Clock()
        self.running = True
        self.game_over = False
        self.all_sprites = AllSprite()
        self.collision_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()
        self.coin_sprites = pygame.sprite.Group()
        self.coins = 0
        self.level = 1
        self.level_coin_progress = 0
        self.coins_required = 5
        self.super_power_charges = 0
        self.super_power_radius = 260
        self.power_effect_duration = 0.45
        self.power_effect_timer = 0
        self.shoot_timer = 0
        self.shoot_cooldown = 0.5
        self.font = pygame.font.Font(None, 32)
        self.title_font = pygame.font.Font(None, 72)
        self.shoot_sound = pygame.mixer.Sound(join('audio', 'shoot.wav'))
        self.impact_sound = pygame.mixer.Sound(join('audio', 'impact.ogg'))
        self.coin_sound = pygame.mixer.Sound(join('audio', 'impact.ogg'))
        self.shoot_sound.set_volume(0.45)
        self.impact_sound.set_volume(0.55)
        self.coin_sound.set_volume(0.3)
        pygame.mixer.music.load(join('audio', 'music.wav'))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)
        self.setup()

    def input(self, dt):
        self.shoot_timer = max(0, self.shoot_timer - dt)
        if pygame.mouse.get_pressed()[0] and self.shoot_timer == 0:
            self.shoot()
            self.shoot_timer = self.shoot_cooldown

    def shoot(self):
        self.gun.get_direction()
        Bullet(
            self.gun.rect.center,
            self.gun.player_direction,
            (self.all_sprites,),
            self.collision_sprites,
            self.enemy_sprites,
            (self.all_sprites, self.coin_sprites),
            self.impact_sound,
        )
        self.shoot_sound.play()

    def setup(self):
        map = load_pygame(join('data','maps', 'world.tmx'))
        self.enemy_spawn_points = []
        
        for x, y, image in map.get_layer_by_name('Ground').tiles():
            Sprite((x*TILE_SIZE,y*TILE_SIZE), image, self.all_sprites)
        for obj in map.get_layer_by_name('Objects'):
            CollisionSprite((obj.x, obj.y - obj.height), obj.image, (self.all_sprites, self.collision_sprites))
        for obj in map.get_layer_by_name('Collisions'):
            CollisionSprite((obj.x, obj.y), pygame.Surface((obj.width, obj.height)), self.collision_sprites)
        for y in range(64, map.height * TILE_SIZE - 64, 128):
            for x in range(64, map.width * TILE_SIZE - 64, 128):
                spawn_hitbox = pygame.Rect(0, 0, 96, 100)
                spawn_hitbox.center = (x, y)
                if not any(
                    spawn_hitbox.colliderect(obstacle.rect)
                    for obstacle in self.collision_sprites
                ):
                    self.enemy_spawn_points.append(pygame.Vector2(x, y))
        for obj in map.get_layer_by_name('Entities'):
            if obj.name == "Player":
                self.player = Player((obj.x, obj.y), self.all_sprites, self.collision_sprites)
            elif obj.name == "Enemy":
                Enemy(
                    (obj.x, obj.y),
                    self.player,
                    (self.all_sprites, self.enemy_sprites),
                    self.collision_sprites,
                    choice(("bat", "blob", "skeleton")),
                )
        self.gun = Gun(self.player, self.all_sprites)
    

    def spawn_enemy_wave(self):
        spawn_count = 100
        screen_margin = 80
        candidates = [
            pos
            for pos in self.enemy_spawn_points
            if (
                abs(pos.x - self.player.position.x) > WINDOW_WIDTH / 2 + screen_margin
                or abs(pos.y - self.player.position.y) > WINDOW_HEIGHT / 2 + screen_margin
            )
            and all(
                pos.distance_squared_to(enemy.position) > 128 ** 2
                for enemy in self.enemy_sprites
            )
        ]
        if len(candidates) < spawn_count:
            candidates = [
                pos
                for pos in self.enemy_spawn_points
                if all(
                    pos.distance_squared_to(enemy.position) > 96 ** 2
                    for enemy in self.enemy_sprites
                )
            ]

        for _ in range(spawn_count):
            if not candidates:
                candidates = self.enemy_spawn_points.copy()
            pos = choice(candidates)
            candidates.remove(pos)
            Enemy(
                pos,
                self.player,
                (self.all_sprites, self.enemy_sprites),
                self.collision_sprites,
                choice(("bat", "blob", "skeleton")),
            )

    def restart(self):
        self.all_sprites.empty()
        self.collision_sprites.empty()
        self.enemy_sprites.empty()
        self.coin_sprites.empty()
        self.coins = 0
        self.level = 1
        self.level_coin_progress = 0
        self.coins_required = 5
        self.super_power_charges = 0
        self.power_effect_timer = 0
        self.shoot_timer = 0
        self.game_over = False
        self.setup()

    def use_super_power(self):
        if self.super_power_charges <= 0 or self.game_over:
            return 0

        self.super_power_charges -= 1
        self.power_effect_timer = self.power_effect_duration
        defeated = 0
        radius_squared = self.super_power_radius ** 2
        for enemy in self.enemy_sprites.sprites():
            if enemy.position.distance_squared_to(self.player.position) <= radius_squared:
                Coin(enemy.position, (self.all_sprites, self.coin_sprites))
                enemy.kill()
                defeated += 1

        self.impact_sound.play()
        return defeated

    def update_combat(self):
        for coin in self.coin_sprites.sprites():
            if self.player.hitbox.colliderect(coin.rect):
                self.coins += coin.value
                self.level_coin_progress += coin.value
                coin.kill()
                self.coin_sound.play()
                while self.level_coin_progress >= self.coins_required:
                    self.level_coin_progress -= self.coins_required
                    self.level += 1
                    self.super_power_charges += 1
                    self.coins_required = self.level * 5
                    self.spawn_enemy_wave()
                    self.coin_sound.play()

        for enemy in self.enemy_sprites.sprites():
            if self.player.hitbox.colliderect(enemy.hitbox):
                if self.player.take_damage(20):
                    self.impact_sound.play()
                break

        if self.player.health <= 0:
            self.game_over = True

    def draw_hud(self):
        bar_rect = pygame.Rect(24, 24, 240, 26)
        pygame.draw.rect(self.display_surface, (55, 39, 43), bar_rect, border_radius=5)
        health_width = round(bar_rect.width * self.player.health / self.player.max_health)
        if health_width:
            color = (78, 195, 91) if self.player.health > 30 else (220, 65, 65)
            health_rect = pygame.Rect(bar_rect.x, bar_rect.y, health_width, bar_rect.height)
            pygame.draw.rect(self.display_surface, color, health_rect, border_radius=5)
        pygame.draw.rect(self.display_surface, (245, 235, 205), bar_rect, 2, border_radius=5)
        health_text = self.font.render(
            f"HP {self.player.health}/{self.player.max_health}", True, (255, 255, 255)
        )
        self.display_surface.blit(health_text, (24, 58))
        pygame.draw.circle(self.display_surface, (255, 205, 48), (35, 104), 10)
        coin_text = self.font.render(str(self.coins), True, (255, 255, 255))
        self.display_surface.blit(coin_text, (54, 91))
        level_text = self.font.render(
            f"Level {self.level}  Coins {self.level_coin_progress}/{self.coins_required}",
            True,
            (255, 255, 255),
        )
        power_text = self.font.render(
            f"Super powers: {self.super_power_charges} (Space)",
            True,
            (255, 235, 150),
        )
        self.display_surface.blit(level_text, (24, 126))
        self.display_surface.blit(power_text, (24, 160))

        if self.power_effect_timer > 0:
            progress = 1 - self.power_effect_timer / self.power_effect_duration
            radius = round(self.super_power_radius * progress)
            center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
            pygame.draw.circle(self.display_surface, (115, 220, 255), center, radius, 5)

        if self.game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 165))
            self.display_surface.blit(overlay, (0, 0))
            title = self.title_font.render("GAME OVER", True, (255, 235, 220))
            prompt = self.font.render("Press R to restart", True, (255, 255, 255))
            self.display_surface.blit(title, title.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 30)))
            self.display_surface.blit(prompt, prompt.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + 25)))
           
    def run(self):

        while self.running:
            dt = self.clock.tick() / 1000 
            for event in pygame.event.get():
                 
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and self.game_over:
                        self.restart()
                    elif event.key == pygame.K_SPACE and not self.game_over:
                        self.use_super_power()
            self.power_effect_timer = max(0, self.power_effect_timer - dt)
            if not self.game_over:
                self.input(dt)
                self.all_sprites.update(dt)
                self.update_combat()
            self.display_surface.fill("black")
            self.all_sprites.draw(self.player.rect.center)
            self.draw_hud()
            pygame.display.update()

        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()