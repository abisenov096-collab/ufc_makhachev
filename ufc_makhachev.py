import pygame, math, random, sys

pygame.init()
pygame.joystick.init()

BASE_W, BASE_H = 1280, 720
screen = pygame.display.set_mode((BASE_W, BASE_H), pygame.RESIZABLE)
pygame.display.set_caption("UFC Lightweight Simulator: Ислам Махачев")
canvas = pygame.Surface((BASE_W, BASE_H))
clock = pygame.time.Clock()

BG_COLOR, OCTAGON_FILL, OCTAGON_LINE = (15, 20, 32), (36, 46, 66), (70, 85, 115)
RED_CORNER, BLUE_CORNER, GOLD = (235, 75, 55), (55, 145, 245), (255, 205, 50)
WHITE, GRAY, DARK_PANEL, GREEN = (245, 245, 250), (130, 140, 160), (22, 28, 44), (60, 210, 110)

font_sm = pygame.font.SysFont("arial", 18, bold=True)
font_md = pygame.font.SysFont("arial", 24, bold=True)
font_lg = pygame.font.SysFont("arial", 36, bold=True)

RANKINGS = (
    {"rank": 5, "name": "П. Пимблетт", "full": "Пэдди Пимблетт", "hp": 100, "spd": 3.4, "dmg": 1.0},
    {"rank": 4, "name": "М. Холлоуэй", "full": "Макс Холлоуэй", "hp": 110, "spd": 3.8, "dmg": 1.1},
    {"rank": 3, "name": "Ч. Оливейра", "full": "Чарльз Оливейра", "hp": 115, "spd": 3.5, "dmg": 1.2},
    {"rank": 2, "name": "А. Царукян", "full": "Арман Царукян", "hp": 125, "spd": 3.9, "dmg": 1.25},
    {"rank": 1, "name": "И. Топурия", "full": "Илия Топурия", "hp": 130, "spd": 4.0, "dmg": 1.35},
    {"rank": 0, "name": "Д. Гейджи", "full": "Джастин Гейджи", "hp": 140, "spd": 3.7, "dmg": 1.45},
)

OCTAGON_PTS = ((360, 150), (920, 150), (1120, 290), (1120, 440), (920, 580), (360, 580), (160, 440), (160, 290))

def point_in_octagon(x, y):
    x, y = max(210, min(1070, x)), max(190, min(540, y))
    if x < 360 and y < 290 and (360 - x) + (290 - y) > 140: x += 4; y += 4
    if x > 920 and y < 290 and (x - 920) + (290 - y) > 140: x -= 4; y += 4
    if x < 360 and y > 440 and (360 - x) + (y - 440) > 140: x += 4; y -= 4
    if x > 920 and y > 440 and (x - 920) + (y - 440) > 140: x -= 4; y -= 4
    return x, y

