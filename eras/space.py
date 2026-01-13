from .base import Era

class SpaceAge(Era):
    def __init__(self):
        super().__init__(
            "Space Age",
            bg_top=(6, 10, 24),
            bg_bottom=(16, 18, 60),
            npc_name="Neil Armstrong"
        )
        self.prompt = "Complete the sequence: 1, 1, 2, 3, 5, 8, ?"
        self.answer = 13

    def puzzle_prompt(self):
        return "Launch Sequence", self.prompt

    def puzzle_allow(self):
        return "digits"

    def validate_answer(self, s):
        try:
            return int(s.strip()) == self.answer
        except:
            return False