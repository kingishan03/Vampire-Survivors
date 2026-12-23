from settings import *
class Sprite(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(topleft=pos)
        self.ground = True

class CollisionSprite(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft=pos)


class Coin(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(*groups)
        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (117, 69, 13), (12, 12), 11)
        pygame.draw.circle(self.image, (255, 205, 48), (12, 12), 9)
        pygame.draw.circle(self.image, (255, 239, 143), (9, 8), 3)
        self.rect = self.image.get_rect(center=pos)
        self.value = 1


class Enemy(pygame.sprite.Sprite):
    animations = {}

    def __init__(self, pos, player, groups, collision_sprites, enemy_type):
        super().__init__(*groups)
        if enemy_type not in ("bat", "blob", "skeleton"):
            raise ValueError(f"Unknown enemy type: {enemy_type}")

        if enemy_type not in self.animations:
            folder = join("images", "enemies", enemy_type)
            file_names = next(walk(folder))[2]
            self.animations[enemy_type] = [
                pygame.image.load(join(folder, file_name)).convert_alpha()
                for file_name in sorted(
                    (name for name in file_names if name.endswith(".png")),
                    key=lambda name: int(name.split(".")[0]),
                )
            ]

        self.frames = self.animations[enemy_type]
        self.frame_index = 0
        self.animation_speed = 7
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=pos)
        self.hitbox = self.rect.inflate(-40, -20)
        self.position = pygame.Vector2(pos)
        self.player = player
        self.collision_sprites = collision_sprites
        self.speed = 120
        self.direction = pygame.Vector2()

    def move(self, dt):
        self.direction = self.player.position - self.position
        if self.direction.length_squared():
            self.direction = self.direction.normalize()

        self.position.x += self.direction.x * self.speed * dt
        self.hitbox.centerx = round(self.position.x)
        for sprite in self.collision_sprites:
            if self.hitbox.colliderect(sprite.rect):
                if self.direction.x > 0:
                    self.hitbox.right = sprite.rect.left
                elif self.direction.x < 0:
                    self.hitbox.left = sprite.rect.right
                self.position.x = self.hitbox.centerx

        self.position.y += self.direction.y * self.speed * dt
        self.hitbox.centery = round(self.position.y)
        for sprite in self.collision_sprites:
            if self.hitbox.colliderect(sprite.rect):
                if self.direction.y > 0:
                    self.hitbox.bottom = sprite.rect.top
                elif self.direction.y < 0:
                    self.hitbox.top = sprite.rect.bottom
                self.position.y = self.hitbox.centery

        self.rect.center = round(self.position.x), round(self.position.y)

    def animate(self, dt):
        self.frame_index = (self.frame_index + self.animation_speed * dt) % len(self.frames)
        frame = self.frames[int(self.frame_index)]
        self.image = pygame.transform.flip(frame, self.direction.x < 0, False)
        self.rect = self.image.get_rect(center=self.position)

    def update(self, dt):
        self.move(dt)
        self.animate(dt)


class Gun(pygame.sprite.Sprite):
    def __init__(self, player, groups):
        self.player = player
        self.distance = 80
        self.player_direction = pygame.math.Vector2(1, 0)

        super().__init__(groups)
        self.gun_surf = pygame.image.load(join('images', 'gun', 'gun.png')).convert_alpha()
        self.image = self.gun_surf
        self.rect = self.image.get_frect(center=self.player.rect.center + self.player_direction * self.distance)

    def get_direction(self):
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        player_screen_pos = pygame.Vector2(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
        direction = mouse_pos - player_screen_pos
        if direction.length_squared():
            self.player_direction = direction.normalize()

    def update(self, _):
        self.get_direction()
        angle = self.player_direction.as_polar()[1]
        self.image = pygame.transform.rotate(self.gun_surf, -angle)
        self.rect = self.image.get_frect(
            center=self.player.rect.center + self.player_direction * self.distance
        )


class Bullet(pygame.sprite.Sprite):
    def __init__(
        self, pos, direction, groups, collision_sprites, enemy_sprites, coin_groups, impact_sound
    ):
        super().__init__(*groups)
        self.image = pygame.image.load(join('images', 'gun', 'bullet.png')).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.position = pygame.Vector2(pos)
        self.direction = pygame.Vector2(direction).normalize()
        self.speed = 900
        self.lifetime = 2
        self.collision_sprites = collision_sprites
        self.enemy_sprites = enemy_sprites
        self.coin_groups = coin_groups
        self.impact_sound = impact_sound

    def update(self, dt):
        self.position += self.direction * self.speed * dt
        self.rect.center = round(self.position.x), round(self.position.y)
        self.lifetime -= dt

        if self.lifetime <= 0:
            self.kill()
            return

        if any(self.rect.colliderect(sprite.rect) for sprite in self.collision_sprites):
            self.kill()
            return

        enemy = pygame.sprite.spritecollideany(self, self.enemy_sprites)
        if enemy:
            Coin(enemy.position, self.coin_groups)
            enemy.kill()
            self.impact_sound.play()
            self.kill()



    