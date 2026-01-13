import pygame as pg
import math
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER, NPC
from utils import draw_round_rect, draw_shadow_rect

class Era:
    def __init__(self, name, bg_top, bg_bottom, npc_name):
        self.name = name
        self.bg_top = bg_top
        self.bg_bottom = bg_bottom
        self.npc_name = npc_name

        self.player = pg.Vector2(SCREEN_WIDTH * 0.5, SCREEN_HEIGHT * 0.82)
        self.npc = pg.Vector2(SCREEN_WIDTH * 0.5, SCREEN_HEIGHT * 0.38)

        self.puzzle_triggered = False
        self.puzzle_solved = False
        self.fixed = False

        self.dialogue = f"Greetings, Agent. I am {self.npc_name}. Interact to stabilize this era."

    def puzzle_prompt(self):
        return "Puzzle", "Answer:"

    def puzzle_allow(self):
        return "any"

    def validate_answer(self, s: str) -> bool:
        return False

    def reset_interaction(self):
        self.puzzle_triggered = False
        self.puzzle_solved = False

    def update(self, dt):
        pass

    def draw_background(self, surface, t):
        for y in range(0, SCREEN_HEIGHT, 4):
            k = y / SCREEN_HEIGHT
            r = int(self.bg_top[0] + (self.bg_bottom[0] - self.bg_top[0]) * k)
            g = int(self.bg_top[1] + (self.bg_bottom[1] - self.bg_top[1]) * k)
            b = int(self.bg_top[2] + (self.bg_bottom[2] - self.bg_top[2]) * k)
            pg.draw.rect(surface, (r, g, b), (0, y, SCREEN_WIDTH, 4))

        for i in range(18):
            x = (math.sin(t * 0.6 + i * 1.7) * 0.5 + 0.5) * SCREEN_WIDTH
            y = (math.cos(t * 0.7 + i * 1.3) * 0.5 + 0.5) * (SCREEN_HEIGHT - 120) + 90
            pg.draw.circle(surface, (255, 255, 255, 25), (int(x), int(y)), 2)

    def draw_entities(self, surface):
        npc_pos = (int(self.npc.x), int(self.npc.y))
        glow = pg.Surface((120, 120), pg.SRCALPHA)
        pg.draw.circle(glow, (*NPC, 40), (60, 60), 34)
        surface.blit(glow, (npc_pos[0] - 60, npc_pos[1] - 60))

        diamond = [(npc_pos[0], npc_pos[1] - 18),
                   (npc_pos[0] + 18, npc_pos[1]),
                   (npc_pos[0], npc_pos[1] + 18),
                   (npc_pos[0] - 18, npc_pos[1])]
        pg.draw.polygon(surface, NPC, diamond)
        pg.draw.polygon(surface, (255, 255, 255, 80), diamond, 2)

        pr = pg.Rect(0, 0, 42, 42)
        pr.center = (int(self.player.x), int(self.player.y))
        draw_shadow_rect(surface, pr, radius=12, offset=(0, 6), alpha=120)
        draw_round_rect(surface, pr, PLAYER, radius=12)
        pg.draw.rect(surface, (255, 255, 255, 80), pr, 2, border_radius=12)

    def can_interact(self):
        return self.player.distance_to(self.npc) < 85