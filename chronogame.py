import pygame as pg
import sys
import random

# Initialize Pygame
pg.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 150, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 100)
YELLOW = (255, 255, 100)
DARK_GRAY = (40, 40, 40)
LIGHT_GRAY = (200, 200, 200)
FONT_LARGE = pg.font.Font(None, 48)
FONT_MEDIUM = pg.font.Font(None, 36)
FONT_SMALL = pg.font.Font(None, 24)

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
                if event.key == pg.K_ESCAPE:
                    if self.state == PUZZLE:
                        self.state = GAMEPLAY
                        self.eras[self.current_era].puzzle_triggered = False
                    elif self.state == WIN:
                        pg.quit()
                        sys.exit()
                elif self.state == TITLE:
                    if event.key == pg.K_SPACE:
                        self.state = ERA_SELECTION
                elif self.state == ERA_SELECTION:
                    if event.key == pg.K_1 and "Ancient Egypt" not in self.fixed_eras:
                        self.current_era = "Ancient Egypt"
                        self.state = GAMEPLAY
                    elif event.key == pg.K_2 and "Medieval Europe" not in self.fixed_eras:
                        self.current_era = "Medieval Europe"
                        self.state = GAMEPLAY
                    elif event.key == pg.K_3 and "Space Age" not in self.fixed_eras:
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
                    self.eras[self.current_era].puzzle_triggered = False
        elif self.state == PUZZLE:
            self.eras[self.current_era].update()
            if self.eras[self.current_era].puzzle_solved and self.eras[self.current_era].fixed:
                # Small delay before returning to show success message
                if self.eras[self.current_era].feedback_timer < 60:
                    self.state = GAMEPLAY
                    self.eras[self.current_era].puzzle_triggered = False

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
        # Title with background
        title_text = FONT_LARGE.render("ChronoQuest: Fractures in Time", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 250))
        pg.draw.rect(self.screen, DARK_GRAY, title_rect.inflate(40, 20))
        self.screen.blit(title_text, title_rect)
        
        # Subtitle
        subtitle_text = FONT_SMALL.render("Repair the timeline across multiple eras", True, LIGHT_GRAY)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH//2, 310))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # Start instruction
        start_text = FONT_MEDIUM.render("Press SPACE to start", True, GREEN)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH//2, 400))
        pg.draw.rect(self.screen, DARK_GRAY, start_rect.inflate(30, 15))
        self.screen.blit(start_text, start_rect)

    def draw_era_selection(self):
        title_text = FONT_LARGE.render("Select an Era to Repair", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 100))
        pg.draw.rect(self.screen, DARK_GRAY, title_rect.inflate(40, 20))
        self.screen.blit(title_text, title_rect)
        
        y_pos = 200
        eras_list = [
            ("1", "Ancient Egypt", "Ancient Egypt" in self.fixed_eras),
            ("2", "Medieval Europe", "Medieval Europe" in self.fixed_eras),
            ("3", "Space Age", "Space Age" in self.fixed_eras)
        ]
        
        for num, name, fixed in eras_list:
            color = GREEN if fixed else WHITE
            status = " [FIXED]" if fixed else ""
            era_text = FONT_MEDIUM.render(f"{num}. {name}{status}", True, color)
            era_rect = era_text.get_rect(center=(SCREEN_WIDTH//2, y_pos))
            pg.draw.rect(self.screen, DARK_GRAY, era_rect.inflate(30, 15))
            self.screen.blit(era_text, era_rect)
            y_pos += 80
        
        # Instructions
        if len(self.fixed_eras) < len(self.eras):
            hint_text = FONT_SMALL.render("Press number key to select era", True, LIGHT_GRAY)
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, 550))
            self.screen.blit(hint_text, hint_rect)

    def draw_win(self):
        win_text = FONT_LARGE.render("Timeline Repaired! You Win!", True, GREEN)
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH//2, 250))
        pg.draw.rect(self.screen, DARK_GRAY, win_rect.inflate(50, 30))
        self.screen.blit(win_text, win_rect)
        
        congrats_text = FONT_MEDIUM.render("All eras have been successfully restored!", True, YELLOW)
        congrats_rect = congrats_text.get_rect(center=(SCREEN_WIDTH//2, 320))
        self.screen.blit(congrats_text, congrats_rect)
        
        quit_text = FONT_MEDIUM.render("Press ESC to quit", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH//2, 400))
        pg.draw.rect(self.screen, DARK_GRAY, quit_rect.inflate(30, 15))
        self.screen.blit(quit_text, quit_rect)

class Era:
    def __init__(self, name, background_color, npc_name, puzzle_type):
        self.name = name
        self.background_color = background_color
        self.npc_name = npc_name
        self.puzzle_type = puzzle_type
        self.player_pos = [SCREEN_WIDTH//2, SCREEN_HEIGHT - 100]
        self.npc_pos = [SCREEN_WIDTH//2, 200]
        self.puzzle_triggered = False
        self.puzzle_solved = False
        self.fixed = False
        self.dialogue = f"Welcome to {self.name}! I am {self.npc_name}. Solve my puzzle to fix the timeline."
        self.interaction_distance = 80

    def handle_input(self, event):
        speed = 8
        if event.key == pg.K_LEFT:
            self.player_pos[0] = max(30, self.player_pos[0] - speed)
        elif event.key == pg.K_RIGHT:
            self.player_pos[0] = min(SCREEN_WIDTH - 30, self.player_pos[0] + speed)
        elif event.key == pg.K_UP:
            self.player_pos[1] = max(30, self.player_pos[1] - speed)
        elif event.key == pg.K_DOWN:
            self.player_pos[1] = min(SCREEN_HEIGHT - 30, self.player_pos[1] + speed)
        elif event.key == pg.K_SPACE:
            distance = ((self.player_pos[0] - self.npc_pos[0])**2 + (self.player_pos[1] - self.npc_pos[1])**2)**0.5
            if distance < self.interaction_distance:
                self.puzzle_triggered = True

    def update(self):
        pass

    def draw(self, screen):
        screen.fill(self.background_color)
        
        # Draw ground/platform
        pg.draw.rect(screen, DARK_GRAY, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
        
        # Draw NPC with indicator
        pg.draw.circle(screen, RED, self.npc_pos, 25)
        pg.draw.circle(screen, WHITE, self.npc_pos, 25, 3)
        
        # Draw interaction indicator if close
        distance = ((self.player_pos[0] - self.npc_pos[0])**2 + (self.player_pos[1] - self.npc_pos[1])**2)**0.5
        if distance < self.interaction_distance:
            indicator_text = FONT_SMALL.render("Press SPACE to interact", True, YELLOW)
            indicator_rect = indicator_text.get_rect(center=(self.npc_pos[0], self.npc_pos[1] - 50))
            pg.draw.rect(screen, DARK_GRAY, indicator_rect.inflate(20, 10))
            screen.blit(indicator_text, indicator_rect)
        
        # Draw player
        pg.draw.circle(screen, BLUE, self.player_pos, 20)
        pg.draw.circle(screen, WHITE, self.player_pos, 20, 2)
        
        # Draw UI panel at top
        ui_panel = pg.Rect(0, 0, SCREEN_WIDTH, 120)
        pg.draw.rect(screen, DARK_GRAY, ui_panel)
        pg.draw.line(screen, LIGHT_GRAY, (0, 120), (SCREEN_WIDTH, 120), 2)
        
        # Era name
        name_text = FONT_MEDIUM.render(self.name, True, YELLOW)
        screen.blit(name_text, (20, 15))
        
        # NPC name
        npc_text = FONT_SMALL.render(f"NPC: {self.npc_name}", True, LIGHT_GRAY)
        screen.blit(npc_text, (20, 55))
        
        # Dialogue (wrapped)
        dialogue_lines = self._wrap_text(self.dialogue, FONT_SMALL, SCREEN_WIDTH - 40)
        for i, line in enumerate(dialogue_lines):
            dialogue_surface = FONT_SMALL.render(line, True, WHITE)
            screen.blit(dialogue_surface, (20, 80 + i * 25))
        
        # Instructions
        instructions = [
            "Arrow Keys: Move",
            "SPACE: Interact",
            "ESC: Back to menu"
        ]
        for i, inst in enumerate(instructions):
            inst_text = FONT_SMALL.render(inst, True, LIGHT_GRAY)
            screen.blit(inst_text, (SCREEN_WIDTH - 200, 20 + i * 25))
    
    def _wrap_text(self, text, font, max_width):
        """Wrap text to fit within max_width"""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_surface = font.render(test_line, True, WHITE)
            if test_surface.get_width() <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines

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
        self.feedback = ""
        self.feedback_timer = 0

    def handle_puzzle_input(self, event):
        if event.key == pg.K_RETURN:
            if self.user_input.lower().strip() == self.answer:
                self.puzzle_solved = True
                self.fixed = True
                self.feedback = "Correct! Timeline fracture repaired!"
                self.feedback_timer = 120
            else:
                self.feedback = "Incorrect. Try again!"
                self.feedback_timer = 60
            self.user_input = ""
        elif event.key == pg.K_BACKSPACE:
            self.user_input = self.user_input[:-1]
            self.feedback = ""
        elif event.unicode.isprintable() and len(self.user_input) < 30:
            self.user_input += event.unicode
            self.feedback = ""
    
    def update(self):
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
        else:
            self.feedback = ""

    def draw_puzzle(self, screen):
        screen.fill(DARK_GRAY)
        
        # Title
        title_text = FONT_LARGE.render(f"{self.name} - Riddle Challenge", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 80))
        pg.draw.rect(screen, BLACK, title_rect.inflate(40, 20))
        screen.blit(title_text, title_rect)
        
        # NPC name
        npc_text = FONT_MEDIUM.render(f"{self.npc_name} asks:", True, LIGHT_GRAY)
        npc_rect = npc_text.get_rect(center=(SCREEN_WIDTH//2, 140))
        screen.blit(npc_text, npc_rect)
        
        # Riddle (wrapped)
        riddle_lines = self._wrap_text(self.riddle, FONT_MEDIUM, SCREEN_WIDTH - 100)
        riddle_y = 220
        for line in riddle_lines:
            riddle_surface = FONT_MEDIUM.render(line, True, WHITE)
            riddle_rect = riddle_surface.get_rect(center=(SCREEN_WIDTH//2, riddle_y))
            screen.blit(riddle_surface, riddle_rect)
            riddle_y += 40
        
        # Input box
        input_label = FONT_MEDIUM.render("Your Answer:", True, GREEN)
        input_label_rect = input_label.get_rect(center=(SCREEN_WIDTH//2, 380))
        screen.blit(input_label, input_label_rect)
        
        input_box = pg.Rect(SCREEN_WIDTH//2 - 300, 410, 600, 50)
        pg.draw.rect(screen, BLACK, input_box)
        pg.draw.rect(screen, WHITE, input_box, 3)
        
        input_text = FONT_MEDIUM.render(self.user_input, True, WHITE)
        input_text_rect = input_text.get_rect(center=input_box.center)
        screen.blit(input_text, input_text_rect)
        
        # Feedback
        if self.feedback:
            feedback_color = GREEN if "Correct" in self.feedback else RED
            feedback_text = FONT_MEDIUM.render(self.feedback, True, feedback_color)
            feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH//2, 480))
            pg.draw.rect(screen, BLACK, feedback_rect.inflate(30, 15))
            screen.blit(feedback_text, feedback_rect)
        
        # Instructions
        hint_text = FONT_SMALL.render("Type your answer and press Enter to submit", True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, 540))
        screen.blit(hint_text, hint_rect)
        
        esc_text = FONT_SMALL.render("Press ESC to cancel", True, LIGHT_GRAY)
        esc_rect = esc_text.get_rect(center=(SCREEN_WIDTH//2, 570))
        screen.blit(esc_text, esc_rect)

class MedievalEurope(Era):
    def __init__(self):
        super().__init__("Medieval Europe", (100, 100, 100), "King Arthur", "math")
        self.question = "What is 15 + 27?"
        self.answer = 42
        self.user_input = ""
        self.feedback = ""
        self.feedback_timer = 0

    def handle_puzzle_input(self, event):
        if event.key == pg.K_RETURN:
            try:
                if int(self.user_input) == self.answer:
                    self.puzzle_solved = True
                    self.fixed = True
                    self.feedback = "Correct! Timeline fracture repaired!"
                    self.feedback_timer = 120
                else:
                    self.feedback = "Incorrect. Try again!"
                    self.feedback_timer = 60
            except:
                self.feedback = "Please enter a valid number!"
                self.feedback_timer = 60
            self.user_input = ""
        elif event.key == pg.K_BACKSPACE:
            self.user_input = self.user_input[:-1]
            self.feedback = ""
        elif event.unicode.isdigit() and len(self.user_input) < 10:
            self.user_input += event.unicode
            self.feedback = ""
    
    def update(self):
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
        else:
            self.feedback = ""

    def draw_puzzle(self, screen):
        screen.fill(DARK_GRAY)
        
        # Title
        title_text = FONT_LARGE.render(f"{self.name} - Math Challenge", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 80))
        pg.draw.rect(screen, BLACK, title_rect.inflate(40, 20))
        screen.blit(title_text, title_rect)
        
        # NPC name
        npc_text = FONT_MEDIUM.render(f"{self.npc_name} asks:", True, LIGHT_GRAY)
        npc_rect = npc_text.get_rect(center=(SCREEN_WIDTH//2, 140))
        screen.blit(npc_text, npc_rect)
        
        # Question
        question_text = FONT_LARGE.render(self.question, True, WHITE)
        question_rect = question_text.get_rect(center=(SCREEN_WIDTH//2, 250))
        screen.blit(question_text, question_rect)
        
        # Input box
        input_label = FONT_MEDIUM.render("Your Answer:", True, GREEN)
        input_label_rect = input_label.get_rect(center=(SCREEN_WIDTH//2, 320))
        screen.blit(input_label, input_label_rect)
        
        input_box = pg.Rect(SCREEN_WIDTH//2 - 200, 350, 400, 60)
        pg.draw.rect(screen, BLACK, input_box)
        pg.draw.rect(screen, WHITE, input_box, 3)
        
        input_text = FONT_MEDIUM.render(self.user_input, True, WHITE)
        input_text_rect = input_text.get_rect(center=input_box.center)
        screen.blit(input_text, input_text_rect)
        
        # Feedback
        if self.feedback:
            feedback_color = GREEN if "Correct" in self.feedback else RED
            feedback_text = FONT_MEDIUM.render(self.feedback, True, feedback_color)
            feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH//2, 450))
            pg.draw.rect(screen, BLACK, feedback_rect.inflate(30, 15))
            screen.blit(feedback_text, feedback_rect)
        
        # Instructions
        hint_text = FONT_SMALL.render("Enter the number and press Enter to submit", True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, 520))
        screen.blit(hint_text, hint_rect)
        
        esc_text = FONT_SMALL.render("Press ESC to cancel", True, LIGHT_GRAY)
        esc_rect = esc_text.get_rect(center=(SCREEN_WIDTH//2, 550))
        screen.blit(esc_text, esc_rect)

class SpaceAge(Era):
    def __init__(self):
        super().__init__("Space Age", (0, 0, 50), "Neil Armstrong", "sequence")
        self.sequence = [1, 1, 2, 3, 5, 8]
        self.next_number = 13
        self.user_input = ""
        self.feedback = ""
        self.feedback_timer = 0

    def handle_puzzle_input(self, event):
        if event.key == pg.K_RETURN:
            try:
                if int(self.user_input) == self.next_number:
                    self.puzzle_solved = True
                    self.fixed = True
                    self.feedback = "Correct! Timeline fracture repaired!"
                    self.feedback_timer = 120
                else:
                    self.feedback = "Incorrect. Try again!"
                    self.feedback_timer = 60
            except:
                self.feedback = "Please enter a valid number!"
                self.feedback_timer = 60
            self.user_input = ""
        elif event.key == pg.K_BACKSPACE:
            self.user_input = self.user_input[:-1]
            self.feedback = ""
        elif event.unicode.isdigit() and len(self.user_input) < 10:
            self.user_input += event.unicode
            self.feedback = ""
    
    def update(self):
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
        else:
            self.feedback = ""

    def draw_puzzle(self, screen):
        screen.fill(DARK_GRAY)
        
        # Title
        title_text = FONT_LARGE.render(f"{self.name} - Sequence Challenge", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 80))
        pg.draw.rect(screen, BLACK, title_rect.inflate(40, 20))
        screen.blit(title_text, title_rect)
        
        # NPC name
        npc_text = FONT_MEDIUM.render(f"{self.npc_name} asks:", True, LIGHT_GRAY)
        npc_rect = npc_text.get_rect(center=(SCREEN_WIDTH//2, 140))
        screen.blit(npc_text, npc_rect)
        
        # Sequence
        seq_text = FONT_LARGE.render("Complete the sequence:", True, WHITE)
        seq_rect = seq_text.get_rect(center=(SCREEN_WIDTH//2, 220))
        screen.blit(seq_text, seq_rect)
        
        numbers_text = FONT_LARGE.render("1, 1, 2, 3, 5, 8, ?", True, GREEN)
        numbers_rect = numbers_text.get_rect(center=(SCREEN_WIDTH//2, 280))
        screen.blit(numbers_text, numbers_rect)
        
        # Input box
        input_label = FONT_MEDIUM.render("Next number:", True, GREEN)
        input_label_rect = input_label.get_rect(center=(SCREEN_WIDTH//2, 350))
        screen.blit(input_label, input_label_rect)
        
        input_box = pg.Rect(SCREEN_WIDTH//2 - 200, 380, 400, 60)
        pg.draw.rect(screen, BLACK, input_box)
        pg.draw.rect(screen, WHITE, input_box, 3)
        
        input_text = FONT_MEDIUM.render(self.user_input, True, WHITE)
        input_text_rect = input_text.get_rect(center=input_box.center)
        screen.blit(input_text, input_text_rect)
        
        # Feedback
        if self.feedback:
            feedback_color = GREEN if "Correct" in self.feedback else RED
            feedback_text = FONT_MEDIUM.render(self.feedback, True, feedback_color)
            feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH//2, 480))
            pg.draw.rect(screen, BLACK, feedback_rect.inflate(30, 15))
            screen.blit(feedback_text, feedback_rect)
        
        # Instructions
        hint_text = FONT_SMALL.render("Enter the next number and press Enter to submit", True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, 550))
        screen.blit(hint_text, hint_rect)
        
        esc_text = FONT_SMALL.render("Press ESC to cancel", True, LIGHT_GRAY)
        esc_rect = esc_text.get_rect(center=(SCREEN_WIDTH//2, 580))
        screen.blit(esc_text, esc_rect)

if __name__ == "__main__":
    game = Game()
    game.run()
