import pygame as pg
from settings import (
    ACCENT, PANEL_2, TEXT, TEXT_MUTED, BORDER, DANGER,
    RADIUS, FONT_MD, SHADOW
)
from utils import draw_round_rect, draw_shadow_rect, blit_center

class Button:
    def __init__(self, rect, label, on_click=None, hotkey=None, variant="primary"):
        self.rect = pg.Rect(rect)
        self.label = label
        self.on_click = on_click
        self.hotkey = hotkey
        self.variant = variant
        self.hovered = False
        self.pressed = False

    def handle_event(self, event):
        if event.type == pg.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)

        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True

        if event.type == pg.MOUSEBUTTONUP and event.button == 1:
            was = self.pressed
            self.pressed = False
            if was and self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()

        if event.type == pg.KEYDOWN and self.hotkey is not None:
            if event.key == self.hotkey and self.on_click:
                self.on_click()

    def draw(self, surface):
        if self.variant == "primary":
            base = ACCENT
            hover = (min(255, base[0] + 20), min(255, base[1] + 20), min(255, base[2] + 20))
            txt = (10, 12, 18)
        elif self.variant == "secondary":
            base = PANEL_2
            hover = (base[0] + 10, base[1] + 10, base[2] + 10)
            txt = TEXT
        elif self.variant == "danger":
            base = DANGER
            hover = (min(255, base[0] + 20), min(255, base[1] + 20), min(255, base[2] + 20))
            txt = (10, 12, 18)
        else:
            base = PANEL_2
            hover = (base[0] + 10, base[1] + 10, base[2] + 10)
            txt = TEXT

        fill = hover if self.hovered else base
        y_off = 2 if self.pressed else 0

        draw_shadow_rect(surface, self.rect.move(0, y_off), radius=RADIUS, offset=(0, 6), alpha=120)
        draw_round_rect(surface, self.rect.move(0, y_off), fill, radius=RADIUS)
        pg.draw.rect(surface, (255, 255, 255, 40), self.rect.move(0, y_off), width=2, border_radius=RADIUS)

        label = FONT_MD.render(self.label, True, txt)
        blit_center(surface, label, self.rect.move(0, y_off).center)


class TextInput:
    def __init__(self, rect, placeholder="Type here...", allow="any"):
        self.rect = pg.Rect(rect)
        self.placeholder = placeholder
        self.value = ""
        self.focused = False
        self.allow = allow
        self.cursor_timer = 0.0
        self.cursor_on = True

    def handle_event(self, event):
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            self.focused = self.rect.collidepoint(event.pos)

        if event.type == pg.KEYDOWN and self.focused:
            if event.key == pg.K_BACKSPACE:
                self.value = self.value[:-1]
            elif event.key == pg.K_RETURN:
                return
            else:
                ch = event.unicode
                if not ch:
                    return
                if self.allow == "digits" and not ch.isdigit():
                    return
                if ch.isprintable():
                    self.value += ch

    def update(self, dt):
        if not self.focused:
            self.cursor_on = False
            self.cursor_timer = 0
            return
        self.cursor_timer += dt
        if self.cursor_timer >= 0.5:
            self.cursor_timer = 0.0
            self.cursor_on = not self.cursor_on

    def draw(self, surface):
        draw_shadow_rect(surface, self.rect, radius=RADIUS, offset=(0, 6), alpha=90)
        draw_round_rect(surface, self.rect, PANEL_2, radius=RADIUS)
        pg.draw.rect(surface, ACCENT if self.focused else BORDER, self.rect, width=2, border_radius=RADIUS)

        txt = self.value if self.value else self.placeholder
        col = TEXT if self.value else TEXT_MUTED

        pad = 14
        t = FONT_MD.render(txt, True, col)
        surface.blit(t, (self.rect.x + pad, self.rect.y + (self.rect.h - t.get_height()) // 2))

        if self.focused and self.cursor_on:
            cx = self.rect.x + pad + t.get_width() + 2
            cy = self.rect.y + 12
            pg.draw.line(surface, TEXT, (cx, cy), (cx, cy + self.rect.h - 24), 2)