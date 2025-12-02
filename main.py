import pygame
import sys
import inspect
import random
from collections import namedtuple

# ====== OS判定 =======

if sys.platform.startswith("win"):
    font_path = "C:/Windows/Fonts/msgothic.ttc"
elif sys.platform == "darwin":
    font_path = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
elif sys.platform.startswith("linux"):
    font_path = "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"
else:
    font_path = "/hoge/fuga/piyo"


# ====== 基本設定 ======
TILE_SIZE = 16
MINI_TILE_SIZE = 4
MAP_W, MAP_H = 60, 40
LOG_WIDTH = 20
SCREEN_W = (MAP_W + LOG_WIDTH) * TILE_SIZE
SCREEN_H = MAP_H * TILE_SIZE
FPS = 60

BAR_WIDTH = LOG_WIDTH * TILE_SIZE - 10
BAR_HEIGHT = 16

# 色
COLOR_FLOOR = (40, 40, 40)
COLOR_WALL = (20, 20, 20)
COLOR_PLAYER = (180, 220, 120)
COLOR_ENEMY = (220, 80, 80)
COLOR_VISIBLE = (140, 140, 140)     # 未踏破
COLOR_SEEN = (80, 80, 80)           # 一度見たが今は視界外
COLOR_MINI_FLOOR = (0, 40, 0)       # ミニマップの床

# タイル定義
Tile = namedtuple("Tile", "walkable transparent")


def make_map(w, h):
    return [[Tile(False, False) for _ in range(h)] for _ in range(w)]


# ゲームの状態
state = "title"   # 最初はタイトル画面から開始


