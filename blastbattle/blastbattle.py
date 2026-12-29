from collections import deque
from dataclasses import dataclass
from enum import IntEnum

import pyxel
from platformer import Platformer

SCREEN_HEIGHT = 120
SCREEN_WIDTH = 160

METEOR_SCORE = 10
ENEMY_SCORE = 50
BOSS_SCORE = 500


class MusicBank:
    INTRO_MUSIC = 0
    GAME_MUSIC = 1


class SoundBank:
    SHIP_DAMAGE_SOUND = 0
    INTRO_MUSIC_SOUND = 1
    METEOR_DAMAGE_SOUND = 2
    SHOOT_SOUND = 4


class Collider:
    IMG: int
    IMG_ORIGIN_X: int
    IMG_ORIGIN_Y: int
    WIDTH: int
    HEIGHT: int
    SPEED: int

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.is_alive = True

    def draw(self):
        pyxel.blt(
            self.x,
            self.y,
            self.IMG,
            self.IMG_ORIGIN_X,
            self.IMG_ORIGIN_Y,
            self.WIDTH,
            self.HEIGHT,
        )

    def is_collide(self, other: Collider):
        return (
            self.x < other.x + other.WIDTH
            and self.x + self.WIDTH > other.x
            and self.y < other.y + other.HEIGHT
            and self.y + self.HEIGHT > other.y
        )


class Boss(Collider):
    IMG = 0
    IMG_ORIGIN_X = 32
    IMG_ORIGIN_Y = 0
    WIDTH = 5
    HEIGHT = 10
    SPEED = 3
    MAX_HEALTH = 50

    def __init__(self):
        super().__init__(x=pyxel.width / 2 - self.WIDTH / 2, y=40)
        self.go_right = pyxel.rndi(0, 1) == 1
        self.go_up = pyxel.rndi(0, 1) == 1
        self.upper_bound = self.y - 5
        self.lower_bound = self.y + 5
        self.health = self.MAX_HEALTH

    def update(self):
        self.x += self.SPEED if self.go_right else -1 * self.SPEED
        self.x = max(0, min(pyxel.width - self.WIDTH, self.x))
        if self.x == 0:
            self.go_right = True
        elif self.x == pyxel.width - self.WIDTH:
            self.go_right = False

        if self.y < self.upper_bound:
            self.go_up = False
        if self.y > self.lower_bound:
            self.go_up = True

        if self.go_up:
            self.y -= 1
        else:
            self.y += 1

    def draw(self):
        super().draw()

        health_bar_image_x = self.x - 4
        health_bar_image_y = self.y - 8
        health_bar_image_width = 13
        pyxel.blt(
            health_bar_image_x, health_bar_image_y, 0, 16, 1, health_bar_image_width, 4
        )

        health_bar_total_width = 9
        health_lost_width = (
            health_bar_total_width * (self.MAX_HEALTH - self.health) / self.MAX_HEALTH
        )
        health_lost_x = health_bar_image_x + health_bar_image_width - health_lost_width
        health_lost_y = health_bar_image_y + 1
        if health_lost_width:
            pyxel.rect(int(health_lost_x), health_lost_y, int(health_lost_width), 2, 0)

        pyxel.text(self.x - 5, self.y - 15, "BOSS", 7)
        # pyxel.text(self.x - 5, self.y - 15, str(self.health), 7)


class Enemy(Collider):
    IMG = 0
    IMG_ORIGIN_X = 8
    IMG_ORIGIN_Y = 19
    WIDTH = 3
    HEIGHT = 3
    SPEED = 3

    ENEMY_HEALTH = 2

    def __init__(self):
        super().__init__(
            x=pyxel.width / 2 - self.WIDTH / 2,
            y=40,
        )
        self.go_right = pyxel.rndi(0, 1) == 1
        self.health = self.ENEMY_HEALTH

    def update(self):
        self.x += self.SPEED if self.go_right else -1 * self.SPEED
        self.x = max(0, min(pyxel.width - self.WIDTH, self.x))
        if self.x == 0:
            self.go_right = True
        elif self.x == pyxel.width - self.WIDTH:
            self.go_right = False

    def draw(self):
        super().draw()
        # pyxel.text(
        #     self.x,
        #     self.y - 5,
        #     str(self.health),
        #     7,
        # )
        pyxel.blt(self.x - 3, self.y - 5, 0, 8, 13, 8, 1)
        if self.health == 1:
            pyxel.rect(self.x + 1, self.y - 5, 4, 1, 13)


