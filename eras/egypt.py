from .base import Era

class AncientEgypt(Era):
    def __init__(self):
        super().__init__(
            "Ancient Egypt",
            bg_top=(34, 26, 16),
            bg_bottom=(88, 68, 44),
            npc_name="Cleopatra"
        )
        self.riddle = "I have keys but open no locks. I have space but no room. You can enter, but not go outside."
        self.answer = "keyboard"

    def puzzle_prompt(self):
        return "Riddle of the Sphinx", self.riddle

    def puzzle_allow(self):
        return "any"

    def validate_answer(self, s):
        return s.strip().lower() == self.answer