class Fighter:
    def __init__(self, name, x, y, color, shorts_color, is_player=False, max_hp=120, speed=4.0, dmg_mult=1.0):
        self.name, self.x, self.y, self.color, self.shorts_color = name, x, y, color, shorts_color
        self.is_player, self.max_hp, self.hp, self.speed, self.dmg_mult = is_player, max_hp, max_hp, speed, dmg_mult
        self.facing = 1 if is_player else -1
        self.state, self.state_timer, self.cooldown = "idle", 0, 0
        self.has_belt, self.knocked_out = False, False

    def update(self):
        if self.cooldown > 0: self.cooldown -= 1
        if self.state_timer > 0:
            self.state_timer -= 1
            if self.state_timer == 0 and self.state in ("punch", "kick", "takedown"): self.state = "idle"

    def move(self, dx, dy):
        if self.state in ("ground_top", "ground_bot", "ko"): return
        if dx != 0 or dy != 0:
            length = math.hypot(dx, dy)
            dx, dy = dx / length, dy / length
            self.x, self.y = point_in_octagon(self.x + dx * self.speed, self.y + dy * self.speed)
            if dx > 0.1: self.facing = 1
            elif dx < -0.1: self.facing = -1

    def draw(self, surf):
        if not self.knocked_out:
            pygame.draw.ellipse(surf, self.color, (self.x - 38, self.y - 12, 76, 24), 2)
        if self.state in ("ground_bot", "ko"):
            bx = self.x - 45 * self.facing
            pygame.draw.line(surf, (235, 195, 160), (bx, self.y), (bx + 70 * self.facing, self.y), 14)
            pygame.draw.rect(surf, self.shorts_color, (bx + 25 * self.facing - 12, self.y - 8, 24, 16))
            pygame.draw.circle(surf, (235, 195, 160), (int(bx + 82 * self.facing), int(self.y - 4)), 12)
            pygame.draw.circle(surf, self.color, (int(bx + 65 * self.facing), int(self.y - 10)), 8)
            self.draw_tag(surf, self.y - 45)
            return
        if self.state == "ground_top":
            pygame.draw.line(surf, (235, 195, 160), (self.x - 20 * self.facing, self.y - 15), (self.x + 25 * self.facing, self.y - 5), 14)
            pygame.draw.circle(surf, (235, 195, 160), (int(self.x + 32 * self.facing), int(self.y - 16)), 12)
            pygame.draw.circle(surf, self.color, (int(self.x + 20 * self.facing), int(self.y - 2)), 9)
            self.draw_tag(surf, self.y - 65)
            return
        kick_ext = 38 * self.facing if self.state == "kick" else 0
        pygame.draw.line(surf, (235, 195, 160), (self.x - 6, self.y - 38), (self.x - 14, self.y), 9)
        pygame.draw.line(surf, (235, 195, 160), (self.x + 6, self.y - 38), (self.x + 14 + kick_ext, self.y - (18 if self.state == "kick" else 0)), 9)
        pygame.draw.rect(surf, self.shorts_color, (self.x - 14, self.y - 52, 28, 20), border_radius=4)
        if self.has_belt:
            pygame.draw.rect(surf, (20, 20, 20), (self.x - 15, self.y - 55, 30, 7))
            pygame.draw.ellipse(surf, GOLD, (self.x - 8, self.y - 57, 16, 11))
        lean = 18 * self.facing if self.state == "takedown" else 0
        pygame.draw.line(surf, (235, 195, 160), (self.x, self.y - 52), (self.x + lean, self.y - 88), 18)
        hx, hy = int(self.x + lean), int(self.y - 102)
        pygame.draw.circle(surf, (235, 195, 160), (hx, hy), 13)
        if self.is_player:
            pygame.draw.arc(surf, (35, 25, 20), (hx - 13, hy - 13, 26, 20), 0, 3.14, 5)
            pygame.draw.arc(surf, (35, 25, 20), (hx - 11, hy - 4, 22, 18), 3.14, 6.28, 4)
        p_ext = 36 * self.facing if self.state == "punch" else 0
        gx, gy = int(hx + 18 * self.facing + p_ext), int(hy + 12)
        pygame.draw.line(surf, (235, 195, 160), (hx, hy + 12), (gx, gy), 7)
        pygame.draw.circle(surf, self.color, (gx, gy), 9)
        self.draw_tag(surf, hy - 42)

    def draw_tag(self, surf, top_y):
        txt = font_sm.render(self.name, True, WHITE)
        w = txt.get_width() + 24
        rect = pygame.Rect(self.x - w // 2, top_y, w, 28)
        pygame.draw.rect(surf, DARK_PANEL, rect, border_radius=14)
        pygame.draw.rect(surf, self.color, rect, 2, border_radius=14)
        surf.blit(txt, (rect.x + 12, rect.y + 4))

class Game:
    def __init__(self):
        self.fullscreen, self.difficulty, self.current_target_idx = False, 3, 0
        self.is_champion, self.defenses, self.banner_text, self.fight_over = False, 0, "", False
        self.ground_control, self.ground_timer = None, 0
        self.stick_base, self.stick_knob, self.stick_active = pygame.Vector2(150, 560), pygame.Vector2(150, 560), False
        self.buttons = {
            "punch": {"rect": pygame.Rect(960, 540, 125, 58), "label": "УДАР РУКОЙ", "color": (65, 125, 220)},
            "kick": {"rect": pygame.Rect(1105, 540, 125, 58), "label": "УДАР НОГОЙ", "color": (210, 85, 65)},
            "takedown": {"rect": pygame.Rect(960, 612, 125, 58), "label": "ТЕЙКДАУН", "color": (215, 155, 45)},
            "submission": {"rect": pygame.Rect(1105, 612, 125, 58), "label": "САБМИШН", "color": (150, 75, 210)},
        }
        self.slider_rect = pygame.Rect(490, 675, 300, 12)
        self.fullscreen_btn = pygame.Rect(1185, 22, 68, 46)
        self.next_btn = pygame.Rect(510, 115, 260, 44)
        self.joysticks = ()
        self.refresh_joysticks()
        self.start_fight()

    def refresh_joysticks(self):
        self.joysticks = tuple(pygame.joystick.Joystick(i) for i in range(pygame.joystick.get_count()))
        for j in self.joysticks: j.init()

    def toggle_fullscreen(self):
        global screen
        self.fullscreen = not self.fullscreen
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN) if self.fullscreen else pygame.display.set_mode((BASE_W, BASE_H), pygame.RESIZABLE)

    def start_fight(self):
        opp = RANKINGS.__getitem__(self.current_target_idx)
        self.player = Fighter("И. Махачев", 430, 380, RED_CORNER, (25, 25, 30), True, 135, 4.3, 1.2)
        self.player.has_belt = self.is_champion
        ds = 0.75 + self.difficulty * 0.12
        self.enemy = Fighter(opp.get("name"), 850, 380, BLUE_CORNER, (35, 60, 110), False, int(opp.get("hp") * ds), opp.get("spd") * (0.85 + self.difficulty * 0.05), opp.get("dmg") * ds)
        self.enemy.has_belt = (opp.get("rank") == 0 and not self.is_champion)
        self.fight_over, self.banner_text, self.ground_control, self.ground_timer = False, "", None, 0

    def trigger_action(self, action):
        if self.fight_over or self.player.cooldown > 0: return
        dist = math.hypot(self.player.x - self.enemy.x, self.player.y - self.enemy.y)
        self.player.facing = 1 if self.enemy.x >= self.player.x else -1
        if action == "punch" and self.ground_control is None:
            self.player.state, self.player.state_timer, self.player.cooldown = "punch", 14, 22
            if dist < 95:
                self.enemy.hp -= int(11 * self.player.dmg_mult)
                self.enemy.x, _ = point_in_octagon(self.enemy.x + 16 * self.player.facing, self.enemy.y)
        elif action == "kick" and self.ground_control is None:
            self.player.state, self.player.state_timer, self.player.cooldown = "kick", 18, 32
            if dist < 130:
                self.enemy.hp -= int(17 * self.player.dmg_mult)
                self.enemy.x, _ = point_in_octagon(self.enemy.x + 26 * self.player.facing, self.enemy.y)
        elif action == "takedown" and self.ground_control is None:
            self.player.state, self.player.state_timer, self.player.cooldown = "takedown", 22, 45
            if dist < 110 and random.random() < max(0.35, 0.85 - self.difficulty * 0.08):
                self.ground_control, self.ground_timer = "player", 260
                self.player.state, self.enemy.state = "ground_top", "ground_bot"
                self.enemy.x, self.enemy.y = self.player.x + 15 * self.player.facing, self.player.y + 10
                self.enemy.hp -= 10
        elif action == "submission" and self.ground_control == "player":
            self.player.cooldown = 40
            chance = min(0.92, 0.35 + (1.0 - self.enemy.hp / self.enemy.max_hp) * 0.65 - self.difficulty * 0.04)
            if random.random() < chance:
                self.enemy.hp = 0
              self.end_fight(True, "Сабмишн")
