from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites):
        super().__init__(groups)
        self.load_images()
        self.state,self.frame_index = "right", 0
        self.image = pygame.image.load(join('images','player','down','0.png')).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.position = pygame.math.Vector2(pos)
        self.hitbox = self.rect.inflate(-60,-90)
        

        self.direction = pygame.math.Vector2()
        self.speed = 500
        self.collision_sprites = collision_sprites
        self.max_health = 100
        self.health = self.max_health
        self.invulnerability_timer = 0

    def take_damage(self, amount):
        if self.invulnerability_timer > 0 or self.health <= 0:
            return False
        self.health = max(0, self.health - amount)
        self.invulnerability_timer = 0.75
        return True

    def load_images(self):
        self.frames = {"left": [], "right": [], "up": [], "down": []}
        for state in self.frames.keys():
            for folder_path, subfolders, file_names in walk(join('images','player', state)):
                if file_names:
                    for file_name in sorted(file_names, key=lambda name: int(name.split('.')[0])):
                        full_path = join(folder_path, file_name)
                        surf = pygame.image.load(full_path).convert_alpha()
                        self.frames[state].append(surf)
        




            
    def input(self):
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        self.direction.y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
        self.direction = self.direction.normalize() if self.direction else self.direction
    def move(self, dt):
        self.position.x += self.direction.x * self.speed * dt
        self.hitbox.centerx = round(self.position.x)
        self.collision("horizontal")
        self.rect.centerx = round(self.position.x)

        self.position.y += self.direction.y * self.speed * dt
        self.hitbox.centery = round(self.position.y)
        self.collision("vertical")
        self.rect.centery = round(self.position.y)

    def collision(self, direction):
        for sprite in self.collision_sprites:
            if self.hitbox.colliderect(sprite.rect):
                if direction == "horizontal":
                    if self.direction.x > 0:
                        self.hitbox.right = sprite.rect.left
                    elif self.direction.x < 0:
                        self.hitbox.left = sprite.rect.right
                    self.position.x = self.hitbox.centerx

                else:
                    if self.direction.y > 0:
                        self.hitbox.bottom = sprite.rect.top
                    elif self.direction.y < 0:
                        self.hitbox.top = sprite.rect.bottom
                    self.position.y = self.hitbox.centery
    def animate(self, dt):
        if self.direction.x > 0:
            self.state = "right"
        elif self.direction.x < 0:
            self.state = "left"
        elif self.direction.y > 0:
            self.state = "down"
        elif self.direction.y < 0:
            self.state = "up"
        else:
            self.frame_index = 0
            self.image = self.frames[self.state][int(self.frame_index)]
            return
        self.frame_index += 5 * dt
        self.image = self.frames[self.state][int(self.frame_index)% len(self.frames[self.state])]
    def update(self, dt):
        self.invulnerability_timer = max(0, self.invulnerability_timer - dt)
        self.input()
        self.move(dt)
        self.animate(dt)