class Star:
    WIDTH = 1
    HEIGHT = 1

    class StarType(IntEnum):
        FAR = 1
        CLOSER = 2
        CLOSEST = 3

    def __init__(self, x: int, y: int, distance: Star.StarType):
        self.x = x
        self.y = y
        self.is_alive = True
        if distance == Star.StarType.FAR:
            self.speed = 1
            self.color = 1
        elif distance == Star.StarType.CLOSER:
            self.speed = 2
            self.color = 5
        elif distance == Star.StarType.CLOSEST:
            self.speed = 3
            self.color = 12

    def update(self):
        self.y += self.speed

        if self.y > pyxel.height:
            self.is_alive = False

    def draw(self):
        pyxel.rect(self.x, self.y, self.WIDTH, self.HEIGHT, self.color)


class Planet:
    class PlanetType:
        DAPHNE = 1
        MARI = 2

    def __init__(self, x: int, y: int, name: int):
        self.x = x
        self.y = y
        if name == Planet.PlanetType.DAPHNE:
            self.color = 14
            self.speed = 3
            self.radius = 4
        elif name == Planet.PlanetType.MARI:
            self.color = 2
            self.speed = 3
            self.radius = 4

    def update(self):
        self.y += self.speed

    def draw(self):
        pyxel.circ(self.x, self.y, self.radius, self.color)


class Coin(Collider):
    IMG = 0
    IMG_ORIGIN_X = 8
    IMG_ORIGIN_Y = 8
    WIDTH = 2
    HEIGHT = 2
    SPEED = 4

    def __init__(self):
        starting_position = pyxel.rndi(1, 3)
        if starting_position == 1:
            self.x = pyxel.width / 16
        elif starting_position == 2:
            self.x = pyxel.width / 2 - self.WIDTH / 2
        else:
            self.x = pyxel.width - self.WIDTH - pyxel.width / 16
        self.y = 0 - self.HEIGHT
        self.is_collected = False
        super().__init__(x=self.x, y=self.y)

    def update(self):
        self.y += self.SPEED
        if self.y > pyxel.height:
            self.is_alive = False

    def draw(self):
        super().draw()
        if self.is_collected:
            pass
            # TODO: create code for collecting coins


class Present(Collider):
    IMG = 0
    IMG_ORIGIN_X = 40
    IMG_ORIGIN_Y = 0
    WIDTH = 8
    HEIGHT = 8
    SPEED = 2

    def __init__(self):
        starting_position = pyxel.rndi(1, 3)
        if starting_position == 1:
            self.x = pyxel.width / 16
        elif starting_position == 2:
            self.x = pyxel.width / 2 - self.WIDTH / 2
        else:
            self.x = pyxel.width - self.WIDTH - pyxel.width / 16
        self.y = 0 - self.HEIGHT
        self.is_collected = False
        super().__init__(x=self.x, y=self.y)

    def update(self):
        if self.is_collected:
            self.IMG_ORIGIN_Y = 8
        else:
            self.IMG_ORIGIN_Y = 0

        self.y += self.SPEED
        if self.y > pyxel.height:
            self.is_alive = False


class Background:
    MARGIN = 5
    LANES = 15
    DENSITY = 15

    def __init__(self):
        self.stars = []
        self.planets = []

    def update(self):
        for planet in self.planets:
            planet.update()

        for star in self.stars:
            star.update()
            if not star.is_alive:
                self.stars.remove(star)

        if pyxel.frame_count % int(60 / self.DENSITY) == 0:
            lane = pyxel.rndi(0, self.LANES - 1)
            d = (pyxel.width - 2 * self.MARGIN) / (self.LANES - 1)
            x = self.MARGIN + lane * d
            y = 0

            if pyxel.rndi(1, 100) == 1:
                self.planets.append(Planet(x, y, pyxel.rndi(1, 2)))
            else:
                distance_random = pyxel.rndi(1, 100)
                if distance_random <= 50:
                    distance = Star.StarType.FAR
                elif distance_random < 85:
                    distance = Star.StarType.CLOSER
                else:
                    distance = Star.StarType.CLOSEST

                self.stars.append(Star(x, y, distance))

    def draw(self):
        for star in self.stars:
            star.draw()
        for planet in self.planets:
            planet.draw()


