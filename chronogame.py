import pygame as pg
import sys
import random

# Initialize Pygame
pg.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 150, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 100)
YELLOW = (255, 255, 100)
ORANGE = (255, 165, 0)
PURPLE = (200, 100, 255)
DARK_GRAY = (40, 40, 40)
LIGHT_GRAY = (200, 200, 200)
FONT_LARGE = pg.font.Font(None, 56)
FONT_MEDIUM = pg.font.Font(None, 36)
FONT_SMALL = pg.font.Font(None, 28)
FONT_TINY = pg.font.Font(None, 20)

# Game states
TITLE = 0
CHARACTER_SELECTION = 1
ERA_SELECTION = 2
GAMEPLAY = 3
PUZZLE = 4
WIN = 5

# Character definitions
CHARACTERS = {
    "Time Agent": {
        "color": BLUE,
        "description": "A skilled temporal operative with advanced technology"
    },
    "Historian": {
        "color": PURPLE,
        "description": "A scholar who knows the secrets of history"
    },
    "Archaeologist": {
        "color": ORANGE,
        "description": "An expert in ancient civilizations and artifacts"
    },
    "Scientist": {
        "color": GREEN,
        "description": "A brilliant mind who understands temporal mechanics"
    }
}

class Game:
    def __init__(self):
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption("ChronoQuest: Fractures in Time")
        self.clock = pg.time.Clock()
        self.state = TITLE
        self.current_era = None
        self.selected_character = None
        self.eras = {
            "Ancient Egypt": AncientEgypt(),
            "Medieval Europe": MedievalEurope(),
            "Han Dynasty": HanDynasty(),
            "Scientific Revolution": ScientificRevolution(),
            "World War 2": WorldWar2(),
            "Space Age": SpaceAge()
        }
        self.fixed_eras = set()
        self.era_buttons = {}
        self.character_buttons = {}
        self.hovered_era = None
        self.hovered_character = None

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
            elif event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse button
                    mouse_pos = event.pos
                    if self.state == CHARACTER_SELECTION:
                        for char_name, button_rect in self.character_buttons.items():
                            if button_rect.collidepoint(mouse_pos):
                                self.selected_character = char_name
                                self.state = ERA_SELECTION
                                break
                    elif self.state == ERA_SELECTION:
                        for era_name, button_rect in self.era_buttons.items():
                            if button_rect.collidepoint(mouse_pos) and era_name not in self.fixed_eras:
                                self.current_era = era_name
                                self.state = GAMEPLAY
                                break
            elif event.type == pg.MOUSEMOTION:
                mouse_pos = event.pos
                if self.state == ERA_SELECTION:
                    self.hovered_era = None
                    for era_name, button_rect in self.era_buttons.items():
                        if button_rect.collidepoint(mouse_pos) and era_name not in self.fixed_eras:
                            self.hovered_era = era_name
                            break
                elif self.state == CHARACTER_SELECTION:
                    self.hovered_character = None
                    for char_name, button_rect in self.character_buttons.items():
                        if button_rect.collidepoint(mouse_pos):
                            self.hovered_character = char_name
                            break
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    if self.state == PUZZLE:
                        self.state = GAMEPLAY
                        self.eras[self.current_era].puzzle_triggered = False
                    elif self.state == ERA_SELECTION:
                        self.state = CHARACTER_SELECTION
                    elif self.state == WIN:
                        pg.quit()
                        sys.exit()
                elif self.state == TITLE:
                    if event.key == pg.K_SPACE:
                        self.state = CHARACTER_SELECTION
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
                if self.eras[self.current_era].feedback_timer < 60:
                    self.state = GAMEPLAY
                    self.eras[self.current_era].puzzle_triggered = False

    def draw(self):
        self.screen.fill(BLACK)
        if self.state == TITLE:
            self.draw_title()
        elif self.state == CHARACTER_SELECTION:
            self.draw_character_selection()
        elif self.state == ERA_SELECTION:
            self.draw_era_selection()
        elif self.state == GAMEPLAY:
            self.eras[self.current_era].draw(self.screen, self.selected_character)
        elif self.state == PUZZLE:
            self.eras[self.current_era].draw_puzzle(self.screen)
        elif self.state == WIN:
            self.draw_win()
        pg.display.flip()

    def draw_title(self):
        # Title with background
        title_text = FONT_LARGE.render("ChronoQuest: Fractures in Time", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 280))
        pg.draw.rect(self.screen, DARK_GRAY, title_rect.inflate(50, 25))
        pg.draw.rect(self.screen, YELLOW, title_rect.inflate(50, 25), 3)
        self.screen.blit(title_text, title_rect)
        
        # Subtitle
        subtitle_text = FONT_MEDIUM.render("Repair the timeline across multiple historical eras", True, LIGHT_GRAY)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH//2, 350))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # Start instruction
        start_text = FONT_MEDIUM.render("Press SPACE to start", True, GREEN)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH//2, 450))
        pg.draw.rect(self.screen, DARK_GRAY, start_rect.inflate(30, 15))
        pg.draw.rect(self.screen, GREEN, start_rect.inflate(30, 15), 2)
        self.screen.blit(start_text, start_rect)

    def draw_character_selection(self):
        title_text = FONT_LARGE.render("Choose Your Character", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 80))
        pg.draw.rect(self.screen, DARK_GRAY, title_rect.inflate(40, 20))
        self.screen.blit(title_text, title_rect)
        
        self.character_buttons = {}
        char_names = list(CHARACTERS.keys())
        y_start = 180
        button_width = 500
        button_height = 100
        
        for i, char_name in enumerate(char_names):
            char_info = CHARACTERS[char_name]
            y_pos = y_start + i * 130
            
            button_rect = pg.Rect(SCREEN_WIDTH//2 - button_width//2, y_pos, button_width, button_height)
            self.character_buttons[char_name] = button_rect
            
            if self.hovered_character == char_name:
                bg_color = (60, 60, 80)
                border_color = YELLOW
            else:
                bg_color = DARK_GRAY
                border_color = char_info["color"]
            
            pg.draw.rect(self.screen, bg_color, button_rect)
            pg.draw.rect(self.screen, border_color, button_rect, 4)
            
            # Character name
            name_text = FONT_MEDIUM.render(char_name, True, char_info["color"])
            name_rect = name_text.get_rect(center=(button_rect.centerx, button_rect.centery - 15))
            self.screen.blit(name_text, name_rect)
            
            # Description
            desc_text = FONT_SMALL.render(char_info["description"], True, LIGHT_GRAY)
            desc_rect = desc_text.get_rect(center=(button_rect.centerx, button_rect.centery + 20))
            self.screen.blit(desc_text, desc_rect)
        
        hint_text = FONT_SMALL.render("Click on a character to begin your journey", True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, 750))
        self.screen.blit(hint_text, hint_rect)

    def draw_era_selection(self):
        title_text = FONT_LARGE.render("Select an Era to Repair", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 60))
        pg.draw.rect(self.screen, DARK_GRAY, title_rect.inflate(40, 20))
        self.screen.blit(title_text, title_rect)
        
        # Show selected character
        if self.selected_character:
            char_info = CHARACTERS[self.selected_character]
            char_text = FONT_SMALL.render(f"Playing as: {self.selected_character}", True, char_info["color"])
            char_rect = char_text.get_rect(center=(SCREEN_WIDTH//2, 110))
            self.screen.blit(char_text, char_rect)
        
        self.era_buttons = {}
        era_names = list(self.eras.keys())
        
        # Two columns layout
        cols = 2
        rows = (len(era_names) + cols - 1) // cols
        button_width = 480
        button_height = 80
        spacing_x = 520
        spacing_y = 100
        start_x = SCREEN_WIDTH//2 - (cols-1) * spacing_x // 2
        start_y = 160
        
        for idx, name in enumerate(era_names):
            col = idx % cols
            row = idx // cols
            x_pos = start_x + col * spacing_x - button_width//2
            y_pos = start_y + row * spacing_y
            
            fixed = name in self.fixed_eras
            status = " [FIXED]" if fixed else ""
            era_text = FONT_MEDIUM.render(f"{name}{status}", True, WHITE)
            
            button_rect = pg.Rect(x_pos, y_pos, button_width, button_height)
            self.era_buttons[name] = button_rect
            
            if fixed:
                bg_color = (60, 60, 60)
                border_color = GREEN
            elif self.hovered_era == name:
                bg_color = (80, 80, 120)
                border_color = YELLOW
            else:
                bg_color = DARK_GRAY
                border_color = BLUE
            
            pg.draw.rect(self.screen, bg_color, button_rect)
            pg.draw.rect(self.screen, border_color, button_rect, 3)
            
            text_rect = era_text.get_rect(center=button_rect.center)
            self.screen.blit(era_text, text_rect)
        
        progress_text = FONT_SMALL.render(f"Progress: {len(self.fixed_eras)}/{len(self.eras)} eras fixed", True, GREEN)
        progress_rect = progress_text.get_rect(center=(SCREEN_WIDTH//2, 720))
        self.screen.blit(progress_text, progress_rect)
        
        hint_text = FONT_SMALL.render("Click on an era to begin | Press ESC to change character", True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, 760))
        self.screen.blit(hint_text, hint_rect)

    def draw_win(self):
        win_text = FONT_LARGE.render("Timeline Repaired! You Win!", True, GREEN)
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH//2, 300))
        pg.draw.rect(self.screen, DARK_GRAY, win_rect.inflate(50, 30))
        pg.draw.rect(self.screen, GREEN, win_rect.inflate(50, 30), 4)
        self.screen.blit(win_text, win_rect)
        
        congrats_text = FONT_MEDIUM.render("All eras have been successfully restored!", True, YELLOW)
        congrats_rect = congrats_text.get_rect(center=(SCREEN_WIDTH//2, 380))
        self.screen.blit(congrats_text, congrats_rect)
        
        if self.selected_character:
            char_info = CHARACTERS[self.selected_character]
            char_text = FONT_SMALL.render(f"Thanks to {self.selected_character} for saving history!", True, char_info["color"])
            char_rect = char_text.get_rect(center=(SCREEN_WIDTH//2, 440))
            self.screen.blit(char_text, char_rect)
        
        quit_text = FONT_MEDIUM.render("Press ESC to quit", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH//2, 520))
        pg.draw.rect(self.screen, DARK_GRAY, quit_rect.inflate(30, 15))
        self.screen.blit(quit_text, quit_rect)

class Era:
    def __init__(self, name, background_color, npc_name, puzzles):
        self.name = name
        self.background_color = background_color
        self.npc_name = npc_name
        self.puzzles = puzzles  # List of puzzle dictionaries
        self.current_puzzle_index = 0
        self.player_pos = [SCREEN_WIDTH//2, SCREEN_HEIGHT - 100]
        self.npc_pos = [SCREEN_WIDTH//2, 200]
        self.puzzle_triggered = False
        self.puzzle_solved = False
        self.fixed = False
        self.dialogue = f"Welcome to {self.name}! I am {self.npc_name}. Solve my puzzles to fix the timeline."
        self.interaction_distance = 80
        self.user_input = ""
        self.feedback = ""
        self.feedback_timer = 0

    def get_current_puzzle(self):
        if self.current_puzzle_index < len(self.puzzles):
            return self.puzzles[self.current_puzzle_index]
        return None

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
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
        else:
            self.feedback = ""

    def draw(self, screen, character_name):
        screen.fill(self.background_color)
        
        # Draw ground/platform
        pg.draw.rect(screen, DARK_GRAY, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
        
        # Draw NPC with indicator
        pg.draw.circle(screen, RED, self.npc_pos, 30)
        pg.draw.circle(screen, WHITE, self.npc_pos, 30, 3)
        
        # Draw interaction indicator if close
        distance = ((self.player_pos[0] - self.npc_pos[0])**2 + (self.player_pos[1] - self.npc_pos[1])**2)**0.5
        if distance < self.interaction_distance:
            indicator_text = FONT_SMALL.render("Press SPACE to interact", True, YELLOW)
            indicator_rect = indicator_text.get_rect(center=(self.npc_pos[0], self.npc_pos[1] - 60))
            pg.draw.rect(screen, DARK_GRAY, indicator_rect.inflate(20, 10))
            screen.blit(indicator_text, indicator_rect)
        
        # Draw player with character color
        if character_name and character_name in CHARACTERS:
            player_color = CHARACTERS[character_name]["color"]
        else:
            player_color = BLUE
        pg.draw.circle(screen, player_color, self.player_pos, 25)
        pg.draw.circle(screen, WHITE, self.player_pos, 25, 3)
        
        # Draw UI panel at top
        ui_panel = pg.Rect(0, 0, SCREEN_WIDTH, 140)
        pg.draw.rect(screen, DARK_GRAY, ui_panel)
        pg.draw.line(screen, LIGHT_GRAY, (0, 140), (SCREEN_WIDTH, 140), 3)
        
        # Era name
        name_text = FONT_MEDIUM.render(self.name, True, YELLOW)
        screen.blit(name_text, (20, 15))
        
        # NPC name
        npc_text = FONT_SMALL.render(f"NPC: {self.npc_name}", True, LIGHT_GRAY)
        screen.blit(npc_text, (20, 55))
        
        # Puzzle progress
        puzzle = self.get_current_puzzle()
        if puzzle:
            progress_text = FONT_SMALL.render(f"Puzzle {self.current_puzzle_index + 1}/{len(self.puzzles)}", True, GREEN)
            screen.blit(progress_text, (20, 85))
        
        # Dialogue (wrapped)
        dialogue_lines = self._wrap_text(self.dialogue, FONT_SMALL, SCREEN_WIDTH - 40)
        for i, line in enumerate(dialogue_lines):
            dialogue_surface = FONT_SMALL.render(line, True, WHITE)
            screen.blit(dialogue_surface, (20, 110 + i * 25))
        
        # Instructions
        instructions = [
            "Arrow Keys: Move",
            "SPACE: Interact",
            "ESC: Back to menu"
        ]
        for i, inst in enumerate(instructions):
            inst_text = FONT_SMALL.render(inst, True, LIGHT_GRAY)
            screen.blit(inst_text, (SCREEN_WIDTH - 220, 20 + i * 30))
    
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
        puzzle = self.get_current_puzzle()
        if not puzzle:
            return
        
        puzzle_type = puzzle.get("type", "text")
        
        if event.key == pg.K_RETURN:
            correct = False
            if puzzle_type == "text":
                correct = self.user_input.lower().strip() == puzzle["answer"].lower()
            elif puzzle_type == "number":
                try:
                    correct = int(self.user_input) == puzzle["answer"]
                except:
                    pass
            elif puzzle_type == "multiple_choice":
                correct = self.user_input.lower().strip() == puzzle["answer"].lower()
            
            if correct:
                self.current_puzzle_index += 1
                if self.current_puzzle_index >= len(self.puzzles):
                    self.puzzle_solved = True
                    self.fixed = True
                    self.feedback = "All puzzles solved! Timeline fracture repaired!"
                else:
                    self.feedback = "Correct! Next puzzle..."
                self.feedback_timer = 120
            else:
                self.feedback = "Incorrect. Try again!"
                self.feedback_timer = 60
            self.user_input = ""
        elif event.key == pg.K_BACKSPACE:
            self.user_input = self.user_input[:-1]
            self.feedback = ""
        else:
            puzzle_type = puzzle.get("type", "text")
            if puzzle_type == "number":
                if event.unicode.isdigit() and len(self.user_input) < 10:
                    self.user_input += event.unicode
                    self.feedback = ""
            elif puzzle_type in ["text", "multiple_choice"]:
                if event.unicode.isprintable() and len(self.user_input) < 50:
                    self.user_input += event.unicode
                    self.feedback = ""

    def draw_puzzle(self, screen):
        puzzle = self.get_current_puzzle()
        if not puzzle:
            return
        
        screen.fill(DARK_GRAY)
        
        # Title
        title_text = FONT_LARGE.render(f"{self.name} - {puzzle.get('title', 'Challenge')}", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 80))
        pg.draw.rect(screen, BLACK, title_rect.inflate(40, 20))
        screen.blit(title_text, title_rect)
        
        # NPC name
        npc_text = FONT_MEDIUM.render(f"{self.npc_name} asks:", True, LIGHT_GRAY)
        npc_rect = npc_text.get_rect(center=(SCREEN_WIDTH//2, 140))
        screen.blit(npc_text, npc_rect)
        
        # Puzzle progress
        progress_text = FONT_SMALL.render(f"Puzzle {self.current_puzzle_index + 1} of {len(self.puzzles)}", True, GREEN)
        progress_rect = progress_text.get_rect(center=(SCREEN_WIDTH//2, 180))
        screen.blit(progress_text, progress_rect)
        
        # Question/Challenge
        question = puzzle.get("question", "")
        question_lines = self._wrap_text(question, FONT_MEDIUM, SCREEN_WIDTH - 100)
        question_y = 240
        for line in question_lines:
            question_surface = FONT_MEDIUM.render(line, True, WHITE)
            question_rect = question_surface.get_rect(center=(SCREEN_WIDTH//2, question_y))
            screen.blit(question_surface, question_rect)
            question_y += 40
        
        # Multiple choice options
        if puzzle.get("type") == "multiple_choice" and "options" in puzzle:
            options_y = question_y + 30
            for i, option in enumerate(puzzle["options"]):
                option_text = FONT_SMALL.render(f"{chr(65+i)}. {option}", True, LIGHT_GRAY)
                option_rect = option_text.get_rect(center=(SCREEN_WIDTH//2, options_y))
                screen.blit(option_text, option_rect)
                options_y += 35
        
        # Input box
        input_label = FONT_MEDIUM.render("Your Answer:", True, GREEN)
        input_label_rect = input_label.get_rect(center=(SCREEN_WIDTH//2, question_y + 100))
        screen.blit(input_label, input_label_rect)
        
        input_box = pg.Rect(SCREEN_WIDTH//2 - 300, question_y + 140, 600, 50)
        pg.draw.rect(screen, BLACK, input_box)
        pg.draw.rect(screen, WHITE, input_box, 3)
        
        input_text = FONT_MEDIUM.render(self.user_input, True, WHITE)
        input_text_rect = input_text.get_rect(center=input_box.center)
        screen.blit(input_text, input_text_rect)
        
        # Feedback
        if self.feedback:
            feedback_color = GREEN if "Correct" in self.feedback or "repaired" in self.feedback else RED
            feedback_text = FONT_MEDIUM.render(self.feedback, True, feedback_color)
            feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH//2, question_y + 220))
            pg.draw.rect(screen, BLACK, feedback_rect.inflate(30, 15))
            screen.blit(feedback_text, feedback_rect)
        
        # Instructions
        hint = puzzle.get("hint", "Type your answer and press Enter to submit")
        hint_text = FONT_SMALL.render(hint, True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 60))
        screen.blit(hint_text, hint_rect)
        
        esc_text = FONT_SMALL.render("Press ESC to cancel", True, LIGHT_GRAY)
        esc_rect = esc_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 30))
        screen.blit(esc_text, esc_rect)

# Era Definitions with Multiple Historically Relevant Puzzles

class AncientEgypt(Era):
    def __init__(self):
        puzzles = [
            {
                "type": "text",
                "title": "Historical Knowledge",
                "question": "What is the name of the ancient Egyptian writing system that used pictorial symbols?",
                "answer": "hieroglyphics",
                "hint": "Type the name of the writing system (one word)"
            },
            {
                "type": "text",
                "title": "Pharaoh Riddle",
                "question": "I was a young pharaoh whose tomb was discovered nearly intact in 1922. Who am I?",
                "answer": "tutankhamun",
                "hint": "Type the pharaoh's name (one word)"
            },
            {
                "type": "number",
                "title": "Pyramid Math",
                "question": "The Great Pyramid of Giza was built around how many years ago? (Enter the number in thousands, e.g., 4500)",
                "answer": 4500,
                "hint": "Enter a number in thousands"
            }
        ]
        super().__init__("Ancient Egypt", (210, 180, 140), "Cleopatra", puzzles)

class MedievalEurope(Era):
    def __init__(self):
        puzzles = [
            {
                "type": "text",
                "title": "Medieval History",
                "question": "What was the system of land ownership and social hierarchy in medieval Europe called?",
                "answer": "feudalism",
                "hint": "Type the system name (one word)"
            },
            {
                "type": "multiple_choice",
                "title": "Historical Event",
                "question": "Which event marked the end of the Middle Ages in Europe?",
                "options": ["The Black Death", "The Fall of Constantinople", "The Renaissance", "The Hundred Years' War"],
                "answer": "b",
                "hint": "Enter the letter of your choice (a, b, c, or d)"
            },
            {
                "type": "number",
                "title": "Century Calculation",
                "question": "The Battle of Hastings took place in 1066. What century was this? (Enter the century number)",
                "answer": 11,
                "hint": "Enter the century number"
            }
        ]
        super().__init__("Medieval Europe", (100, 100, 100), "King Arthur", puzzles)

class HanDynasty(Era):
    def __init__(self):
        puzzles = [
            {
                "type": "text",
                "title": "Chinese History",
                "question": "What famous trade route connected China to the West during the Han Dynasty?",
                "answer": "silk road",
                "hint": "Type the name of the trade route (two words)"
            },
            {
                "type": "text",
                "title": "Invention",
                "question": "What revolutionary invention, credited to the Han Dynasty, is still used for navigation today?",
                "answer": "compass",
                "hint": "Type the invention name (one word)"
            },
            {
                "type": "number",
                "title": "Dynasty Duration",
                "question": "The Han Dynasty lasted approximately how many years? (Enter the number)",
                "answer": 400,
                "hint": "Enter a number between 300-500"
            }
        ]
        super().__init__("Han Dynasty", (180, 140, 100), "Emperor Wu", puzzles)

class ScientificRevolution(Era):
    def __init__(self):
        puzzles = [
            {
                "type": "text",
                "title": "Scientific Discovery",
                "question": "Who proposed the heliocentric model of the solar system, challenging geocentrism?",
                "answer": "copernicus",
                "hint": "Type the scientist's last name (one word)"
            },
            {
                "type": "multiple_choice",
                "title": "Physics Question",
                "question": "Which scientist is credited with discovering the laws of motion and universal gravitation?",
                "options": ["Galileo", "Newton", "Kepler", "Descartes"],
                "answer": "b",
                "hint": "Enter the letter of your choice (a, b, c, or d)"
            },
            {
                "type": "number",
                "title": "Century of Revolution",
                "question": "The Scientific Revolution primarily occurred during which century? (Enter the century number, e.g., 16 for 16th century)",
                "answer": 17,
                "hint": "Enter the century number"
            }
        ]
        super().__init__("Scientific Revolution", (150, 150, 200), "Isaac Newton", puzzles)

class WorldWar2(Era):
    def __init__(self):
        puzzles = [
            {
                "type": "text",
                "title": "Historical Event",
                "question": "On which date did the D-Day landings occur? (Format: month day, e.g., june 6)",
                "answer": "june 6",
                "hint": "Type the month and day (two words)"
            },
            {
                "type": "multiple_choice",
                "title": "World War 2 Knowledge",
                "question": "Which battle is considered the turning point of the war in the Pacific?",
                "options": ["Pearl Harbor", "Midway", "Iwo Jima", "Okinawa"],
                "answer": "b",
                "hint": "Enter the letter of your choice (a, b, c, or d)"
            },
            {
                "type": "number",
                "title": "War Duration",
                "question": "World War 2 lasted approximately how many years? (Enter the number)",
                "answer": 6,
                "hint": "Enter a number between 5-7"
            }
        ]
        super().__init__("World War 2", (80, 60, 40), "Winston Churchill", puzzles)

class SpaceAge(Era):
    def __init__(self):
        puzzles = [
            {
                "type": "text",
                "title": "Space Exploration",
                "question": "What was the name of the first artificial satellite launched into space?",
                "answer": "sputnik",
                "hint": "Type the satellite name (one word)"
            },
            {
                "type": "multiple_choice",
                "title": "Lunar Mission",
                "question": "In which year did humans first land on the Moon?",
                "options": ["1967", "1969", "1971", "1973"],
                "answer": "b",
                "hint": "Enter the letter of your choice (a, b, c, or d)"
            },
            {
                "type": "number",
                "title": "Space Race",
                "question": "How many Apollo missions successfully landed on the Moon? (Enter the number)",
                "answer": 6,
                "hint": "Enter a number between 5-7"
            }
        ]
        super().__init__("Space Age", (0, 0, 50), "Neil Armstrong", puzzles)

if __name__ == "__main__":
    game = Game()
    game.run()
