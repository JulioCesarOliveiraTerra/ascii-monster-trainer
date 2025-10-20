"""Sistema de mapas do mundo."""
import random
from typing import List, Tuple, Optional, Dict, Any
from world.tiles import Tile, TileType, SYMBOL_TO_TILE


class GameMap:
    """Representa um mapa do jogo."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.tiles: List[List[Tile]] = []
        self._initialize_empty()

    def _initialize_empty(self):
        """Inicializa o mapa com grama."""
        self.tiles = [
            [TileType.GRASS for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        """Verifica se a posição está dentro dos limites do mapa."""
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walkable(self, x: int, y: int) -> bool:
        """Verifica se a posição é caminhável."""
        if not self.in_bounds(x, y):
            return False
        return self.tiles[y][x].walkable

    def get_tile(self, x: int, y: int) -> Optional[Tile]:
        """Retorna o tile na posição especificada."""
        if not self.in_bounds(x, y):
            return None
        return self.tiles[y][x]

    def set_tile(self, x: int, y: int, tile: Tile):
        """Define o tile na posição especificada."""
        if self.in_bounds(x, y):
            self.tiles[y][x] = tile

    def check_encounter(self, x: int, y: int) -> bool:
        """Verifica se ocorre um encontro com criatura na posição."""
        tile = self.get_tile(x, y)
        if tile and tile.encounter_rate > 0:
            return random.random() < tile.encounter_rate
        return False

    def generate_simple_map(self):
        """Gera um mapa simples com diferentes terrenos."""
        # Preenche com grama
        for y in range(self.height):
            for x in range(self.width):
                self.tiles[y][x] = TileType.GRASS

        # Adiciona bordas de árvores
        for x in range(self.width):
            self.tiles[0][x] = TileType.TREE
            self.tiles[self.height - 1][x] = TileType.TREE

        for y in range(self.height):
            self.tiles[y][0] = TileType.TREE
            self.tiles[y][self.width - 1] = TileType.TREE

        # Adiciona uma estrada horizontal
        road_y = self.height // 2
        for x in range(1, self.width - 1):
            self.tiles[road_y][x] = TileType.ROAD

        # Adiciona centro de cura
        center_x = self.width // 2
        center_y = road_y
        self.tiles[center_y][center_x] = TileType.CENTER

        # Adiciona áreas de grama alta (onde criaturas aparecem)
        for _ in range(10):
            patch_x = random.randint(5, self.width - 5)
            patch_y = random.randint(5, self.height - 5)

            # Cria um patch de grama alta
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    px, py = patch_x + dx, patch_y + dy
                    if self.in_bounds(px, py) and random.random() < 0.7:
                        if self.tiles[py][px] == TileType.GRASS:
                            self.tiles[py][px] = TileType.TALL_GRASS

        # Adiciona alguns obstáculos (pedras, árvores)
        for _ in range(15):
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)

            if self.tiles[y][x] == TileType.GRASS:
                obstacle = random.choice([TileType.ROCK, TileType.TREE])
                self.tiles[y][x] = obstacle

        # Adiciona um pequeno lago
        lake_x = random.randint(10, self.width - 10)
        lake_y = random.randint(10, self.height - 10)

        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 9:  # Forma circular
                    lx, ly = lake_x + dx, lake_y + dy
                    if self.in_bounds(lx, ly):
                        self.tiles[ly][lx] = TileType.WATER

    def load_from_string(self, map_string: str):
        """
        Carrega um mapa a partir de uma string ASCII.

        Exemplo:
        map_string = '''
        ######
        #....#
        #.♣..#
        #....#
        ######
        '''
        """
        lines = [line for line in map_string.strip().split('\n') if line.strip()]
        if not lines:
            return

        self.height = len(lines)
        self.width = len(max(lines, key=len))
        self.tiles = []

        for y, line in enumerate(lines):
            row = []
            for x in range(self.width):
                if x < len(line):
                    symbol = line[x]
                    tile = SYMBOL_TO_TILE.get(symbol, TileType.GRASS)
                else:
                    tile = TileType.GRASS
                row.append(tile)
            self.tiles.append(row)

    def get_random_walkable_position(self) -> Tuple[int, int]:
        """Retorna uma posição aleatória que seja caminhável."""
        attempts = 0
        max_attempts = 1000

        while attempts < max_attempts:
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)

            if self.is_walkable(x, y):
                return x, y

            attempts += 1

        # Fallback: retorna centro do mapa
        return self.width // 2, self.height // 2


def create_starter_map() -> GameMap:
    """Cria o mapa inicial do jogo."""
    game_map = GameMap(60, 40)
    game_map.generate_simple_map()
    return game_map


def create_test_dungeon() -> GameMap:
    """Cria uma dungeon de teste."""
    dungeon_string = """
    ███████████████████████████████
    █·························H···█
    █·███·███·███·███·███·███·███·█
    █·························....█
    █·███·███·███·███·███·███·███·█
    █·························....█
    █·███·███·███·███·███·███·███·█
    █·························....█
    █·███·███·███·███·███·███·███·█
    █·························....█
    █·███·███·███·███·███·███·███·█
    █·························....█
    ███████████████████████████████
    """

    game_map = GameMap(30, 13)
    game_map.load_from_string(dungeon_string)
    return game_map


class LayeredMap:
    """
    Novo sistema de mapa com múltiplas camadas (layers).

    Camadas:
    - terrain: Tipo de terreno (grama, água, árvore, etc.)
    - collision: Passabilidade (0=walkable, 1=blocked)
    - objects: Objetos interativos (portas, baús, items, etc.)
    - npcs: NPCs posicionados no mapa
    - encounters: Grupos de encontro de criaturas
    - events: Eventos especiais
    """

    def __init__(self, map_data: Dict[str, Any], definitions: Dict[str, Any]):
        """
        Inicializa o mapa com dados e definições.

        Args:
            map_data: Dados do mapa (de maps/route1.json)
            definitions: Definições de tipos (de map_definitions.json)
        """
        self.id = map_data.get("id", "unknown")
        self.name = map_data.get("name", "Unknown Map")
        self.width = map_data["width"]
        self.height = map_data["height"]
        self.description = map_data.get("description", "")

        # Camadas do mapa
        layers = map_data["layers"]
        self.terrain_layer = layers["terrain"]
        self.collision_layer = layers["collision"]
        self.objects_layer = layers["objects"]
        self.npcs_layer = layers["npcs"]
        self.encounters_layer = layers["encounters"]
        self.events_layer = layers["events"]

        # Definições
        self.terrain_types = definitions["terrain_types"]
        self.object_types = definitions["object_types"]
        self.npc_types = definitions["npc_types"]
        self.encounter_groups = definitions["encounter_groups"]
        self.event_types = definitions["event_types"]

        # Ponto de spawn
        spawn = map_data.get("spawn_point", {"x": self.width // 2, "y": self.height // 2})
        self.spawn_x = spawn["x"]
        self.spawn_y = spawn["y"]

        # Cache de tiles processados (para renderização)
        self._tile_cache: Dict[Tuple[int, int], Tile] = {}

    def in_bounds(self, x: int, y: int) -> bool:
        """Verifica se a posição está dentro dos limites do mapa."""
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walkable(self, x: int, y: int) -> bool:
        """
        Verifica se a posição é caminhável.
        Combina collision layer + object layer.
        """
        if not self.in_bounds(x, y):
            return False

        # Checa collision layer
        if self.collision_layer[y][x] == 1:
            return False

        # Checa object layer
        object_id = self.objects_layer[y][x]
        if object_id != 0:
            obj_def = self.object_types.get(str(object_id))
            if obj_def and not obj_def.get("walkable", False):
                return False

        return True

    def get_terrain_tile(self, x: int, y: int) -> Optional[Tile]:
        """Retorna o tile de terreno na posição (para renderização)."""
        if not self.in_bounds(x, y):
            return None

        # Verifica cache
        cache_key = (x, y)
        if cache_key in self._tile_cache:
            return self._tile_cache[cache_key]

        # Pega o ID do terreno
        terrain_id = self.terrain_layer[y][x]
        terrain_def = self.terrain_types.get(str(terrain_id))

        if not terrain_def:
            return None

        # Cria tile
        tile = Tile(
            symbol=terrain_def["symbol"],
            name=terrain_def["name"],
            color=tuple(terrain_def["color"]),
            walkable=terrain_def["walkable"],
            encounter_rate=0.0  # Encounters são controlados pela camada de encounters
        )

        # Armazena no cache
        self._tile_cache[cache_key] = tile
        return tile

    def get_object_at(self, x: int, y: int) -> Optional[Dict[str, Any]]:
        """Retorna o objeto na posição, se houver."""
        if not self.in_bounds(x, y):
            return None

        object_id = self.objects_layer[y][x]
        if object_id == 0:
            return None

        return self.object_types.get(str(object_id))

    def get_npc_at(self, x: int, y: int) -> Optional[Dict[str, Any]]:
        """Retorna o NPC na posição, se houver."""
        if not self.in_bounds(x, y):
            return None

        npc_id = self.npcs_layer[y][x]
        if npc_id == 0:
            return None

        return self.npc_types.get(str(npc_id))

    def get_encounter_group(self, x: int, y: int) -> Optional[Dict[str, Any]]:
        """Retorna o grupo de encontro na posição, se houver."""
        if not self.in_bounds(x, y):
            return None

        encounter_id = self.encounters_layer[y][x]
        if encounter_id == 0:
            return None

        return self.encounter_groups.get(str(encounter_id))

    def get_event_at(self, x: int, y: int) -> Optional[Dict[str, Any]]:
        """Retorna o evento na posição, se houver."""
        if not self.in_bounds(x, y):
            return None

        event_id = self.events_layer[y][x]
        if event_id == 0:
            return None

        return self.event_types.get(str(event_id))

    def check_encounter(self, x: int, y: int) -> bool:
        """
        Verifica se ocorre um encontro com criatura na posição.
        Usa a camada de encounters.
        """
        encounter_group = self.get_encounter_group(x, y)
        if not encounter_group:
            return False

        encounter_rate = encounter_group.get("encounter_rate", 0.0)
        return random.random() < encounter_rate

    def get_random_creature_from_encounter(self, x: int, y: int):
        """
        Retorna uma criatura aleatória do grupo de encontro na posição.
        Retorna None se não houver encontro ou criatura.
        """
        encounter_group = self.get_encounter_group(x, y)
        if not encounter_group:
            return None

        creatures = encounter_group.get("creatures", [])
        if not creatures:
            return None

        # Escolhe criatura baseada em weight
        total_weight = sum(c.get("weight", 1) for c in creatures)
        rand_value = random.random() * total_weight

        current_weight = 0
        for creature_data in creatures:
            current_weight += creature_data.get("weight", 1)
            if rand_value <= current_weight:
                # Gera criatura
                from entities.creature import get_species

                species_name = creature_data["species"]
                min_level = creature_data.get("min_level", 1)
                max_level = creature_data.get("max_level", 5)
                level = random.randint(min_level, max_level)

                species = get_species(species_name)
                if species:
                    return species.create_instance(level)
                return None

        return None

    def set_object(self, x: int, y: int, object_id: int):
        """Define um objeto na posição."""
        if self.in_bounds(x, y):
            self.objects_layer[y][x] = object_id

    def set_npc(self, x: int, y: int, npc_id: int):
        """Define um NPC na posição."""
        if self.in_bounds(x, y):
            self.npcs_layer[y][x] = npc_id

    def remove_object(self, x: int, y: int):
        """Remove objeto da posição."""
        self.set_object(x, y, 0)

    def remove_npc(self, x: int, y: int):
        """Remove NPC da posição."""
        self.set_npc(x, y, 0)

    def get_random_walkable_position(self) -> Tuple[int, int]:
        """Retorna uma posição aleatória que seja caminhável."""
        attempts = 0
        max_attempts = 1000

        while attempts < max_attempts:
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)

            if self.is_walkable(x, y):
                return x, y

            attempts += 1

        # Fallback: retorna spawn point
        return self.spawn_x, self.spawn_y
