# entities/barista.py
class Barista:
    def __init__(self, name="Player"):
        self.name = name

        # Base stats (can improve with upgrades)
        self.speed = 1.0           # affects how fast mini-games progress
        self.skill = 1.0           # affects quality outcome slightly
        self.tips_bonus = 0.0      # percentage bonus on good drinks

        # Shift info
        self.money = 0.0
        self.drinks_made = 0

    def add_money(self, amount):
        self.money += amount

    def record_drink(self):
        self.drinks_made += 1

    def apply_upgrade(self, upgrade):
        """Apply a future upgrade item."""
        if upgrade == "better_grinder":
            self.speed *= 1.1
        elif upgrade == "training":
            self.skill *= 1.1
        elif upgrade == "charming":
            self.tips_bonus += 0.05