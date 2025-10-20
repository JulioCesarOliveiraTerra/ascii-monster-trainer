"""Sistema de movimentos/ataques."""
from dataclasses import dataclass
from typing import Optional
from entities.stats import ElementType


@dataclass
class Move:
    """Define um movimento/ataque."""
    name: str
    element_type: str
    power: int
    accuracy: int  # 0-100
    is_physical: bool = True  # True = físico, False = especial
    description: str = ""
    script: Optional[str] = None  # Script Python customizado
    script_timing: str = "after_damage"  # when, before_damage, after_damage, instead_damage

    def calculate_damage(self, attacker_stats, defender_stats) -> int:
        """Calcula o dano do movimento."""
        import random

        # Verifica acerto
        if random.randint(1, 100) > self.accuracy:
            return 0

        # Calcula dano base
        if self.is_physical:
            attack_stat = attacker_stats.attack
            defense_stat = defender_stats.defense
        else:
            attack_stat = attacker_stats.special_attack
            defense_stat = defender_stats.special_defense

        # Fórmula simplificada de dano
        level_modifier = (2 * attacker_stats.level) / 5 + 2
        damage = ((level_modifier * self.power * attack_stat) / defense_stat) / 50 + 2

        # Variação aleatória (85-100%)
        damage *= random.uniform(0.85, 1.0)

        # Efetividade de tipo
        effectiveness = ElementType.get_effectiveness(self.element_type, defender_stats)

        return int(damage * effectiveness)

    def has_script(self) -> bool:
        """Verifica se o movimento tem um script customizado."""
        return self.script is not None and len(self.script.strip()) > 0


# Cache do database de movimentos
_MOVES_CACHE: Optional[dict] = None


def _load_moves_from_json() -> dict:
    """Carrega os movimentos do JSON."""
    from data.loader import get_data_loader

    loader = get_data_loader()
    moves_data = loader.get_moves()

    moves_db = {}

    for move_id, data in moves_data.items():
        move = Move(
            name=data["name"],
            element_type=data["element_type"],
            power=data["power"],
            accuracy=data["accuracy"],
            is_physical=data.get("is_physical", True),
            description=data.get("description", ""),
            script=data.get("script", None),
            script_timing=data.get("script_timing", "after_damage")
        )
        moves_db[move_id] = move

    return moves_db


def get_moves_database() -> dict:
    """Retorna o database de movimentos (carrega do JSON se necessário)."""
    global _MOVES_CACHE

    if _MOVES_CACHE is None:
        _MOVES_CACHE = _load_moves_from_json()

    return _MOVES_CACHE


def get_move(move_name: str) -> Optional[Move]:
    """Retorna um movimento pelo nome."""
    db = get_moves_database()
    return db.get(move_name.lower())


def get_default_moves_for_type(element_type: str) -> list[str]:
    """Retorna movimentos padrão para um tipo elemental."""
    type_moves = {
        ElementType.FIRE: ["tackle", "ember"],
        ElementType.WATER: ["tackle", "water_gun"],
        ElementType.GRASS: ["tackle", "vine_whip"],
        ElementType.ELECTRIC: ["tackle", "thunder_shock"],
        ElementType.ROCK: ["tackle", "rock_throw"],
        ElementType.PSYCHIC: ["tackle", "confusion"],
        ElementType.DARK: ["tackle", "bite"],
        ElementType.NORMAL: ["tackle", "scratch"],
    }
    return type_moves.get(element_type, ["tackle"])


def reload_moves():
    """Recarrega os movimentos do JSON (útil para hot-reload)."""
    global _MOVES_CACHE
    _MOVES_CACHE = None
    get_moves_database()
