# entities/equipment/tamper.py
from entities.equipment.base import Equipment

class Tamper(Equipment):
    def pressure_assist(self) -> float:
        # helps hold pressure target; 1.0 = none
        return self.current("pressure_assist", 1.0)

    def auto_tamp(self) -> bool:
        return bool(self.current("auto_tamp", False))

    def leveling_bonus(self) -> float:
        return self.current("leveling_bonus", 0.0)  # adds to score
