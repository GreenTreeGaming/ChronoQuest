import pygame as pg
from settings import SHADOW

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def draw_round_rect(surface, rect, color, radius=14):
    pg.draw.rect(surface, color, rect, border_radius=radius)

def draw_shadow_rect(surface, rect, radius=14, offset=(0, 6), alpha=140):
    shadow = pg.Surface((rect.w, rect.h), pg.SRCALPHA)
    shadow.fill((0, 0, 0, 0))
    pg.draw.rect(shadow, (*SHADOW, alpha), shadow.get_rect(), border_radius=radius)
    surface.blit(shadow, (rect.x + offset[0], rect.y + offset[1]))

def blit_center(surface, text_surf, center):
    r = text_surf.get_rect(center=center)
    surface.blit(text_surf, r)

def text(surface, font, s, color, x, y):
    surf = font.render(s, True, color)
    surface.blit(surf, (x, y))
    return surf.get_rect(topleft=(x, y))

def wrap_text(font, s, max_w):
    words = s.split(" ")
    lines = []
    cur = []
    cur_w = 0
    space_w = font.size(" ")[0]
    for w in words:
        w_w = font.size(w)[0]
        if cur and cur_w + space_w + w_w > max_w:
            lines.append(" ".join(cur))
            cur = [w]
            cur_w = w_w
        else:
            cur_w = (cur_w + space_w + w_w) if cur else w_w
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    return lines