else:
self.enemy.hp -= 12
self.stand_up()
def stand_up(self):
self.ground_control, self.ground_timer = None, 0
self.player.state, self.enemy.state = "idle", "idle"
self.enemy.x, _ = point_in_octagon(self.player.x + 90 * self.player.facing, self.player.y)
def update_ai(self):
if self.fight_over: return
if self.ground_control is not None:
self.ground_timer -= 1
if self.ground_control == "enemy" and self.ground_timer % 45 == 0: self.player.hp -= int(8 * self.enemy.dmg_mult)
if self.ground_timer <= 0: self.stand_up()
return
dx, dy = self.player.x - self.enemy.x, self.player.y - self.enemy.y
dist = math.hypot(dx, dy)
self.enemy.facing = 1 if dx >= 0 else -1
if dist > 85: self.enemy.move(dx, dy)
elif random.random() < 0.03: self.enemy.move(-dx, random.choice((-1, 1)) * 40)
if self.enemy.cooldown <= 0 and random.random() < 0.015 * self.difficulty:
if dist < 90:
r = random.random()
if r < 0.55:
self.enemy.state, self.enemy.state_timer, self.enemy.cooldown = "punch", 14, max(20, 46 - self.difficulty * 5)
self.player.hp -= int(9 * self.enemy.dmg_mult)
elif r < 0.85:
self.enemy.state, self.enemy.state_timer, self.enemy.cooldown = "kick", 18, max(26, 54 - self.difficulty * 5)
self.player.hp -= int(14 * self.enemy.dmg_mult)
else:
self.enemy.state, self.enemy.state_timer, self.enemy.cooldown = "takedown", 20, 65
if random.random() < 0.15 + self.difficulty * 0.06:
self.ground_control, self.ground_timer = "enemy", 160
self.enemy.state, self.player.state = "ground_top", "ground_bot"
elif dist < 125 and random.random() < 0.4:
self.enemy.state, self.enemy.state_timer, self.enemy.cooldown = "kick", 18, max(28, 56 - self.difficulty * 5)
self.player.hp -= int(13 * self.enemy.dmg_mult)
def check_winner(self):
if self.fight_over: return
if self.enemy.hp <= 0: self.enemy.hp = 0; self.end_fight(True, "Нокаут")
elif self.player.hp <= 0: self.player.hp = 0; self.end_fight(False, "Нокаут")
def end_fight(self, won, method):
self.fight_over, self.ground_control = True, None
if won:
self.enemy.state, self.enemy.knocked_out, self.player.state = "ko", True, "idle"
if not self.is_champion and self.current_target_idx == len(RANKINGS) - 1:
self.is_champion, self.player.has_belt, self.enemy.has_belt = True, True, False
self.banner_text = f"ПОБЕДА ({method})! Ислам Махачев — НОВЫЙ ЧЕМПИОН!"
elif self.is_champion:
self.defenses += 1
self.banner_text = f"ПОБЕДА ({method})! Защита пояса #{self.defenses}"
else:
self.banner_text = f"Победа: Ислам Махачев ({method})"
else:
self.player.state, self.player.knocked_out, self.enemy.state = "ko", True, "idle"
self.banner_text = f"Победа: {RANKINGS.getitem(self.current_target_idx).get('full')}"
def advance_career(self):
if not self.player.knocked_out:
self.current_target_idx = min(len(RANKINGS) - 1, self.current_target_idx + 1) if not self.is_champion else random.randint(0, len(RANKINGS) - 1)
self.start_fight()
def screen_to_canvas(self, pos):
sw, sh = screen.get_size()
px, py = pos
return pygame.Vector2(int(px * BASE_W / sw), int(py * BASE_H / sh))
def handle_input(self):
keys = pygame.key.get_pressed()
mx, my = 0.0, 0.0
if keys.getitem(pygame.K_a) or keys.getitem(pygame.K_LEFT): mx -= 1
if keys.getitem(pygame.K_d) or keys.getitem(pygame.K_RIGHT): mx += 1
if keys.getitem(pygame.K_w) or keys.getitem(pygame.K_UP): my -= 1
if keys.getitem(pygame.K_s) or keys.getitem(pygame.K_DOWN): my += 1
if self.stick_active:
diff = self.stick_knob - self.stick_base
if diff.length() > 8: mx += diff.x / 45.0; my += diff.y / 45.0
for joy in self.joysticks:
if abs(joy.get_axis(0)) > 0.2: mx += joy.get_axis(0)
if abs(joy.get_axis(1)) > 0.2: my += joy.get_axis(1)
if joy.get_numhats() > 0:
hx, hy = joy.get_hat(0)
mx += hx; my -= hy
self.player.move(mx, my)
def draw(self):
canvas.fill(BG_COLOR)
pygame.draw.polygon(canvas, (26, 34, 50), tuple((x, y - 42) for x, y in OCTAGON_PTS))
pygame.draw.polygon(canvas, OCTAGON_FILL, OCTAGON_PTS)
pygame.draw.polygon(canvas, OCTAGON_LINE, OCTAGON_PTS, 4)
pygame.draw.polygon(canvas, OCTAGON_LINE, ((390, 185), (890, 185), (1070, 305), (1070, 425), (890, 545), (390, 545), (210, 425), (210, 305)), 2)
pygame.draw.ellipse(canvas, OCTAGON_LINE, (550, 315, 180, 100), 3)
for gx in range(200, 1080, 24):
pygame.draw.line(canvas, (45, 56, 78), (gx, 112), (gx + 14, 148), 1)
pygame.draw.line(canvas, (45, 56, 78), (gx + 14, 112), (gx, 148), 1)
pygame.draw.line(canvas, RED_CORNER, (160, 245), (160, 440), 8)
pygame.draw.line(canvas, BLUE_CORNER, (1120, 245), (1120, 440), 8)
for f in sorted((self.player, self.enemy), key=lambda item: item.y): f.draw(canvas)
self.draw_hud()
if self.fight_over:
banner = pygame.Rect(280, 38, 720, 66)
pygame.draw.rect(canvas, DARK_PANEL, banner, border_radius=16)
pygame.draw.rect(canvas, RED_CORNER if not self.player.knocked_out else BLUE_CORNER, banner, 3, border_radius=16)
b_txt = font_lg.render(self.banner_text, True, WHITE)
canvas.blit(b_txt, (banner.centerx - b_txt.get_width() // 2, banner.centery - b_txt.get_height() // 2))
pygame.draw.rect(canvas, GREEN, self.next_btn, border_radius=12)
n_txt = font_md.render("ДАЛЕЕ", True, BG_COLOR)
canvas.blit(n_txt, (self.next_btn.centerx - n_txt.get_width() // 2, self.next_btn.centery - n_txt.get_height() // 2))
pygame.draw.rect(canvas, DARK_PANEL, self.fullscreen_btn, border_radius=12)
pygame.draw.rect(canvas, OCTAGON_LINE, self.fullscreen_btn, 2, border_radius=12)
fs_txt = font_sm.render("FULL", True, WHITE)
canvas.blit(fs_txt, (self.fullscreen_btn.centerx - fs_txt.get_width() // 2, self.fullscreen_btn.centery - fs_txt.get_height() // 2))
pygame.draw.circle(canvas, DARK_PANEL, (int(self.stick_base.x), int(self.stick_base.y)), 58)
pygame.draw.circle(canvas, OCTAGON_LINE, (int(self.stick_base.x), int(self.stick_base.y)), 58, 3)
pygame.draw.circle(canvas, RED_CORNER, (int(self.stick_knob.x), int(self.stick_knob.y)), 24)
for key, btn in self.buttons.items():
enabled = (self.ground_control == "player") if key == "submission" else (self.ground_control is None)
rect = btn.get("rect")
pygame.draw.rect(canvas, btn.get("color") if enabled else (45, 52, 68), rect, border_radius=12)
pygame.draw.rect(canvas, WHITE if enabled else GRAY, rect, 2, border_radius=12)
lbl = font_sm.render(btn.get("label"), True, WHITE if enabled else GRAY)
canvas.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))
diff_lbl = font_sm.render(f"СЛОЖНОСТЬ: {self.difficulty} / 5", True, WHITE)
canvas.blit(diff_lbl, (self.slider_rect.centerx - diff_lbl.get_width() // 2, self.slider_rect.y - 26))
pygame.draw.rect(canvas, OCTAGON_LINE, self.slider_rect, border_radius=6)
pygame.draw.circle(canvas, GOLD, (self.slider_rect.x + int((self.difficulty - 1) / 4 * self.slider_rect.width), self.slider_rect.centery), 12)
screen.blit(pygame.transform.smoothscale(canvas, screen.get_size()), (0, 0))
pygame.display.flip()
def draw_hud(self):
pygame.draw.rect(canvas, DARK_PANEL, (40, 22, 340, 26), border_radius=8)
pygame.draw.rect(canvas, RED_CORNER, (42, 24, int(336 * max(0, self.player.hp) / self.player.max_hp), 22), border_radius=6)
canvas.blit(font_sm.render("Ислам Махачев" + (f" [ЧЕМПИОН | Защит: {self.defenses}]" if self.is_champion else " [Претендент]"), True, WHITE), (44, 52))
opp = RANKINGS.getitem(self.current_target_idx)
pygame.draw.rect(canvas, DARK_PANEL, (820, 22, 340, 26), border_radius=8)
ew = int(336 * max(0, self.enemy.hp) / self.enemy.max_hp)
pygame.draw.rect(canvas, BLUE_CORNER, (822 + (336 - ew), 24, ew, 22), border_radius=6)
r_str = "ЧЕМПИОН" if opp.get("rank") == 0 else f"#{opp.get('rank')} LW"
e_txt = font_sm.render(f"{opp.get('full')} [{r_str}]", True, WHITE)
canvas.blit(e_txt, (1156 - e_txt.get_width(), 52))
if self.joysticks: canvas.blit(font_sm.render("Геймпад подключен", True, GREEN), (40, 80))
if self.ground_control == "player":
sub_hint = font_md.render("ТЕЙКДАУН УСПЕШЕН! САБМИШН ДОСТУПЕН!", True, GOLD)
canvas.blit(sub_hint, (BASE_W // 2 - sub_hint.get_width() // 2, 85))
def run(self):
while True:
for event in pygame.event.get():
if event.type == pygame.QUIT: pygame.quit(); sys.exit()
elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED): self.refresh_joysticks()
elif event.type == pygame.KEYDOWN:
if event.key == pygame.K_F11: self.toggle_fullscreen()
elif event.key == pygame.K_j: self.trigger_action("punch")
elif event.key == pygame.K_k: self.trigger_action("kick")
elif event.key == pygame.K_l: self.trigger_action("takedown")
elif event.key == pygame.K_SPACE: self.trigger_action("submission")
elif event.key == pygame.K_RETURN and self.fight_over: self.advance_career()
elif event.type == pygame.JOYBUTTONDOWN:
if self.fight_over: self.advance_career()
elif event.button == 0: self.trigger_action("punch")
elif event.button == 1: self.trigger_action("kick")
elif event.button == 2: self.trigger_action("takedown")
elif event.button == 3: self.trigger_action("submission")
elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
pos = self.screen_to_canvas(event.pos)
if self.fullscreen_btn.collidepoint(pos.x, pos.y): self.toggle_fullscreen()
if self.fight_over and self.next_btn.collidepoint(pos.x, pos.y): self.advance_career()
if pos.distance_to(self.stick_base) <= 70: self.stick_active = True
for action, btn in self.buttons.items():
if btn.get("rect").collidepoint(pos.x, pos.y): self.trigger_action(action)
if self.slider_rect.inflate(24, 28).collidepoint(pos.x, pos.y):
self.difficulty = round(1 + max(0.0, min(1.0, (pos.x - self.slider_rect.x) / self.slider_rect.width)) * 4)
elif event.type == pygame.MOUSEMOTION and self.stick_active:
diff = self.screen_to_canvas(event.pos) - self.stick_base
if diff.length() > 45: diff.scale_to_length(45)
self.stick_knob = self.stick_base + diff
elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
self.stick_active = False
self.stick_knob = pygame.Vector2(self.stick_base.x, self.stick_base.y)
self.handle_input(); self.player.update(); self.enemy.update(); self.update_ai(); self.check_winner(); self.draw()
clock.tick(60)
if name == "main":
Game().run()
