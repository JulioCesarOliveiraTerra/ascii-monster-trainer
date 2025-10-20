"""Sistema de tiles para o mapa."""
from dataclasses import dataclass
from typing import Optional, Dict


@dataclass
class Tile:
    """Define um tipo de tile."""
    symbol: str
    name: str
    color: tuple[int, int, int]  # RGB
    walkable: bool = True
    encounter_rate: float = 0.0  # 0.0 a 1.0 - chance de encontrar criatura

    @property
    def blocks_movement(self) -> bool:
        """Retorna se o tile bloqueia movimento."""
        return not self.walkable


# Cache dos tiles
_TILES_CACHE: Optional[Dict[str, Tile]] = None


def _load_tiles_from_json() -> Dict[str, Tile]:
    """Carrega os tiles do JSON."""
    from data.loader import get_data_loader

    loader = get_data_loader()
    tiles_data = loader.get_tiles()

    tiles_db = {}

    for tile_id, data in tiles_data.items():
        color = tuple(data["color"]) if isinstance(data["color"], list) else data["color"]

        tile = Tile(
            symbol=data["symbol"],
            name=data["name"],
            color=color,
            walkable=data.get("walkable", True),
            encounter_rate=data.get("encounter_rate", 0.0)
        )

        tiles_db[tile_id.upper()] = tile  # Store as uppercase for compatibility

    return tiles_db


def get_tiles_database() -> Dict[str, Tile]:
    """Retorna o database de tiles (carrega do JSON se necessário)."""
    global _TILES_CACHE

    if _TILES_CACHE is None:
        _TILES_CACHE = _load_tiles_from_json()

    return _TILES_CACHE


# Database de tiles - carrega do JSON dinamicamente
class TileType:
    """Tipos de tiles disponíveis - carrega do JSON."""

    @classmethod
    def _get_tile(cls, tile_id: str) -> Tile:
        """Helper para pegar tile do database."""
        db = get_tiles_database()
        return db.get(tile_id.upper(), Tile("?", "Unknown", (255, 0, 255), False, 0.0))

    @property
    def GRASS(self) -> Tile:
        return self._get_tile("grass")

    @property
    def TALL_GRASS(self) -> Tile:
        return self._get_tile("tall_grass")

    @property
    def WATER(self) -> Tile:
        return self._get_tile("water")

    @property
    def TREE(self) -> Tile:
        return self._get_tile("tree")

    @property
    def ROCK(self) -> Tile:
        return self._get_tile("rock")

    @property
    def ROAD(self) -> Tile:
        return self._get_tile("road")

    @property
    def FLOOR(self) -> Tile:
        return self._get_tile("floor")

    @property
    def WALL(self) -> Tile:
        return self._get_tile("wall")

    @property
    def DOOR(self) -> Tile:
        return self._get_tile("door")

    @property
    def CENTER(self) -> Tile:
        return self._get_tile("center")


# Instância singleton
TileType = TileType()


# Mapeamento de símbolos para tiles (para carregar mapas de arquivos)
SYMBOL_TO_TILE = {
    ".": TileType.GRASS,
    ",": TileType.TALL_GRASS,
    "~": TileType.WATER,
    "♣": TileType.TREE,
    "▲": TileType.ROCK,
    "=": TileType.ROAD,
    "·": TileType.FLOOR,
    "█": TileType.WALL,
    "+": TileType.DOOR,
    "H": TileType.CENTER,
}