class Ship(Collider):
    IMG = 0
    IMG_ORIGIN_X = 8
    IMG_ORIGIN_Y = 16
    WIDTH = 3
    HEIGHT = 3
    SPEED = 2

    def __init__(self):
        super().__init__(
            x=pyxel.width / 2 - self.WIDTH / 2,
            y=pyxel.height - self.HEIGHT - pyxel.height / 12,
        )

    def update(self):
        if pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_LEFT):
            self.x -= self.SPEED
        if pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_RIGHT):
            self.x += self.SPEED
        self.x = max(0, min(self.x, pyxel.width - self.WIDTH))


class ExplodedMeteorPiece(Collider):
    LEFT = 0
    RIGHT = 1
    IMG = 0
    IMG_ORIGIN_X = 16
    IMG_ORIGIN_Y = 8
    WIDTH = 8
    HEIGHT = 8
    SPEED = 2

    def __init__(self, direction):
        self.direction = direction
        if self.direction == self.RIGHT:
            self.IMG_ORIGIN_X = 24
        super().__init__(x=200, y=200)

    def update(self):
        if self.direction == self.LEFT:
            self.x -= self.SPEED
        elif self.direction == self.RIGHT:
            self.x += self.SPEED

        if self.x < 0 or self.x > pyxel.width:
            self.is_alive = False


class Meteor(Collider):
    IMG = 0
    IMG_ORIGIN_X = 1
    IMG_ORIGIN_Y = 8
    WIDTH = 6
    HEIGHT = 9
    SPEED = 2

    def __init__(self):
        starting_position = pyxel.rndi(1, 3)
        if starting_position == 1:
            self.x = pyxel.width / 16
        elif starting_position == 2:
            self.x = pyxel.width / 2 - self.WIDTH / 2
        else:
            self.x = pyxel.width - self.WIDTH - pyxel.width / 16
        self.y = 0 - self.HEIGHT
        self.is_exploded = False
        super().__init__(x=self.x, y=self.y)

    def update(self):
        self.y += self.SPEED
        if self.y > pyxel.height:
            self.is_alive = False

    def draw(self):
        super().draw()
        if self.is_exploded:
            pyxel.rect(self.x, self.y, 1, 1, 6)


class Bullet(Collider):
    WIDTH = 1
    HEIGHT = 2
    SPEED = 1
    COLOR = 8
    ENEMY_COLOR = 7
    UP = 0
    DOWN = 1

    def __init__(self, x: int, y: int, color: int, direction: int, height: int):
        super().__init__(x, y)
        self.color = color
        self.direction = direction
        self.HEIGHT = height

    def draw(self):
        pyxel.rect(self.x, self.y, self.WIDTH, self.HEIGHT, self.color)

    def update(self):
        if self.direction == self.UP:
            self.y -= self.SPEED
        else:
            self.y += self.SPEED
        if self.y < 0 or self.y == pyxel.height / 4 or self.y > pyxel.height:
            self.is_alive = False


class Sparkle(Collider):
    IMG = 0
    IMG_ORIGIN_X = 11
    IMG_ORIGIN_Y = 16
    HEIGHT = 3
    WIDTH = 3


class Explosion(Collider):
    IMG = 0
    IMG_ORIGIN_X = 8
    IMG_ORIGIN_Y = 0
    WIDTH = 7
    HEIGHT = 7
    DURATION = 50

    def __init__(self, x, y):
        super().__init__(x - self.WIDTH / 2, y - self.HEIGHT / 2)
        self.time = 0

    def update(self):
        self.time += 1
        if self.time > self.DURATION:
            self.is_alive = False

    def draw(self):
        super().draw()

        if self.time % 16 > 4:
            Sparkle(self.x - 4, self.y + 2).draw()
            Sparkle(self.x + 2, self.y - 4).draw()
            Sparkle(self.x + self.WIDTH + 1, self.y + 2).draw()
            Sparkle(self.x + 2, self.y + self.HEIGHT + 1).draw()


