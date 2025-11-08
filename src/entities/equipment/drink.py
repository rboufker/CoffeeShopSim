# entities/drink.py
import random

class Drink:
    # Menu of all drinks (name → base price)
    MENU = {
        "Espresso": 3.0,
        "Latte": 4.0,
        "Cappuccino": 4.0
    }

    @classmethod
    def random(cls):
        """Factory for a random drink from the menu."""
        kind = random.choice(list(cls.MENU.keys()))
        return cls(kind, cls.MENU[kind])   # calls __init__()

    def __init__(self, kind, base_price=None):
        """Initialize a Drink of a given kind."""
        self.kind = kind
        self.base_price = base_price if base_price is not None else self.MENU.get(kind, 3.0)
        self.quality = 0.0
        self.completed = False

    def set_quality(self, score):
        """Store quality as 0–100."""
        self.quality = max(0, min(100, score))
        self.completed = True

    def payout(self, patience_ratio, tips_bonus=0.0):
        """Compute how much money this drink earns."""
        q = self.quality
        if q < 30:
            return (0.0, False)

        base = self.base_price
        tip = 0.0
        if q >= 80:
            tip = 1.0 + (tips_bonus * base)
        elif q >= 60:
            tip = 0.5

        patience_effect = 0.5 + 0.5 * patience_ratio
        payout = (base + tip) * patience_effect
        return (round(payout, 2), True)
