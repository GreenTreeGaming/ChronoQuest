import pygame as pg
import sys

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    BG, PANEL, PANEL_2, BORDER, TEXT, TEXT_MUTED,
    ACCENT_2, SUCCESS, DANGER,
    PAD, BTN_H, HUD_H,
    FONT_XL, FONT_LG, FONT_MD, FONT_SM,
    TITLE_STATE, ERA_SELECTION, GAMEPLAY, PUZZLE, WIN
)

from utils import draw_round_rect, draw_shadow_rect, blit_center, text, wrap_text, clamp
from ui import Button, TextInput
from eras import AncientEgypt, MedievalEurope, SpaceAge


class Game:
    def __init__(self):
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()

        self.state = TITLE_STATE
        self.time = 0.0

        self.era_list_y = 170

        self.eras = {
            "Ancient Egypt": AncientEgypt(),
            "Medieval Europe": MedievalEurope(),
            "Space Age": SpaceAge()
        }
        self.current_era_name = "Ancient Egypt"
        self.fixed_eras = set()

        self.ui = []
        self.puzzle_ui = []
        self.puzzle_input = None
        self.puzzle_feedback = ""
        self.puzzle_feedback_color = TEXT_MUTED

        self.build_title_ui()

    # -------- UI BUILDERS --------
    def build_title_ui(self):
        self.ui = []
        cx = SCREEN_WIDTH // 2
        y = 360

        def start():
            self.state = ERA_SELECTION
            self.build_era_ui()

        def quit_game():
            pg.quit()
            sys.exit()

        self.ui.append(Button((cx - 160, y, 320, BTN_H), "Start Mission", on_click=start, hotkey=pg.K_SPACE))
        self.ui.append(Button((cx - 160, y + 70, 320, BTN_H), "Quit", on_click=quit_game, hotkey=pg.K_ESCAPE, variant="secondary"))

    def build_era_ui(self):
        self.ui = []
        cx = SCREEN_WIDTH // 2
        y = self.era_list_y  # ✅ dynamic start position

        def pick(name):
            def _():
                self.current_era_name = name
                self.state = GAMEPLAY
            return _

        w = 560
        h = 72
        gap = 18
        names = list(self.eras.keys())
        for i, name in enumerate(names):
            self.ui.append(Button(
                (cx - w // 2, y + i * (h + gap), w, h),
                name,
                on_click=pick(name),
                hotkey=[pg.K_1, pg.K_2, pg.K_3][i],
                variant="secondary"
            ))

        def back():
            self.state = TITLE_STATE
            self.build_title_ui()

        self.ui.append(Button(
            (PAD, SCREEN_HEIGHT - PAD - BTN_H, 180, BTN_H),
            "Back",
            on_click=back,
            hotkey=pg.K_ESCAPE,
            variant="secondary"
        ))

    def build_puzzle_ui(self):
        self.puzzle_feedback = ""
        self.puzzle_feedback_color = TEXT_MUTED

        era = self.eras[self.current_era_name]
        allow = era.puzzle_allow()

        w = 720
        h = 420
        x = (SCREEN_WIDTH - w) // 2
        y = (SCREEN_HEIGHT - h) // 2

        self.puzzle_panel = pg.Rect(x, y, w, h)
        self.puzzle_input = TextInput((x + 28, y + 250, w - 56, 58), placeholder="Type your answer...", allow=allow)

        def submit():
            ans = self.puzzle_input.value
            if era.validate_answer(ans):
                era.puzzle_solved = True
                era.fixed = True
                self.puzzle_feedback = "✔ Timeline stabilized for this era!"
                self.puzzle_feedback_color = SUCCESS
            else:
                self.puzzle_feedback = "✖ Not quite. Try again."
                self.puzzle_feedback_color = DANGER

        def back():
            era.puzzle_triggered = False
            self.state = GAMEPLAY

        self.puzzle_ui = [
            Button((x + w - 28 - 160, y + h - 28 - 54, 160, 54), "Submit", on_click=submit, hotkey=pg.K_RETURN, variant="primary"),
            Button((x + 28, y + h - 28 - 54, 160, 54), "Back", on_click=back, hotkey=pg.K_ESCAPE, variant="secondary"),
        ]

    def build_win_ui(self):
        self.ui = []
        cx = SCREEN_WIDTH // 2
        y = 360

        def replay():
            self.fixed_eras.clear()
            for e in self.eras.values():
                e.fixed = False
                e.reset_interaction()
            self.state = ERA_SELECTION
            self.build_era_ui()

        def quit_game():
            pg.quit()
            sys.exit()

        self.ui.append(Button((cx - 170, y, 340, BTN_H), "Play Again", on_click=replay, hotkey=pg.K_SPACE, variant="primary"))
        self.ui.append(Button((cx - 170, y + 70, 340, BTN_H), "Quit", on_click=quit_game, hotkey=pg.K_ESCAPE, variant="secondary"))

    # -------- EVENTS --------
    def handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()

            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                if self.state == GAMEPLAY:
                    self.state = ERA_SELECTION
                    self.build_era_ui()
                elif self.state == WIN:
                    self.state = TITLE_STATE
                    self.build_title_ui()

            if self.state in (TITLE_STATE, ERA_SELECTION, WIN):
                for b in self.ui:
                    b.handle_event(event)

            elif self.state == PUZZLE:
                for b in self.puzzle_ui:
                    b.handle_event(event)
                if self.puzzle_input:
                    self.puzzle_input.handle_event(event)

            elif self.state == GAMEPLAY:
                if event.type == pg.KEYDOWN and event.key == pg.K_e:
                    era = self.eras[self.current_era_name]
                    if not era.fixed and era.can_interact():
                        self.state = PUZZLE
                        self.build_puzzle_ui()

                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    era = self.eras[self.current_era_name]
                    if not era.fixed and era.can_interact():
                        self.state = PUZZLE
                        self.build_puzzle_ui()

    # -------- UPDATE --------
    def update(self, dt):
        self.time += dt

        if self.state == GAMEPLAY:
            era = self.eras[self.current_era_name]
            keys = pg.key.get_pressed()

            speed = 260.0
            move = pg.Vector2(0, 0)
            if keys[pg.K_a] or keys[pg.K_LEFT]: move.x -= 1
            if keys[pg.K_d] or keys[pg.K_RIGHT]: move.x += 1
            if keys[pg.K_w] or keys[pg.K_UP]: move.y -= 1
            if keys[pg.K_s] or keys[pg.K_DOWN]: move.y += 1

            if move.length_squared() > 0:
                era.player += move.normalize() * speed * dt

            era.player.x = clamp(era.player.x, 28, SCREEN_WIDTH - 28)
            era.player.y = clamp(era.player.y, HUD_H + 20, SCREEN_HEIGHT - 28)

            if era.fixed:
                self.fixed_eras.add(self.current_era_name)
                if len(self.fixed_eras) == len(self.eras):
                    self.state = WIN
                    self.build_win_ui()
                else:
                    self.state = ERA_SELECTION
                    self.build_era_ui()

        elif self.state == PUZZLE:
            if self.puzzle_input:
                self.puzzle_input.update(dt)

    # -------- DRAW --------
    def draw_title(self):
        self.screen.fill(BG)
        panel = pg.Rect(0, 0, 860, 360)
        panel.center = (SCREEN_WIDTH // 2, 220)

        draw_shadow_rect(self.screen, panel, radius=22, offset=(0, 10), alpha=140)
        draw_round_rect(self.screen, panel, PANEL, radius=22)
        pg.draw.rect(self.screen, BORDER, panel, 2, border_radius=22)

        blit_center(self.screen, FONT_XL.render("ChronoQuest", True, TEXT), (SCREEN_WIDTH // 2, 165))
        blit_center(self.screen, FONT_LG.render("Fractures in Time", True, TEXT_MUTED), (SCREEN_WIDTH // 2, 220))

        desc = "A time-travel puzzle adventure. Repair history before reality collapses."
        y = 265
        for ln in wrap_text(FONT_SM, desc, 760):
            blit_center(self.screen, FONT_SM.render(ln, True, TEXT_MUTED), (SCREEN_WIDTH // 2, y))
            y += 24

        for b in self.ui:
            b.draw(self.screen)

    def draw_era_selection(self):
        self.screen.fill(BG)

        cx = SCREEN_WIDTH // 2
        y = 70

        # Title
        title_surf = FONT_LG.render("Select an Era", True, TEXT)
        blit_center(self.screen, title_surf, (cx, y))
        y += title_surf.get_height() + 18

        # Subtitle (wrapped)
        subtitle = "Each era has a unique anomaly. Stabilize all eras to repair the timeline."
        lines = wrap_text(FONT_SM, subtitle, 720)
        for ln in lines:
            ln_surf = FONT_SM.render(ln, True, TEXT_MUTED)
            blit_center(self.screen, ln_surf, (cx, y))
            y += ln_surf.get_height() + 6

        y += 14

        # Progress pill
        prog = f"Fixed: {len(self.fixed_eras)} / {len(self.eras)}"
        pill_text = FONT_SM.render(prog, True, TEXT_MUTED)

        pill = pg.Rect(0, 0, pill_text.get_width() + 44, 36)
        pill.center = (cx, y + pill.h // 2)

        draw_round_rect(self.screen, pill, PANEL_2, radius=999)
        pg.draw.rect(self.screen, BORDER, pill, 2, border_radius=999)
        blit_center(self.screen, pill_text, pill.center)

        # ✅ set where the era buttons should begin (below pill + spacing)
        self.era_list_y = pill.bottom + 28

        # draw buttons
        for b in self.ui:
            b.draw(self.screen)

        # hint
        hint = "Shortcuts: 1 / 2 / 3 • ESC to go back"
        blit_center(self.screen, FONT_SM.render(hint, True, TEXT_MUTED), (cx, SCREEN_HEIGHT - 28))

    def draw_hud(self, era):
        hud = pg.Rect(0, 0, SCREEN_WIDTH, HUD_H)
        draw_round_rect(self.screen, hud, (12, 14, 20), radius=0)
        pg.draw.line(self.screen, BORDER, (0, HUD_H), (SCREEN_WIDTH, HUD_H), 2)

        text(self.screen, FONT_MD, era.name, TEXT, PAD, 18)
        pr = FONT_SM.render(f"Timeline: {len(self.fixed_eras)}/{len(self.eras)} stabilized", True, TEXT_MUTED)
        self.screen.blit(pr, (PAD, 40))

        chip = pg.Rect(0, 0, 160, 32)
        chip.topright = (SCREEN_WIDTH - PAD, HUD_H + 12)
        col = SUCCESS if era.fixed else ACCENT_2
        draw_round_rect(self.screen, chip, PANEL_2, radius=999)
        pg.draw.rect(self.screen, col, chip, 2, border_radius=999)
        label = "Stabilized" if era.fixed else "Unstable"
        blit_center(self.screen, FONT_SM.render(label, True, TEXT), chip.center)

    def draw_gameplay(self):
        era = self.eras[self.current_era_name]
        era.draw_background(self.screen, self.time)
        self.draw_hud(era)
        era.draw_entities(self.screen)

    def draw_puzzle(self):
        self.draw_gameplay()
        overlay = pg.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        r = self.puzzle_panel
        draw_shadow_rect(self.screen, r, radius=22, offset=(0, 12), alpha=180)
        draw_round_rect(self.screen, r, PANEL, radius=22)
        pg.draw.rect(self.screen, BORDER, r, 2, border_radius=22)

        era = self.eras[self.current_era_name]
        title, prompt = era.puzzle_prompt()

        self.screen.blit(FONT_LG.render(title, True, TEXT), (r.x + 28, r.y + 24))

        yy = r.y + 90
        for ln in wrap_text(FONT_MD, prompt, r.w - 56)[:5]:
            self.screen.blit(FONT_MD.render(ln, True, TEXT_MUTED), (r.x + 28, yy))
            yy += 30

        if self.puzzle_input:
            self.puzzle_input.draw(self.screen)

        if self.puzzle_feedback:
            self.screen.blit(FONT_SM.render(self.puzzle_feedback, True, self.puzzle_feedback_color), (r.x + 28, r.y + 320))

        for b in self.puzzle_ui:
            b.draw(self.screen)

    def draw_win(self):
        self.screen.fill(BG)
        panel = pg.Rect(0, 0, 860, 360)
        panel.center = (SCREEN_WIDTH // 2, 230)
        draw_shadow_rect(self.screen, panel, radius=22, offset=(0, 10), alpha=140)
        draw_round_rect(self.screen, panel, PANEL, radius=22)
        pg.draw.rect(self.screen, BORDER, panel, 2, border_radius=22)

        blit_center(self.screen, FONT_XL.render("Timeline Repaired", True, SUCCESS), (SCREEN_WIDTH // 2, 170))
        blit_center(self.screen, FONT_MD.render("All eras stabilized. Reality holds… for now.", True, TEXT_MUTED), (SCREEN_WIDTH // 2, 240))

        for b in self.ui:
            b.draw(self.screen)

    def draw(self):
        if self.state == TITLE_STATE:
            self.draw_title()
        elif self.state == ERA_SELECTION:
            self.draw_era_selection()
        elif self.state == GAMEPLAY:
            self.draw_gameplay()
        elif self.state == PUZZLE:
            self.draw_puzzle()
        elif self.state == WIN:
            self.draw_win()
        pg.display.flip()

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()