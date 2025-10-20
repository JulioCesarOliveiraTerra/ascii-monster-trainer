"""Sistema de carregamento de dados JSON."""
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class GameData:
    """Container para todos os dados do jogo."""
    creatures: Dict[str, Any]
    moves: Dict[str, Any]
    tiles: Dict[str, Any]
    maps: Dict[str, Any]
    npcs: Dict[str, Any]
    map_definitions: Dict[str, Any] = None  # Novo: definições de mapas em camadas


class DataLoader:
    """Carrega e gerencia todos os dados do jogo a partir de arquivos JSON."""

    def __init__(self, data_dir: Optional[str] = None):
        """
        Inicializa o DataLoader.

        Args:
            data_dir: Diretório contendo os arquivos JSON.
                     Se None, usa o diretório data/ relativo ao projeto.
        """
        if data_dir is None:
            # Encontra o diretório data/ relativo a este arquivo
            project_root = Path(__file__).parent.parent.parent
            data_dir = project_root / "data"

        self.data_dir = Path(data_dir)

        if not self.data_dir.exists():
            raise FileNotFoundError(f"Data directory not found: {self.data_dir}")

        self._cache: Optional[GameData] = None

    def load_all(self, force_reload: bool = False) -> GameData:
        """
        Carrega todos os dados do jogo.

        Args:
            force_reload: Se True, recarrega mesmo se já estiver em cache

        Returns:
            GameData com todos os dados carregados
        """
        if self._cache is not None and not force_reload:
            return self._cache

        print("Loading game data from JSON files...")

        creatures = self._load_json("creatures.json")
        moves = self._load_json("moves.json")
        tiles = self._load_json("tiles.json")
        maps = self._load_json("maps.json")
        npcs = self._load_json("npcs.json")
        map_definitions = self._load_json("map_definitions.json")

        self._cache = GameData(
            creatures=creatures,
            moves=moves,
            tiles=tiles,
            maps=maps,
            npcs=npcs,
            map_definitions=map_definitions
        )

        print(f"Loaded {len(creatures)} creatures, {len(moves)} moves, "
              f"{len(tiles)} tiles, {len(maps)} maps, {len(npcs)} NPCs")

        return self._cache

    def _load_json(self, filename: str) -> Dict[str, Any]:
        """
        Carrega um arquivo JSON.

        Args:
            filename: Nome do arquivo JSON

        Returns:
            Dicionário com os dados do arquivo
        """
        filepath = self.data_dir / filename

        if not filepath.exists():
            print(f"Warning: {filename} not found, returning empty dict")
            return {}

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Remove comentários (_comment, _example, etc)
            if isinstance(data, dict):
                data = {k: v for k, v in data.items() if not k.startswith('_')}

            return data

        except json.JSONDecodeError as e:
            print(f"Error loading {filename}: {e}")
            return {}
        except Exception as e:
            print(f"Unexpected error loading {filename}: {e}")
            return {}

    def load_map_layout(self, layout_file: str) -> Optional[str]:
        """
        Carrega o layout de um mapa de um arquivo .txt

        Args:
            layout_file: Nome do arquivo (sem caminho completo)

        Returns:
            String com o conteúdo do arquivo ou None se não encontrado
        """
        maps_dir = self.data_dir / "maps"
        filepath = maps_dir / layout_file

        if not filepath.exists():
            print(f"Warning: Map layout file not found: {layout_file}")
            return None

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading map layout {layout_file}: {e}")
            return None

    def get_creatures(self) -> Dict[str, Any]:
        """Retorna o dicionário de criaturas."""
        if self._cache is None:
            self.load_all()
        return self._cache.creatures

    def get_moves(self) -> Dict[str, Any]:
        """Retorna o dicionário de movimentos."""
        if self._cache is None:
            self.load_all()
        return self._cache.moves

    def get_tiles(self) -> Dict[str, Any]:
        """Retorna o dicionário de tiles."""
        if self._cache is None:
            self.load_all()
        return self._cache.tiles

    def get_maps(self) -> Dict[str, Any]:
        """Retorna o dicionário de mapas."""
        if self._cache is None:
            self.load_all()
        return self._cache.maps

    def get_npcs(self) -> Dict[str, Any]:
        """Retorna o dicionário de NPCs."""
        if self._cache is None:
            self.load_all()
        return self._cache.npcs

    def get_creature(self, creature_id: str) -> Optional[Dict[str, Any]]:
        """Retorna dados de uma criatura específica."""
        creatures = self.get_creatures()
        return creatures.get(creature_id.lower())

    def get_move(self, move_id: str) -> Optional[Dict[str, Any]]:
        """Retorna dados de um movimento específico."""
        moves = self.get_moves()
        return moves.get(move_id.lower())

    def get_tile(self, tile_id: str) -> Optional[Dict[str, Any]]:
        """Retorna dados de um tile específico."""
        tiles = self.get_tiles()
        return tiles.get(tile_id.lower())

    def get_map(self, map_id: str) -> Optional[Dict[str, Any]]:
        """Retorna dados de um mapa específico."""
        maps = self.get_maps()
        return maps.get(map_id.lower())

    def reload(self):
        """Recarrega todos os dados (útil para hot-reload durante desenvolvimento)."""
        print("Reloading all game data...")
        self.load_all(force_reload=True)

    def get_map_definitions(self) -> Dict[str, Any]:
        """Retorna as definições de mapas (terrain_types, object_types, etc.)."""
        if self._cache is None:
            self.load_all()
        return self._cache.map_definitions if self._cache.map_definitions else {}

    def load_layered_map(self, map_id: str) -> Optional[Dict[str, Any]]:
        """
        Carrega um mapa em camadas do diretório maps/.

        Args:
            map_id: ID do mapa (ex: "route1")

        Returns:
            Dicionário com os dados do mapa ou None se não encontrado
        """
        maps_dir = self.data_dir / "maps"
        filepath = maps_dir / f"{map_id}.json"

        if not filepath.exists():
            print(f"Warning: Layered map not found: {map_id}")
            return None

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading layered map {map_id}: {e}")
            return None

    def create_layered_map(self, map_id: str):
        """
        Cria uma instância de LayeredMap a partir do ID.

        Args:
            map_id: ID do mapa (ex: "route1")

        Returns:
            LayeredMap instance ou None se não encontrado
        """
        from world.map import LayeredMap

        map_data = self.load_layered_map(map_id)
        if not map_data:
            return None

        definitions = self.get_map_definitions()
        if not definitions:
            print("Warning: Map definitions not loaded!")
            return None

        return LayeredMap(map_data, definitions)


# Instância global do data loader (singleton)
_global_loader: Optional[DataLoader] = None


def get_data_loader() -> DataLoader:
    """
    Retorna a instância global do DataLoader (singleton).

    Returns:
        Instância do DataLoader
    """
    global _global_loader

    if _global_loader is None:
        _global_loader = DataLoader()
        _global_loader.load_all()

    return _global_loader


def reload_data():
    """Recarrega todos os dados do jogo."""
    loader = get_data_loader()
    loader.reload()
