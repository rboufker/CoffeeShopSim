# entities/equipment/grinder.py
from entities.equipment.base import Equipment

class Grinder(Equipment):
    def grind_rate_mul(self) -> float:
        return self.current("grind_rate", 1.0)

    def tail_control(self) -> float:
        # how precise near target (higher = steadier tail)
        return self.current("tail_control", 0.6)

    def consistency(self) -> float:
        # reduces random jitter / improves quality ceiling
        return self.current("consistency", 1.0)

    def has_auto_dose(self) -> bool:
        return bool(self.current("auto_dose", False))
