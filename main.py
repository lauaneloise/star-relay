from random import randint
from math import sqrt
from pygame import Rect

TITLE = "Star Relay"
WIDTH = 768
HEIGHT = 576
CELL = 48

GRID_W = WIDTH // CELL
GRID_H = HEIGHT // CELL

STATE_MENU = "menu"
STATE_PLAY = "play"
STATE_WIN = "win"
STATE_OVER = "over"

BTN_W = 300
BTN_H = 60

MAX_OXYGEN = 100
OXYGEN_DRAIN = 1.5
HIT_DAMAGE = 15

MAX_CHARGE = 100
CHARGE_PER_CELL = 10

mouse_pos = (0, 0)
game_state = STATE_MENU

sound_on = True
music_on = False


def cell_to_pos(cx, cy):
    return cx * CELL + CELL // 2, cy * CELL + CELL // 2


def start_music():
    global music_on
    if not sound_on:
        music.stop()
        music_on = False
        return
    music.stop()
    music.play("theme")
    music.set_volume(0.5)
    music_on = True


def stop_music():
    global music_on
    music.stop()
    music_on = False


def play_sound(name):
    if sound_on:
        getattr(sounds, name).play()


def draw_button(rect, text):
    hovered = rect.collidepoint(mouse_pos)
    bg = (40, 60, 90) if hovered else (25, 35, 55)
    border = (190, 230, 255) if hovered else (120, 160, 200)

    screen.draw.filled_rect(rect, bg)
    screen.draw.rect(rect, border)
    screen.draw.text(text, center=rect.center, fontsize=30, color="white")


class FrameAnimation:
    def __init__(self, frames, fps):
        self.frames = frames
        self.fps = fps
        self.timer = 0
        self.index = 0

    def update(self, dt):
        self.timer += dt
        if self.timer >= 1 / self.fps:
            self.timer = 0
            self.index = (self.index + 1) % len(self.frames)

    def image(self):
        return self.frames[self.index]


class SmoothGridWalker:
    def __init__(self, actor, cx, cy, speed=240):
        self.actor = actor
        self.cx = cx
        self.cy = cy
        self.tx = cx
        self.ty = cy
        self.speed = speed
        self.moving = False
        self.actor.pos = cell_to_pos(cx, cy)

    def move_to(self, cx, cy):
        if not self.moving:
            self.tx = max(0, min(GRID_W - 1, cx))
            self.ty = max(0, min(GRID_H - 1, cy))
            self.moving = True

    def update(self, dt):
        if not self.moving:
            return

        x, y = self.actor.pos
        tx, ty = cell_to_pos(self.tx, self.ty)
        dx, dy = tx - x, ty - y
        dist = sqrt(dx * dx + dy * dy)

        if dist < 2:
            self.actor.pos = (tx, ty)
            self.cx, self.cy = self.tx, self.ty
            self.moving = False
            return

        x += dx / dist * self.speed * dt
        y += dy / dist * self.speed * dt
        self.actor.pos = (x, y)


class Astronaut:
    def __init__(self, cx, cy):
        self.actor = Actor("hero_idle_0")
        self.walker = SmoothGridWalker(self.actor, cx, cy)

        self.idle = FrameAnimation(
            ["hero_idle_0", "hero_idle_1", "hero_idle_2"], 5
        )
        self.move = FrameAnimation(
            ["hero_move_0", "hero_move_1", "hero_move_2"], 10
        )

        self.carrying = False
        self.queued_move = None

    def update(self, dt):
        self.walker.update(dt)

        if not self.walker.moving and self.queued_move:
            dx, dy = self.queued_move
            self.queued_move = None
            self.walker.move_to(self.walker.cx + dx, self.walker.cy + dy)

        anim = self.move if self.walker.moving else self.idle
        anim.update(dt)
        self.actor.image = anim.image()

    def try_move(self, dx, dy):
        if not self.walker.moving:
            self.walker.move_to(self.walker.cx + dx, self.walker.cy + dy)
        else:
            self.queued_move = (dx, dy)


class Alien:
    def __init__(self, cx, cy, area):
        self.actor = Actor("alien_idle_0")
        self.walker = SmoothGridWalker(self.actor, cx, cy, speed=160)
        self.area = area
        self.wait = randint(1, 3)
        self.hit_cooldown = 0

        self.idle = FrameAnimation(
            ["alien_idle_0", "alien_idle_1", "alien_idle_2"], 4
        )
        self.move = FrameAnimation(
            ["alien_move_0", "alien_move_1", "alien_move_2"], 8
        )

    def update(self, dt):
        self.hit_cooldown = max(0, self.hit_cooldown - dt)

        if not self.walker.moving:
            self.wait -= dt
            if self.wait <= 0:
                self.wait = randint(1, 3)
                cx = randint(self.area.left, self.area.right - 1)
                cy = randint(self.area.top, self.area.bottom - 1)
                self.walker.move_to(cx, cy)

        self.walker.update(dt)
        anim = self.move if self.walker.moving else self.idle
        anim.update(dt)
        self.actor.image = anim.image()


class EnergyCell:
    def __init__(self, cx, cy):
        self.actor = Actor("cell_0")
        self.actor.pos = cell_to_pos(cx, cy)
        self.anim = FrameAnimation(["cell_0", "cell_1"], 4)

    def update(self, dt):
        self.anim.update(dt)
        self.actor.image = self.anim.image()


class RelayStation:
    def __init__(self, cx, cy):
        self.actor = Actor("relay_0")
        self.actor.pos = cell_to_pos(cx, cy)
        self.anim = FrameAnimation(["relay_0", "relay_1"], 3)
        self.charge = 0

    def update(self, dt):
        self.anim.update(dt)
        self.actor.image = self.anim.image()


