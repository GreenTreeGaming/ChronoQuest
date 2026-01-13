from .base import Era

class MedievalEurope(Era):
    def __init__(self):
        super().__init__(
            "Medieval Europe",
            bg_top=(18, 22, 28),
            bg_bottom=(62, 64, 70),
            npc_name="King Arthur"
        )
        self.question = "What is 15 + 27?"
        self.answer = 42

    def puzzle_prompt(self):
        return "Court Trial", self.question

    def puzzle_allow(self):
        return "digits"

    def validate_answer(self, s):
        try:
            return int(s.strip()) == self.answer
        except:
            return False