# ====== マップ生成（部屋＋通路の簡易ダンジョン） ======
class RectRoom:
    def __init__(self, x, y, w, h):
        self.x1, self.y1 = x, y
        self.x2, self.y2 = x + w, y + h

    def center(self):
        return ((self.x1 + self.x2)//2, (self.y1 + self.y2)//2)


def carve_room(game_map, room):
    for x in range(room.x1+1, room.x2):
        for y in range(room.y1+1, room.y2):
            game_map[x][y] = Tile(True, True)


def carve_h_tunnel(game_map, x1, x2, y):
    for x in range(min(x1, x2), max(x1, x2)+1):
        game_map[x][y] = Tile(True, True)


def carve_v_tunnel(game_map, y1, y2, x):
    for y in range(min(y1, y2), max(y1, y2)+1):
        game_map[x][y] = Tile(True, True)


def generate_dungeon(w, h, max_rooms=12, room_min=4, room_max=8):
    game_map = make_map(w, h)
    rooms = []
    for _ in range(max_rooms):
        rw = random.randint(room_min, room_max)
        rh = random.randint(room_min, room_max)
        rx = random.randint(1, w - rw - 2)
        ry = random.randint(1, h - rh - 2)
        new_room = RectRoom(rx, ry, rw, rh)

        # 重なり判定（簡易）
        if any(
            not (
                   new_room.x2 < r.x1
                or new_room.x1 > r.x2
                or new_room.y2 < r.y1
                or new_room.y1 > r.y2
            ) for r in rooms
        ):
            continue

        carve_room(game_map, new_room)
        if rooms:
            (prev_x, prev_y) = rooms[-1].center()
            (new_x, new_y) = new_room.center()
            if random.random() < 0.5:
                carve_h_tunnel(game_map, prev_x, new_x, prev_y)
                carve_v_tunnel(game_map, prev_y, new_y, new_x)
            else:
                carve_v_tunnel(game_map, prev_y, new_y, prev_x)
                carve_h_tunnel(game_map, prev_x, new_x, new_y)
        rooms.append(new_room)

    return game_map, rooms


# ====== ユニット ======
unit_base = {
    "月ノ美兎": {
        "max_hp": 10, "power": 3, "max_power": 3, "max_hunger": 100,
        "gold": 1000, "max_exp": 100,
        "blocks": True, "items": [], "max_items": 20
    },
    "zako": {
        "max_hp": 9, "power": 2, "max_power": 2, "max_hunger": 100,
        "gold": 0, "max_exp": 1,
        "blocks": True, "items": [], "max_items": 0
    },
}


def get_unit_max_exp(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


def get_unit_max_hp(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


def get_unit_max_power(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


def get_unit_max_hunger(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


def get_unit_gold(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


def get_unit_blocks(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


def get_unit_items(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


def get_unit_max_items(unit, level):
    data = unit_base[unit]
    target = inspect.currentframe().f_code.co_name.replace("get_unit_", "")
    return data[target]


# ====== エンティティ ======
class Entity:
    def __init__(
        self, x, y,
        char, color,
        unit, level=1,
        blocks=True
    ):
        self.x, self.y = x, y
        self.char = char
        self.color = color

        self.level = level
        self.exp = 0
        self.max_exp = get_unit_max_exp(unit, level)
        self.max_hp = get_unit_max_hp(unit, level)
        self.hp = self.max_hp
        self.max_power = get_unit_max_power(unit, level)
        self.power = self.max_power
        self.max_hunger = get_unit_max_hunger(unit, level)
        self.hunger = self.max_hunger
        self.gold = get_unit_gold(unit, level)
        self.blocks = get_unit_blocks(unit, level)
        self.items = get_unit_items(unit, level)
        self.max_items = get_unit_max_items(unit, level)
        self.steps = 0

    def move_or_attack(self, dx, dy, game_map, entities):
        nx, ny = self.x + dx, self.y + dy
        if not in_bounds(nx, ny) or not game_map[nx][ny].walkable:
            return False

        target = next(
            (
                e for e in entities
                if e.blocks
                and e.x == nx
                and e.y == ny
            ),
            None
        )
        if target:
            # 攻撃判定
            self.attack(target, entities)
        else:
            # 移動
            self.x, self.y = nx, ny
            self.steps += 1
            if self.steps % 2 == 0 and self.hp < self.max_hp:
                self.hp += 1

        return True

    def attack(self, target, entities):
        target.hp -= self.power
        add_message(f"{self.char} attacks {target.char}! HP={target.hp}")
        if target.hp <= 0:
            add_message(f"{target.char} is defeated!")
            entities.remove(target)


def in_bounds(x, y):
    return 0 <= x < MAP_W and 0 <= y < MAP_H


def check_player_dead():
    global state
    if player.hp <= 0:
        state = "gameover"


# ====== 視界（FOV：半径＆直線遮蔽の簡易版） ======
def compute_fov(game_map, px, py, radius=8):
    visible = [[False for _ in range(MAP_H)] for _ in range(MAP_W)]

    def los(x0, y0, x1, y1):
        # Bresenham的な直線上の遮蔽チェック（簡易）
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            if not game_map[x][y].transparent and not (x == x0 and y == y0):
                return False
            if x == x1 and y == y1:
                return True
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    for x in range(max(0, px - radius), min(MAP_W, px + radius + 1)):
        for y in range(max(0, py - radius), min(MAP_H, py + radius + 1)):
            tmpx = (x - px) ** 2
            tmpy = (y - py) ** 2
            if tmpx + tmpy <= radius ** 2 and los(px, py, x, y):
                visible[x][y] = True
    return visible


# ====== ゲーム初期化 ======
pygame.init()
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
clock = pygame.time.Clock()
game_map, rooms = generate_dungeon(MAP_W, MAP_H)
pygame.key.set_repeat(200, 200)
turn = 0

# プレイヤー
start_x, start_y = rooms[0].center()
player = Entity(start_x, start_y, "@", COLOR_PLAYER, "月ノ美兎")

# 敵（数体スポーン）
entities = [player]
for r in rooms[1:4]:
    ex, ey = r.center()
    entities.append(Entity(ex, ey, "e", COLOR_ENEMY, "zako"))

# 探索履歴（seen）
seen = [[False for _ in range(MAP_H)] for _ in range(MAP_W)]
fov = compute_fov(game_map, player.x, player.y)


# ====== 入力をターンに変換 ======
def handle_player_turn(events):
    dx = dy = 0
    for event in events:
        if event.type == pygame.QUIT:
            return "quit"
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_k):
                dy = -1
            elif event.key in (pygame.K_DOWN, pygame.K_j):
                dy = 1
            elif event.key in (pygame.K_LEFT, pygame.K_h):
                dx = -1
            elif event.key in (pygame.K_RIGHT, pygame.K_l):
                dx = 1

    moved = False
    if dx != 0 or dy != 0:
        moved = player.move_or_attack(dx, dy, game_map, entities)
    return moved


# ====== 敵の簡易AI（プレイヤーに近づく） ======
def enemy_turn():
    for e in entities:
        if e is player:
            continue
        dx = (player.x - e.x)
        dy = (player.y - e.y)
        step_x = 0 if dx == 0 else (1 if dx > 0 else -1)
        step_y = 0 if dy == 0 else (1 if dy > 0 else -1)
        # 視界内なら追跡、遮蔽は無視（簡易）
        if abs(dx) + abs(dy) <= 6:
            e.move_or_attack(step_x, step_y, game_map, entities)


# ====== 描画 ======
FONT = pygame.font.Font(font_path, TILE_SIZE)


def draw_main_view():
    # マップ
    for x in range(MAP_W):
        for y in range(MAP_H):
            rect = pygame.Rect(
                x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE
            )
            if fov[x][y]:
                seen[x][y] = True
                color = COLOR_FLOOR if game_map[x][y].walkable else COLOR_WALL
            else:
                color = COLOR_SEEN if seen[x][y] else COLOR_VISIBLE
            pygame.draw.rect(screen, color, rect)

    # エンティティ
    for e in entities:
        if fov[e.x][e.y]:
            glyph = FONT.render(e.char, True, e.color)
            screen.blit(glyph, (e.x * TILE_SIZE, e.y * TILE_SIZE))

    # プレイヤーは常に描画（自位置は可視）
    glyph = FONT.render(player.char, True, player.color)
    screen.blit(glyph, (player.x * TILE_SIZE, player.y * TILE_SIZE))

    # メッセージログ
    draw_top_info(0, 0)
    draw_bottom_info(0, SCREEN_H - 3 * TILE_SIZE)
    draw_right_info(SCREEN_W - 7 * TILE_SIZE, 0)
    draw_key_info(SCREEN_W - 32 * TILE_SIZE, SCREEN_H - 4 * TILE_SIZE)
    draw_messages(SCREEN_W / 2, SCREEN_H - 7 * TILE_SIZE)
    draw_mini_map(
        0, 4 * TILE_SIZE, MAP_W * MINI_TILE_SIZE, MAP_H * MINI_TILE_SIZE
    )


def draw_title():
    screen.fill((0, 0, 0))
    title = FONT.render("My Roguelike", True, (200, 200, 200))
    msg = FONT.render("Press ENTER to start", True, (180, 180, 100))
    screen.blit(title, (SCREEN_W//2 - title.get_width()//2, SCREEN_H//3))
    screen.blit(msg, (SCREEN_W//2 - msg.get_width()//2, SCREEN_H//2))
    pygame.display.flip()


def draw_gameover():
    screen.fill((0, 0, 0))
    title = FONT.render("GAME OVER", True, (220, 80, 80))
    msg = FONT.render("Press ENTER to restart", True, (200, 200, 200))
    screen.blit(title, (SCREEN_W//2 - title.get_width()//2, SCREEN_H//3))
    screen.blit(msg, (SCREEN_W//2 - msg.get_width()//2, SCREEN_H//2))
    pygame.display.flip()


# ====== メッセージ ======
messages = []  # 文字列を順番に格納


def add_message(text, max_messages=3):
    messages.append(text)
    if len(messages) > max_messages:
        messages.pop(0)


def draw_text(text, x, y, color=(255, 255, 255)):
    surface = FONT.render(text, True, color)
    screen.blit(surface, (x, y))


def draw_bar(x, y, width, height, current, maximum, color):
    ratio = current / maximum if maximum > 0 else 0
    filled = int(width * ratio)
    pygame.draw.rect(screen, color, (x, y, filled, height))
    pygame.draw.rect(screen, (200, 200, 200), (x, y, width, height), 1)


def draw_top_info(x, y):
    overlay = pygame.Surface((SCREEN_W, 30))
    overlay.set_alpha(120)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (x, y))

    spacing = 130
    bar_w = 80
    bar_h = 6

    # draw_text(f"{player.dungeon_name} {player.floor}F", x + 5, y + 5)
    x += 5
    y += 5
    draw_text("サンプルダンジョン 1F", x, y)  # @@not yet
    x += spacing * 2
    draw_text(f"Lv {player.level}", x, y)
    draw_bar(
        x, y + 20, bar_w, bar_h,
        player.exp, player.max_exp, (0, 128, 255)
    )

    x += spacing
    draw_text(f"HP {player.hp}/{player.max_hp}", x, y)
    draw_bar(
        x, y + 20, bar_w, bar_h,
        player.hp, player.max_hp, (200, 50, 50)
    )

    x += spacing
    hunger_info = f"腹具合 {player.hunger}/{player.max_hunger}"
    draw_text(hunger_info, x, y)
    draw_bar(
        x, y + 20, bar_w, bar_h,
        player.hunger, player.max_hunger, (0, 200, 0)
    )


def draw_right_info(x, y):
    panel_w = 160
    panel_h = SCREEN_H
    pygame.draw.rect(screen, (30, 30, 30), (x, y, panel_w, panel_h))

    power_info = f"Power: {player.power}/{player.max_power}"

    draw_text(f"Turn: {turn}", x + 10, y + 10)
    # draw_text(f"Time: {play_time}", x + 10, y + 30) # @@not yet
    draw_text(power_info, x + 10, y + 50)
    draw_text(f"Next Lv: {player.max_exp}", x + 10, y + 70)


def draw_bottom_info(x, y):
    panel_h = 40
    pygame.draw.rect(screen, (20, 20, 20), (x, y, SCREEN_W, panel_h))

    # weapon_info = f"武器: {player.weapon_name} +{player.weapon_power}"
    # shield_info = f"盾: {player.shield_name} +{player.shield_power}"
    weapon_info = "武器: なし +0"   # @@not yet
    shield_info = "盾: なし +0"     # @@not yet

    draw_text(weapon_info, x + 10, y + 10)
    draw_text(shield_info, x + 250, y + 10)
    # draw_text(f"状態: {player.condition}", x + 450, y + 10)
    draw_text("状態: ふつう", x + 450, y + 10)  # @@not yet


def draw_key_info(x, y):
    draw_text(  # @@not yet
        "←↑→↓: 移動　Z: 決定　X: キャンセル　M: メニュー", x, y
    )


def draw_messages(x, y):
    for msg in messages[-(SCREEN_H//TILE_SIZE - 5):]:
        text_surface = FONT.render(msg, True, (255, 255, 255))
        screen.blit(text_surface, (x, y))
        y += TILE_SIZE


def draw_mini_map(x, y, w, h):
    overlay = pygame.Surface(
        (MAP_W * TILE_SIZE, MAP_H * TILE_SIZE), pygame.SRCALPHA
    )
    for tx in range(MAP_W):
        for ty in range(MAP_H):
            rect = pygame.Rect(
                x + tx * MINI_TILE_SIZE, y + ty * MINI_TILE_SIZE,
                MINI_TILE_SIZE, MINI_TILE_SIZE
            )
            r, g, b = COLOR_MINI_FLOOR
            if fov[tx][ty]:
                seen[tx][ty] = True
                if game_map[tx][ty].walkable:
                    bDraw = True
            else:
                if seen[tx][ty]:
                    bDraw = True
                else:
                    bDraw = False
            if bDraw:
                pygame.draw.rect(overlay, (r, g, b, 150), rect)

    screen.blit(overlay, (x, y))


# ====== メインループ（ターン制） ======
running = True
while running:
    dt = clock.tick(FPS)
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

        if state == "title":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                # ゲーム開始
                fov = compute_fov(game_map, player.x, player.y)
                state = "playing"
        elif state == "gameover":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                # 新しいゲームを開始
                game_map, rooms = generate_dungeon(MAP_W, MAP_H)
                start_x, start_y = rooms[0].center()
                player = Entity(start_x, start_y, "@", COLOR_PLAYER, "月ノ美兎")
                entities[:] = [player]
                for r in rooms[1:4]:
                    ex, ey = r.center()
                    entities.append(
                        Entity(ex, ey, "e", COLOR_ENEMY, blocks=True)
                    )
                seen = [[False for _ in range(MAP_H)] for _ in range(MAP_W)]
                fov = compute_fov(game_map, player.x, player.y)
                messages.clear()
                state = "playing"
                turn = 0

    if state == "title":
        draw_title()

    elif state == "playing":
        moved = handle_player_turn(events)
        check_player_dead()
        if moved:
            fov = compute_fov(game_map, player.x, player.y)
            enemy_turn()
            check_player_dead()
            turn += 1
        screen.fill((0, 0, 0))
        draw_main_view()
        pygame.display.flip()
    elif state == "gameover":
        draw_gameover()

pygame.quit()