btn_y = HEIGHT // 2 - 40
btn_play = Rect(WIDTH // 2 - BTN_W // 2, btn_y, BTN_W, BTN_H)
btn_sound = Rect(WIDTH // 2 - BTN_W // 2, btn_y + 80, BTN_W, BTN_H)
btn_exit = Rect(WIDTH // 2 - BTN_W // 2, btn_y + 160, BTN_W, BTN_H)


hero = None
aliens = []
cell = None
relay = None
oxygen = MAX_OXYGEN


def reset_game():
    global hero, aliens, cell, relay, oxygen, game_state

    hero = Astronaut(1, GRID_H // 2)
    relay = RelayStation(GRID_W // 2, GRID_H // 2)

    aliens = []
    zones = [
        Rect(0, 0, GRID_W // 2, GRID_H // 2),
        Rect(GRID_W // 2, 0, GRID_W // 2, GRID_H // 2),
        Rect(0, GRID_H // 2, GRID_W // 2, GRID_H // 2),
    ]

    for z in zones:
        aliens.append(Alien(z.left, z.top, z))

    cell = spawn_cell()
    oxygen = MAX_OXYGEN
    game_state = STATE_PLAY


def spawn_cell():
    while True:
        cx = randint(0, GRID_W - 1)
        cy = randint(0, GRID_H - 1)

        if (cx, cy) == (relay.actor.x // CELL, relay.actor.y // CELL):
            continue
        if (cx, cy) == (hero.walker.cx, hero.walker.cy):
            continue

        return EnergyCell(cx, cy)


def update(dt):
    global oxygen, cell, game_state

    if game_state != STATE_PLAY:
        return

    oxygen -= OXYGEN_DRAIN * dt

    hero.update(dt)
    relay.update(dt)

    if cell:
        cell.update(dt)

    for alien in aliens:
        alien.update(dt)
        if alien.actor.colliderect(hero.actor) and alien.hit_cooldown <= 0:
            oxygen -= HIT_DAMAGE
            alien.hit_cooldown = 1.2
            play_sound("hit")

    if cell and hero.actor.colliderect(cell.actor) and not hero.carrying:
        hero.carrying = True
        cell = None
        play_sound("pickup")

    if hero.carrying and hero.actor.colliderect(relay.actor):
        relay.charge += CHARGE_PER_CELL
        hero.carrying = False
        play_sound("deliver")

        if relay.charge >= MAX_CHARGE:
            game_state = STATE_WIN
        else:
            cell = spawn_cell()

    if oxygen <= 0:
        game_state = STATE_OVER


def draw():
    screen.clear()

    if game_state == STATE_MENU:
        screen.blit("menu_bg", (0, 0))

        screen.draw.text(
            "STAR RELAY",
            center=(WIDTH // 2, 136),
            fontsize=72,
            color=(210, 230, 255),
        )

        draw_button(btn_play, "JOGAR")
        draw_button(btn_sound, f"SOM: {'LIGADO' if sound_on else 'DESLIGADO'}")
        draw_button(btn_exit, "SAIR")

        screen.draw.text(
            "Setas para mover",
            center=(WIDTH // 2, HEIGHT - 28),
            fontsize=24,
            color=(210, 230, 255),
        )
        return

    screen.blit("space_bg", (0, 0))

    relay.actor.draw()
    if cell:
        cell.actor.draw()
    for alien in aliens:
        alien.actor.draw()
    hero.actor.draw()

    screen.draw.text(f"Oxigenio: {int(oxygen)}%", (10, 10))
    screen.draw.text(f"Carga do Relay: {relay.charge}%", (10, 40))
    if hero.carrying:
        screen.draw.text("Carregando celula", (10, 70))

    if game_state == STATE_WIN:
        screen.draw.text(
            "RELAY ATIVADO!",
            center=(WIDTH // 2, HEIGHT // 2),
            fontsize=64,
            color=(180, 255, 180),
        )
        screen.draw.text(
            "Clique para voltar ao menu",
            center=(WIDTH // 2, HEIGHT // 2 + 60),
            fontsize=28,
            color=(210, 230, 255),
        )

    if game_state == STATE_OVER:
        screen.draw.text(
            "OXIGENIO ESGOTADO",
            center=(WIDTH // 2, HEIGHT // 2),
            fontsize=64,
            color=(255, 180, 180),
        )
        screen.draw.text(
            "Clique para voltar ao menu",
            center=(WIDTH // 2, HEIGHT // 2 + 60),
            fontsize=28,
            color=(210, 230, 255),
        )


def on_key_down(key):
    if game_state != STATE_PLAY:
        return
    if key == keys.LEFT:
        hero.try_move(-1, 0)
    elif key == keys.RIGHT:
        hero.try_move(1, 0)
    elif key == keys.UP:
        hero.try_move(0, -1)
    elif key == keys.DOWN:
        hero.try_move(0, 1)


def on_mouse_move(pos):
    global mouse_pos
    mouse_pos = pos


def on_mouse_down(pos):
    global sound_on, game_state

    if game_state == STATE_MENU:
        if btn_play.collidepoint(pos):
            play_sound("click")
            reset_game()
            return

        if btn_sound.collidepoint(pos):
            if not sound_on:
                sound_on = True
                sounds.click.play()
                start_music()
            else:
                sounds.click.play()
                sound_on = False
                stop_music()
            return

        if btn_exit.collidepoint(pos):
            raise SystemExit

    elif game_state in (STATE_WIN, STATE_OVER):
        game_state = STATE_MENU


if sound_on:
    start_music()
else:
    stop_music()
