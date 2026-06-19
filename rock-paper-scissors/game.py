"""Rock Paper Scissors — Apple Color Emoji images via pygame."""

import pygame
import random
import math
import sys
from pathlib import Path

W, H        = 720, 590
FPS         = 60
SHAKE_DUR   = 55
REVEAL_DUR  = 30
ARENA_SIZE  = 160
BTN_SIZE    = 90
BTN_IMG     = 60

ASSETS = Path(__file__).parent / "assets"

CHOICES = ["rock", "paper", "scissors"]
BEATS   = {"rock": "scissors", "paper": "rock", "scissors": "paper"}

C_BG      = ( 26,  22,  70)
C_PANEL   = ( 45,  42, 120)
C_ACCENT  = (250, 204,  21)
C_WIN     = ( 52, 211, 153)
C_LOSE    = (248, 113, 113)
C_DRAW    = (250, 204,  21)
C_WHITE   = (255, 255, 255)
C_MUTED   = (165, 180, 252)
C_BTN     = ( 62,  52, 192)
C_BTN_HOV = ( 76,  29, 149)


def ease_out_back(t):
    t = max(0.0, min(1.0, t))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def rr(surf, color, rect, radius=0):
    pygame.draw.rect(surf, color, rect, border_radius=radius)


def load(name, size):
    img = pygame.image.load(str(ASSETS / f"{name}.png")).convert_alpha()
    return pygame.transform.smoothscale(img, (size, size))


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Rock · Paper · Scissors")
        self.clock  = pygame.time.Clock()

        f = pygame.font.SysFont
        self.f_title  = f("helvetica,segoeui,arial", 34, bold=True)
        self.f_sub    = f("helvetica,segoeui,arial", 13)
        self.f_score  = f("helvetica,segoeui,arial", 40, bold=True)
        self.f_label  = f("helvetica,segoeui,arial", 12)
        self.f_result = f("helvetica,segoeui,arial", 19, bold=True)
        self.f_btn    = f("helvetica,segoeui,arial", 11, bold=True)
        self.f_reset  = f("helvetica,segoeui,arial", 13)

        # Arena-size images (player hand flipped so they face each other)
        self.imgs   = {c: load(c, ARENA_SIZE) for c in CHOICES}
        self.imgs_f = {c: pygame.transform.flip(self.imgs[c], True, False)
                       for c in CHOICES}

        # Button thumbnails
        self.btn_imgs = {c: load(c, BTN_IMG) for c in CHOICES}

        self.scores        = {"player": 0, "cpu": 0, "draw": 0}
        self.state         = "idle"
        self.frame_count   = 0
        self.player_choice = "rock"
        self.cpu_choice    = "rock"
        self.outcome       = None
        self.result_text   = "Choose to begin"
        self.result_color  = C_WHITE

        self._build_buttons()

    def _build_buttons(self):
        gap     = 28
        total   = len(CHOICES) * BTN_SIZE + (len(CHOICES) - 1) * gap
        start_x = (W - total) // 2
        btn_y   = H - 118
        self.buttons = [
            {"rect":   pygame.Rect(start_x + i * (BTN_SIZE + gap),
                                   btn_y, BTN_SIZE, BTN_SIZE),
             "choice": c}
            for i, c in enumerate(CHOICES)
        ]
        self.reset_rect = pygame.Rect(W // 2 - 64, H - 26, 128, 22)

    # ── loop ──────────────────────────────────────────────────────────────

    def run(self):
        while True:
            self.clock.tick(FPS)
            self._events()
            self._update()
            self._draw()

    def _events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                km = {pygame.K_r: "rock", pygame.K_p: "paper",
                      pygame.K_s: "scissors"}
                if event.key in km:
                    self._play(km[event.key])
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for btn in self.buttons:
                    if btn["rect"].collidepoint(event.pos):
                        self._play(btn["choice"])
                if self.reset_rect.collidepoint(event.pos):
                    self._reset()

    def _play(self, choice):
        if self.state not in ("idle", "done"):
            return
        self.player_choice = choice
        self.cpu_choice    = random.choice(CHOICES)
        self.result_text   = "..."
        self.result_color  = C_WHITE
        self.state         = "shaking"
        self.frame_count   = 0

    def _update(self):
        self.frame_count += 1
        if self.state == "shaking" and self.frame_count >= SHAKE_DUR:
            self.state       = "revealing"
            self.frame_count = 0
            self.outcome     = self._decide()
        if self.state == "revealing" and self.frame_count >= REVEAL_DUR:
            self.state = "done"
            self._apply_result()

    def _decide(self):
        if self.player_choice == self.cpu_choice:
            return "draw"
        return "win" if BEATS[self.player_choice] == self.cpu_choice else "lose"

    def _apply_result(self):
        p, c = self.player_choice, self.cpu_choice
        if self.outcome == "win":
            self.scores["player"] += 1
            self.result_text, self.result_color = \
                f"You win!  {p.title()} beats {c}.", C_WIN
        elif self.outcome == "lose":
            self.scores["cpu"] += 1
            self.result_text, self.result_color = \
                f"You lose!  {c.title()} beats {p}.", C_LOSE
        else:
            self.scores["draw"] += 1
            self.result_text, self.result_color = "It's a draw!", C_DRAW

    def _reset(self):
        self.scores       = {"player": 0, "cpu": 0, "draw": 0}
        self.state        = "idle"
        self.result_text  = "Choose to begin"
        self.result_color = C_WHITE

    # ── drawing ───────────────────────────────────────────────────────────

    def _draw(self):
        self.screen.fill(C_BG)
        self._draw_title()
        self._draw_scoreboard()
        self._draw_arena()
        self._draw_result()
        self._draw_buttons()
        self._draw_reset()
        pygame.display.flip()

    def _draw_title(self):
        s = self.f_title.render("Rock · Paper · Scissors", True, C_ACCENT)
        self.screen.blit(s, s.get_rect(centerx=W // 2, top=16))
        sub = self.f_sub.render(
            "Press  R · P · S  or click a button", True, C_MUTED)
        self.screen.blit(sub, sub.get_rect(centerx=W // 2, top=56))

    def _draw_scoreboard(self):
        rr(self.screen, C_PANEL, pygame.Rect(W // 2 - 175, 80, 350, 68), 14)
        for label, key, cx in [("You",   "player", W // 2 - 115),
                                ("Draws", "draw",   W // 2),
                                ("CPU",   "cpu",    W // 2 + 115)]:
            lbl = self.f_label.render(label, True, C_MUTED)
            self.screen.blit(lbl, lbl.get_rect(centerx=cx, top=88))
            val = self.f_score.render(str(self.scores[key]), True, C_WHITE)
            self.screen.blit(val, val.get_rect(centerx=cx, top=106))

    def _draw_arena(self):
        px, cx, ay = 175, 545, 285

        for text, x in [("You", px), ("CPU", cx)]:
            s = self.f_label.render(text, True, C_MUTED)
            self.screen.blit(s, s.get_rect(centerx=x, top=170))

        vs = self.f_result.render("VS", True, (99, 102, 241))
        self.screen.blit(vs, vs.get_rect(center=(W // 2, ay)))

        # during shake both hands show the fist (rock)
        if self.state in ("idle", "shaking"):
            p_img = self.imgs_f["rock"]
            c_img = self.imgs["rock"]
        else:
            p_img = self.imgs_f[self.player_choice]
            c_img = self.imgs[self.cpu_choice]

        # sine-wave vertical shake, hands bob in opposite directions
        p_off = c_off = 0
        if self.state == "shaking":
            amp   = 18
            p_off = int(math.sin(self.frame_count / FPS * math.pi * 11) * amp)
            c_off = -p_off

        # ease-out-back pop scale on reveal
        scale = 1.0
        if self.state == "revealing":
            scale = ease_out_back(self.frame_count / REVEAL_DUR)

        self._blit_hand(p_img, px, ay + p_off, scale)
        self._blit_hand(c_img, cx, ay + c_off, scale)

    def _blit_hand(self, img, cx, cy, scale):
        if abs(scale - 1.0) > 0.01:
            sz   = max(10, int(ARENA_SIZE * scale))
            surf = pygame.transform.smoothscale(img, (sz, sz))
        else:
            surf = img
        self.screen.blit(surf, surf.get_rect(center=(cx, cy)))

    def _draw_result(self):
        s = self.f_result.render(self.result_text, True, self.result_color)
        self.screen.blit(s, s.get_rect(centerx=W // 2, top=378))

    def _draw_buttons(self):
        mx, my = pygame.mouse.get_pos()
        for btn in self.buttons:
            hov  = btn["rect"].collidepoint(mx, my)
            rect = btn["rect"]
            rr(self.screen, C_BTN_HOV if hov else C_BTN, rect, 45)
            img = self.btn_imgs[btn["choice"]]
            self.screen.blit(img, img.get_rect(
                center=(rect.centerx, rect.centery - 7)))
            lbl = self.f_btn.render(
                btn["choice"].upper(), True, C_WHITE if hov else C_MUTED)
            self.screen.blit(lbl, lbl.get_rect(
                centerx=rect.centerx, top=rect.centery + 26))

    def _draw_reset(self):
        hov = self.reset_rect.collidepoint(pygame.mouse.get_pos())
        rr(self.screen,
           (75, 85, 99) if hov else (55, 65, 81),
           self.reset_rect, 11)
        s = self.f_reset.render("Reset score", True, (209, 213, 219))
        self.screen.blit(s, s.get_rect(center=self.reset_rect.center))


if __name__ == "__main__":
    Game().run()