@dataclass
class Options:
    rapid_fire: bool = False

    def update(self):
        if pyxel.btnp(pyxel.KEY_LEFT) or pyxel.btnp(pyxel.KEY_RIGHT):
            self.rapid_fire = not self.rapid_fire

        if pyxel.btnp(pyxel.KEY_RETURN):
            return True

    def draw(self):
        rapid_fire_text = f"Rapid Fire: {'Yes' if self.rapid_fire else 'No'}"
        character_width = 4
        pyxel.text(
            pyxel.width / 2 - (len(rapid_fire_text) * character_width) / 2,
            pyxel.height / 3,
            rapid_fire_text,
            7,
        )


class App:
    DEFENSE_SHIELD = 0
    ATTACK_UP = 1
    WOODEN_AXE = 2
    STONE_AXE = 3
    IRON_AXE = 4
    EMERALD_AXE = 5
    DIAMOND_AXE = 6

    ENEMY_GEN_WAIT = 5

    class Screen(IntEnum):
        TITLE = 0
        PLAY = 1
        GAME_OVER = 2
        OPTIONS = 3
        PLATFORMER = 4

    def reset(self):
        self.lives = 6
        self.score = 0
        self.ship = Ship()
        self.meteor = Meteor()
        self.left_meteor_piece = ExplodedMeteorPiece(direction=ExplodedMeteorPiece.LEFT)
        self.right_meteor_piece = ExplodedMeteorPiece(
            direction=ExplodedMeteorPiece.RIGHT
        )
        self.bullets = []
        self.enemy_bullets = []
        self.explosions = []
        self.coins = []
        self.presents = []
        self.inventory = set()
        self.enemies = []
        self.enemy_deque = deque()
        self.bosses = []
        self.wave = 1
        self.new_wave()

    def __init__(self):
        pyxel.init(SCREEN_WIDTH, SCREEN_HEIGHT)
        pyxel.load("blastbattle.pyxres")
        # self.screen = App.Screen.TITLE
        self.screen = App.Screen.PLATFORMER
        self.background = Background()
        self.intro_music_played = False
        self.platformer = Platformer()
        self.options = Options()
        pyxel.run(self.update, self.draw)

    def new_wave(self):
        if self.wave > 5:
            self.bosses = [Boss()]
        else:
            for i in range(self.wave):
                self.enemy_deque.append(Enemy())
            self.wave += 1

    def attack_damage(self):
        attack = 1
        if self.ATTACK_UP in self.inventory:
            attack += 1
        if self.WOODEN_AXE in self.inventory:
            attack += 1
        if self.STONE_AXE in self.inventory:
            attack += 2
        if self.IRON_AXE in self.inventory:
            attack += 3
        if self.EMERALD_AXE in self.inventory:
            attack += 4
        if self.DIAMOND_AXE in self.inventory:
            attack += 5
        return attack

    def detect_collisions(self):
        for bullet in self.enemy_bullets:
            if bullet.is_alive and bullet.is_collide(self.ship):
                if self.DEFENSE_SHIELD in self.inventory:
                    self.inventory.remove(self.DEFENSE_SHIELD)
                else:
                    self.lives -= 1
                pyxel.play(0, SoundBank.SHIP_DAMAGE_SOUND)
                bullet.is_alive = False

        for bullet in self.bullets:
            for enemy in self.enemies:
                if enemy.is_alive and enemy.is_collide(bullet):
                    enemy.health -= self.attack_damage()
                    if enemy.health <= 0:
                        enemy.is_alive = False
                        self.enemies.remove(enemy)
                        self.explosions.append(Explosion(bullet.x, bullet.y))
                        self.score += ENEMY_SCORE
                        if len(self.enemies) == 0:
                            self.new_wave()
            for boss in self.bosses:
                if boss.is_alive and boss.is_collide(bullet):
                    boss.health -= self.attack_damage()
                    if boss.health <= 0:
                        boss.is_alive = False
                        self.bosses.remove(boss)
                        self.explosions.append(Explosion(bullet.x, bullet.y))
                        self.score += BOSS_SCORE
                        # if len(self.enemies) == 0:
                        #     self.new_wave()
            if not self.meteor.is_exploded and self.meteor.is_collide(bullet):
                self.explosions.append(Explosion(bullet.x, bullet.y))
                self.meteor.is_exploded = True
                self.bullets.remove(bullet)
                self.score += METEOR_SCORE
                pyxel.play(0, SoundBank.METEOR_DAMAGE_SOUND)
                self.left_meteor_piece.is_alive = True
                self.right_meteor_piece.is_alive = True
                self.left_meteor_piece.x = self.meteor.x
                self.left_meteor_piece.y = self.meteor.y
                self.right_meteor_piece.x = self.meteor.x
                self.right_meteor_piece.y = self.meteor.y
                self.meteor.is_alive = False

        if not self.meteor.is_exploded and self.meteor.is_collide(self.ship):
            if self.DEFENSE_SHIELD in self.inventory:
                self.inventory.remove(self.DEFENSE_SHIELD)
            else:
                self.lives -= 1
            # self.score -= METEOR_SCORE
            pyxel.play(0, SoundBank.SHIP_DAMAGE_SOUND)
            self.meteor.is_exploded = True

        for present in self.presents:
            if not present.is_collected and present.is_collide(self.ship):
                present.is_collected = True
                choose_new = {
                    self.DEFENSE_SHIELD,
                    self.ATTACK_UP,
                    self.WOODEN_AXE,
                    self.STONE_AXE,
                    self.IRON_AXE,
                    self.EMERALD_AXE,
                    self.DIAMOND_AXE,
                } - self.inventory
                if len(choose_new) > 0:
                    self.inventory.add(
                        list(choose_new)[pyxel.rndi(0, len(choose_new) - 1)]
                    )
                    self.score += 50
                else:
                    self.score += 100

    def update_title(self):
        if not self.intro_music_played:
            pyxel.playm(msc=MusicBank.INTRO_MUSIC, sec=0, loop=False)
            self.intro_music_played = True
        if pyxel.btn(pyxel.KEY_SPACE) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_A):
            # pyxel.stop()
            self.reset()
            self.screen = App.Screen.PLAY
            pyxel.playm(msc=MusicBank.GAME_MUSIC, sec=0, loop=True)
        elif pyxel.btn(pyxel.KEY_O):
            self.screen = App.Screen.OPTIONS

    def update_play(self):
        self.ship.update()

        if (
            self.options.rapid_fire
            and (pyxel.btn(pyxel.KEY_SPACE) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_A))
        ) or (
            (not self.options.rapid_fire)
            and (pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_A))
        ):
            self.bullets.append(
                Bullet(self.ship.x + 1, self.ship.y - 1, Bullet.COLOR, Bullet.UP, 1)
            )
            pyxel.play(0, SoundBank.SHOOT_SOUND)

        if not self.meteor.is_alive:
            self.meteor = Meteor()
        else:
            self.meteor.update()

        if not self.left_meteor_piece.is_alive:
            self.left_meteor_piece = ExplodedMeteorPiece(
                direction=ExplodedMeteorPiece.LEFT
            )
        else:
            self.left_meteor_piece.update()

        if not self.right_meteor_piece.is_alive:
            self.right_meteor_piece = ExplodedMeteorPiece(
                direction=ExplodedMeteorPiece.RIGHT
            )
        else:
            self.right_meteor_piece.update()

        for enemy in self.enemies:
            enemy.update()
            # fire_bullet = pyxel.rndf(0, 1) > 0.9
            fire_bullet = abs(enemy.x - self.ship.x) <= 2
            if fire_bullet:
                self.enemy_bullets.append(
                    Bullet(enemy.x, enemy.y + 1, Bullet.ENEMY_COLOR, Bullet.DOWN, 2)
                )

        for boss in self.bosses:
            boss.update()
            fire_bullet = pyxel.rndf(0, 1) > 0.9
            if fire_bullet:
                self.enemy_bullets.append(
                    Bullet(boss.x, boss.y + 5, Bullet.ENEMY_COLOR, Bullet.DOWN, 2)
                )

        for bullet in self.bullets:
            bullet.update()
            if not bullet.is_alive:
                self.explosions.append(Explosion(bullet.x, bullet.y))
                self.bullets.remove(bullet)

        for bullet in self.enemy_bullets:
            bullet.update()
            if not bullet.is_alive:
                self.explosions.append(Explosion(bullet.x, bullet.y))
                self.enemy_bullets.remove(bullet)

        create_coin = pyxel.rndf(0, 1) > 0.9
        if create_coin:
            self.coins.append(Coin())

        for coin in self.coins:
            coin.update()

        # create_present = pyxel.rndf(0, 1) > 0.999
        create_present = pyxel.rndf(0, 1) > 0.999
        if create_present:
            self.presents.append(Present())

        for present in self.presents:
            present.update()

        self.detect_collisions()

        for explosion in self.explosions:
            explosion.update()
            if not explosion.is_alive:
                self.explosions.remove(explosion)

        if pyxel.frame_count % self.ENEMY_GEN_WAIT == 0 and self.enemy_deque:
            self.enemies.append(self.enemy_deque.pop())

        if self.lives <= 0 or pyxel.btnp(pyxel.KEY_T):
            self.screen = App.Screen.TITLE

    def update(self):
        if pyxel.btnp(pyxel.KEY_Q) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_START):
            pyxel.quit()

        self.background.update()
        if self.screen == App.Screen.TITLE:
            self.update_title()
        elif self.screen == App.Screen.PLAY:
            self.update_play()
        elif self.screen == App.Screen.OPTIONS and self.options.update():
            self.screen = App.Screen.TITLE
        elif self.screen == App.Screen.PLATFORMER:
            self.platformer.update()

    def draw_title(self):
        title = "Blast Battle"
        directions = "Press SPACEBAR to Play"
        options = "Press O for Options"
        character_width = 4
        pyxel.text(
            pyxel.width / 2 - (len(title) * character_width) / 2,
            pyxel.height / 3,
            title,
            7,
        )

        pyxel.text(
            pyxel.width / 2 - (len(directions) * character_width) / 2,
            2 * pyxel.height / 3,
            directions,
            7,
        )

        pyxel.text(
            pyxel.width / 2 - (len(options) * character_width) / 2,
            5 * pyxel.height / 6,
            options,
            7,
        )

    def draw_play(self):
        self.ship.draw()
        for bullet in self.bullets:
            bullet.draw()

        for bullet in self.enemy_bullets:
            bullet.draw()

        if self.meteor.is_alive:
            self.meteor.draw()

        if self.left_meteor_piece.is_alive:
            self.left_meteor_piece.draw()

        if self.right_meteor_piece.is_alive:
            self.right_meteor_piece.draw()

        for enemy in self.enemies:
            enemy.draw()

        for boss in self.bosses:
            boss.draw()

        for explosion in self.explosions:
            explosion.draw()

        for coin in self.coins:
            coin.draw()

        for present in self.presents:
            present.draw()

        x = 0
        y = 0
        img = 0
        width = 8
        height = 8
        for item in self.inventory:
            if item == self.DEFENSE_SHIELD:
                origin_x = 48
                origin_y = 8
            elif item == self.ATTACK_UP:
                origin_x = 56
                origin_y = 8
            elif item == self.WOODEN_AXE:
                origin_x = 72
                origin_y = 0
            elif item == self.STONE_AXE:
                origin_x = 72
                origin_y = 8
            elif item == self.IRON_AXE:
                origin_x = 80
                origin_y = 0
            elif item == self.EMERALD_AXE:
                origin_x = 80
                origin_y = 8
            elif item == self.DIAMOND_AXE:
                origin_x = 88
                origin_y = 0
            pyxel.blt(x, y, img, origin_x, origin_y, width, height)
            x += 9

        pyxel.text(pyxel.width * 9 / 16, 5, f"SCORE: {self.score:08d}", 7)

        # images are 3x3
        # 4x4 grid to leave a space
        # 3 in a row
        # 2 rows
        # total width: 12
        # total height: 8
        # ORIGIN:
        # x = pyxel.width - lives_width
        # y = pyxel.height - lives_height
        for i in range(6):
            rows = 2
            cols = 3
            life_width = 4
            life_height = 4
            lives_width = cols * life_width
            lives_height = rows * life_height
            lives_origin_x = pyxel.width - lives_width
            lives_origin_y = pyxel.height - lives_height
            pyxel.blt(
                lives_origin_x + (life_width * (i % cols)),
                lives_origin_y + (life_height * int(i // cols)),
                0,
                48 if self.lives <= i else 0,
                0,
                3,
                3,
            )

    def draw(self):
        pyxel.cls(0)
        self.background.draw()
        if self.screen == App.Screen.TITLE:
            self.draw_title()
        elif self.screen == App.Screen.PLAY:
            self.draw_play()
        elif self.screen == App.Screen.OPTIONS:
            self.options.draw()
        elif self.screen == App.Screen.PLATFORMER:
            self.platformer.draw()


App()
