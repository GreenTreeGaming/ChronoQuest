import pygame as pg
import sys
import random

# Initialize Pygame
pg.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
FONT = pg.font.Font(None, 36)

# Game states
TITLE = 0
ERA_SELECTION = 1
GAMEPLAY = 2
PUZZLE = 3
WIN = 4

class Game:
    def __init__(self):
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption("ChronoQuest: Fractures in Time")
        self.clock = pg.time.Clock()
        self.state = TITLE
        self.current_era = None
        self.eras = {
            "Ancient Egypt": AncientEgypt(),
            "Medieval Europe": MedievalEurope(),
            "Space Age": SpaceAge()
        }
        self.fixed_eras = set()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

    def handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            elif event.type == pg.KEYDOWN:
                if self.state == TITLE:
                    if event.key == pg.K_SPACE:
                        self.state = ERA_SELECTION
                elif self.state == ERA_SELECTION:
                    if event.key == pg.K_1:
                        self.current_era = "Ancient Egypt"
                        self.state = GAMEPLAY
                    elif event.key == pg.K_2:
                        self.current_era = "Medieval Europe"
                        self.state = GAMEPLAY
                    elif event.key == pg.K_3:
                        self.current_era = "Space Age"
                        self.state = GAMEPLAY
                elif self.state == GAMEPLAY:
                    self.eras[self.current_era].handle_input(event)
                elif self.state == PUZZLE:
                    self.eras[self.current_era].handle_puzzle_input(event)

    def update(self):
        if self.state == GAMEPLAY:
            self.eras[self.current_era].update()
            if self.eras[self.current_era].puzzle_triggered:
                self.state = PUZZLE
            if self.eras[self.current_era].fixed:
                self.fixed_eras.add(self.current_era)
                if len(self.fixed_eras) == len(self.eras):
                    self.state = WIN
                else:
                    self.state = ERA_SELECTION
        elif self.state == PUZZLE:
            if self.eras[self.current_era].puzzle_solved:
                self.state = GAMEPLAY

    def draw(self):
        self.screen.fill(BLACK)
        if self.state == TITLE:
            self.draw_title()
        elif self.state == ERA_SELECTION:
            self.draw_era_selection()
        elif self.state == GAMEPLAY:
            self.eras[self.current_era].draw(self.screen)
        elif self.state == PUZZLE:
            self.eras[self.current_era].draw_puzzle(self.screen)
        elif self.state == WIN:
            self.draw_win()
        pg.display.flip()

    def draw_title(self):
        title_text = FONT.render("ChronoQuest: Fractures in Time", True, WHITE)
        self.screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 200))
        start_text = FONT.render("Press SPACE to start", True, WHITE)
        self.screen.blit(start_text, (SCREEN_WIDTH//2 - start_text.get_width()//2, 300))

    def draw_era_selection(self):
        title_text = FONT.render("Select Era:", True, WHITE)
        self.screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 150))
        egypt_text = FONT.render("1. Ancient Egypt", True, WHITE)
        self.screen.blit(egypt_text, (SCREEN_WIDTH//2 - egypt_text.get_width()//2, 250))
        europe_text = FONT.render("2. Medieval Europe", True, WHITE)
        self.screen.blit(europe_text, (SCREEN_WIDTH//2 - europe_text.get_width()//2, 300))
        space_text = FONT.render("3. Space Age", True, WHITE)
        self.screen.blit(space_text, (SCREEN_WIDTH//2 - space_text.get_width()//2, 350))

    def draw_win(self):
        win_text = FONT.render("Timeline Repaired! You Win!", True, GREEN)
        self.screen.blit(win_text, (SCREEN_WIDTH//2 - win_text.get_width()//2, 250))
        quit_text = FONT.render("Press ESC to quit", True, WHITE)
        self.screen.blit(quit_text, (SCREEN_WIDTH//2 - quit_text.get_width()//2, 350))

class Era:
    def __init__(self, name, background_color, npc_name, puzzle_type):
        self.name = name
        self.background_color = background_color
        self.npc_name = npc_name
        self.puzzle_type = puzzle_type
        self.player_pos = [400, 500]
        self.npc_pos = [400, 200]
        self.puzzle_triggered = False
        self.puzzle_solved = False
        self.fixed = False
        self.dialogue = f"Welcome to {self.name}! I am {self.npc_name}. Solve my puzzle to fix the timeline."

    def handle_input(self, event):
        if event.key == pg.K_LEFT:
            self.player_pos[0] -= 10
        elif event.key == pg.K_RIGHT:
            self.player_pos[0] += 10
        elif event.key == pg.K_UP:
            self.player_pos[1] -= 10
        elif event.key == pg.K_DOWN:
            self.player_pos[1] += 10
        elif event.key == pg.K_SPACE:
            if abs(self.player_pos[0] - self.npc_pos[0]) < 50 and abs(self.player_pos[1] - self.npc_pos[1]) < 50:
                self.puzzle_triggered = True

    def update(self):
        pass

    def draw(self, screen):
        screen.fill(self.background_color)
        # Draw player
        pg.draw.circle(screen, BLUE, self.player_pos, 20)
        # Draw NPC
        pg.draw.circle(screen, RED, self.npc_pos, 20)
        # Draw text
        name_text = FONT.render(self.name, True, WHITE)
        screen.blit(name_text, (10, 10))
        dialogue_text = FONT.render(self.dialogue, True, WHITE)
        screen.blit(dialogue_text, (10, 50))

    def handle_puzzle_input(self, event):
        pass

    def draw_puzzle(self, screen):
        pass

class AncientEgypt(Era):
    def __init__(self):
        super().__init__("Ancient Egypt", (210, 180, 140), "Cleopatra", "riddle")
        self.riddle = "I have keys but open no locks. I have space but no room. You can enter, but not go outside. What am I?"
        self.answer = "keyboard"
        self.user_input = ""

    def handle_puzzle_input(self, event):
        if event.key == pg.K_RETURN:
            if self.user_input.lower() == self.answer:
                self.puzzle_solved = True
                self.fixed = True
            self.user_input = ""
        elif event.key == pg.K_BACKSPACE:
            self.user_input = self.user_input[:-1]
        else:
            self.user_input += event.unicode

    def draw_puzzle(self, screen):
        screen.fill(BLACK)
        riddle_text = FONT.render(self.riddle, True, WHITE)
        screen.blit(riddle_text, (50, 200))
        input_text = FONT.render("Answer: " + self.user_input, True, WHITE)
        screen.blit(input_text, (50, 300))
        hint_text = FONT.render("Press Enter to submit", True, WHITE)
        screen.blit(hint_text, (50, 400))

class MedievalEurope(Era):
    def __init__(self):
        super().__init__("Medieval Europe", (100, 100, 100), "King Arthur", "math")
        self.question = "What is 15 + 27?"
        self.answer = 42
        self.user_input = ""

    def handle_puzzle_input(self, event):
        if event.key == pg.K_RETURN:
            try:
                if int(self.user_input) == self.answer:
                    self.puzzle_solved = True
                    self.fixed = True
            except:
                pass
            self.user_input = ""
        elif event.key == pg.K_BACKSPACE:
            self.user_input = self.user_input[:-1]
        elif event.unicode.isdigit():
            self.user_input += event.unicode

    def draw_puzzle(self, screen):
        screen.fill(BLACK)
        question_text = FONT.render(self.question, True, WHITE)
        screen.blit(question_text, (50, 200))
        input_text = FONT.render("Answer: " + self.user_input, True, WHITE)
        screen.blit(input_text, (50, 300))

class SpaceAge(Era):
    def __init__(self):
        super().__init__("Space Age", (0, 0, 50), "Neil Armstrong", "sequence")
        self.sequence = [1, 1, 2, 3, 5, 8]
        self.next_number = 13
        self.user_input = ""

    def handle_puzzle_input(self, event):
        if event.key == pg.K_RETURN:
            try:
                if int(self.user_input) == self.next_number:
                    self.puzzle_solved = True
                    self.fixed = True
            except:
                pass
            self.user_input = ""
        elif event.key == pg.K_BACKSPACE:
            self.user_input = self.user_input[:-1]
        elif event.unicode.isdigit():
            self.user_input += event.unicode

    def draw_puzzle(self, screen):
        screen.fill(BLACK)
        seq_text = FONT.render("Complete the sequence: 1, 1, 2, 3, 5, 8, ?", True, WHITE)
        screen.blit(seq_text, (50, 200))
        input_text = FONT.render("Next number: " + self.user_input, True, WHITE)
        screen.blit(input_text, (50, 300))

if __name__ == "__main__":
    game = Game()
    game.run()