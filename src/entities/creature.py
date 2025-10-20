"""Sistema de criaturas do jogo."""
from dataclasses import dataclass
from typing import List, Optional
from entities.stats import Stats


@dataclass
class CreatureSpecies:
    """Define uma espécie de criatura."""
    name: str
    symbol: str  # Caractere ASCII
    color: tuple[int, int, int]  # RGB
    element_type: str
    base_stats: dict
    evolution_level: Optional[int] = None
    evolves_into: Optional[str] = None
    description: str = ""
    ascii_art: List[str] = None  # Arte ASCII da criatura
    color_map: List[str] = None  # NOVO: Mapa de cores para cada caractere
    default_moves: List[str] = None  # Movimentos padrão

    def __post_init__(self):
        if self.ascii_art is None:
            # Arte padrão caso não seja especificada
            self.ascii_art = [
                "   ???   ",
                "  (o.o)  ",
                "   ~~~   "
            ]
        if self.color_map is None:
            # Mapa de cores padrão (todos brancos)
            self.color_map = [
                "   333   ",
                "  33333  ",
                "   333   "
            ]
        if self.default_moves is None:
            self.default_moves = ["tackle"]

    def create_instance(self, level: int = 1) -> "Creature":
        """Cria uma instância desta espécie."""
        return Creature(
            species=self,
            stats=Stats(
                hp=self.base_stats["hp"] + (level - 1) * 5,
                max_hp=self.base_stats["hp"] + (level - 1) * 5,
                attack=self.base_stats["attack"] + (level - 1) * 2,
                defense=self.base_stats["defense"] + (level - 1) * 2,
                speed=self.base_stats["speed"] + (level - 1) * 1,
                special_attack=self.base_stats["special_attack"] + (level - 1) * 2,
                special_defense=self.base_stats["special_defense"] + (level - 1) * 2,
                level=level,
            )
        )


@dataclass
class Creature:
    """Uma criatura individual."""
    species: CreatureSpecies
    stats: Stats
    nickname: Optional[str] = None
    moves: List[str] = None

    def __post_init__(self):
        if self.moves is None:
            self.moves = []

    @property
    def name(self) -> str:
        """Retorna o nome ou apelido da criatura."""
        return self.nickname if self.nickname else self.species.name

    @property
    def symbol(self) -> str:
        """Retorna o símbolo ASCII da criatura."""
        return self.species.symbol

    @property
    def color(self) -> tuple[int, int, int]:
        """Retorna a cor da criatura."""
        return self.species.color

    @property
    def element_type(self) -> str:
        """Retorna o tipo elemental da criatura."""
        return self.species.element_type

    @property
    def ascii_art(self) -> List[str]:
        """Retorna a arte ASCII da criatura."""
        return self.species.ascii_art

    @property
    def color_map(self) -> List[str]:
        """Retorna o mapa de cores da criatura."""
        return self.species.color_map

    def can_evolve(self) -> bool:
        """Verifica se a criatura pode evoluir."""
        if self.species.evolution_level is None:
            return False
        return self.stats.level >= self.species.evolution_level

    def get_info(self) -> str:
        """Retorna informações formatadas da criatura."""
        return f"""{self.name} (Lv.{self.stats.level})
Type: {self.element_type}
HP: {self.stats.hp}/{self.stats.max_hp}
ATK: {self.stats.attack} | DEF: {self.stats.defense}
SPD: {self.stats.speed}
EXP: {self.stats.experience}/{self.stats.experience_for_next_level()}"""


# Cache do database de espécies
_SPECIES_CACHE: Optional[dict] = None


def _load_species_from_json() -> dict:
    """Carrega as espécies de criaturas do JSON."""
    from data.loader import get_data_loader

    loader = get_data_loader()
    creatures_data = loader.get_creatures()

    species_db = {}

    for species_id, data in creatures_data.items():
        # Converte cor de lista para tupla
        color = tuple(data["color"]) if isinstance(data["color"], list) else data["color"]

        species = CreatureSpecies(
            name=data["name"],
            symbol=data["symbol"],
            color=color,
            element_type=data["element_type"],
            base_stats=data["base_stats"],
            evolution_level=data.get("evolution_level"),
            evolves_into=data.get("evolves_into"),
            description=data.get("description", ""),
            ascii_art=data.get("ascii_art"),
            color_map=data.get("color_map"),  # NOVO: Carrega mapa de cores
            default_moves=data.get("default_moves", ["tackle"])
        )

        species_db[species_id] = species

    return species_db


def get_species_database() -> dict:
    """Retorna o database de espécies (carrega do JSON se necessário)."""
    global _SPECIES_CACHE

    if _SPECIES_CACHE is None:
        _SPECIES_CACHE = _load_species_from_json()

    return _SPECIES_CACHE


def get_species(species_name: str) -> Optional[CreatureSpecies]:
    """Retorna uma espécie pelo nome."""
    db = get_species_database()
    return db.get(species_name.lower())


def get_random_wild_creature(min_level: int = 1, max_level: int = 5) -> Creature:
    """Gera uma criatura selvagem aleatória."""
    import random

    db = get_species_database()

    # Escolhe apenas espécies básicas (que podem evoluir)
    basic_species = [s for s in db.values() if s.evolution_level is not None]

    if not basic_species:
        # Fallback: qualquer espécie
        basic_species = list(db.values())

    species = random.choice(basic_species)
    level = random.randint(min_level, max_level)

    return species.create_instance(level)


def reload_species():
    """Recarrega as espécies do JSON (útil para hot-reload)."""
    global _SPECIES_CACHE
    _SPECIES_CACHE = None
    get_species_database()
