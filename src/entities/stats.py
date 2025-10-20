"""Sistema de stats para criaturas."""
from dataclasses import dataclass
from typing import Dict


@dataclass
class Stats:
    """Stats base de uma criatura."""
    hp: int
    max_hp: int
    attack: int
    defense: int
    speed: int
    special_attack: int
    special_defense: int
    level: int = 1
    experience: int = 0

    def __post_init__(self):
        """Garante que HP não exceda max_HP."""
        if self.hp > self.max_hp:
            self.hp = self.max_hp

    def take_damage(self, damage: int) -> bool:
        """
        Aplica dano à criatura.
        Retorna True se a criatura foi derrotada.
        """
        self.hp = max(0, self.hp - damage)
        return self.hp == 0

    def heal(self, amount: int):
        """Cura a criatura."""
        self.hp = min(self.max_hp, self.hp + amount)

    def is_alive(self) -> bool:
        """Verifica se a criatura está viva."""
        return self.hp > 0

    def add_experience(self, exp: int) -> bool:
        """
        Adiciona experiência.
        Retorna True se subiu de nível.
        """
        self.experience += exp
        exp_needed = self.experience_for_next_level()

        if self.experience >= exp_needed:
            self.level_up()
            return True
        return False

    def experience_for_next_level(self) -> int:
        """Calcula experiência necessária para o próximo nível."""
        return int(100 * (self.level ** 1.5))

    def level_up(self):
        """Sobe um nível e aumenta stats."""
        self.level += 1
        self.experience = 0

        # Aumenta stats base
        self.max_hp += 5
        self.hp = self.max_hp
        self.attack += 2
        self.defense += 2
        self.special_attack += 2
        self.special_defense += 2
        self.speed += 1


class ElementType:
    """Tipos elementais para criaturas."""
    NORMAL = "Normal"
    FIRE = "Fire"
    WATER = "Water"
    GRASS = "Grass"
    ELECTRIC = "Electric"
    ROCK = "Rock"
    PSYCHIC = "Psychic"
    DARK = "Dark"

    # Tabela de efetividade (atacante -> defensor -> multiplicador)
    EFFECTIVENESS: Dict[str, Dict[str, float]] = {
        FIRE: {GRASS: 2.0, WATER: 0.5, FIRE: 0.5, ROCK: 0.5},
        WATER: {FIRE: 2.0, GRASS: 0.5, WATER: 0.5},
        GRASS: {WATER: 2.0, FIRE: 0.5, GRASS: 0.5},
        ELECTRIC: {WATER: 2.0, ELECTRIC: 0.5, GRASS: 0.5, ROCK: 0.5},
        ROCK: {FIRE: 2.0, ROCK: 0.5},
        PSYCHIC: {DARK: 0.5},
        DARK: {PSYCHIC: 2.0},
    }

    @classmethod
    def get_effectiveness(cls, attacker_type: str, defender_type: str) -> float:
        """Retorna o multiplicador de efetividade."""
        if attacker_type in cls.EFFECTIVENESS:
            return cls.EFFECTIVENESS[attacker_type].get(defender_type, 1.0)
        return 1.0
