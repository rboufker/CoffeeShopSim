# entities/equipment/steamer.py
from entities.equipment.base import Equipment

class Steamer(Equipment):
    def steam_power(self) -> float:
        return self.current("steam_power", 1.0)  # multiplies TEMP_RISE

    def recovery_speed(self) -> float:
        return self.current("recovery_speed", 1.0)

    def auto_steam(self) -> bool:
        return bool(self.current("auto_steam", False))