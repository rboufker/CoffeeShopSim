# entities/customer.py
import random
from entities.equipment.drink import Drink

class Customer:
    def __init__(self, name=None):
        self.name = name or random.choice(["Alfred", "Mo", "Sarah", "Zaynab", "Bob"])
        self.drink = Drink.random() 

        # patience (seconds)
        self.patience = random.randint(12, 18)
        self.patience_left = self.patience

        # for later: emotions, animations, etc.
        self.mood = "neutral"

    def update(self, dt):
        """Reduce patience and adjust mood."""
        self.patience_left = max(0, self.patience_left - dt)
        if self.patience_left <= self.patience * 0.3:
            self.mood = "angry"
        elif self.patience_left <= self.patience * 0.6:
            self.mood = "impatient"
        else:
            self.mood = "happy"

    def is_gone(self):
        return self.patience_left <= 0
