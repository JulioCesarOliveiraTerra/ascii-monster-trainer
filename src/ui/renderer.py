"""Sistema de renderização ASCII usando tcod."""
import tcod
from typing import Optional, Union
from world.map import GameMap, LayeredMap
from entities.player import Player
from entities.creature import Creature


class Renderer:
    """Renderiza o jogo usando tcod."""

    def __init__(self, screen_width: int = 80, screen_height: int = 50):
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Dimensões da área do mapa
        self.map_width = screen_width
        self.map_height = screen_height - 10  # Reserva espaço para UI

        # Console principal
        self.console = tcod.console.Console(screen_width, screen_height)

        # Console para o mapa
        self.map_console = tcod.console.Console(self.map_width, self.map_height)

        # Console para UI (parte inferior)
        self.ui_console = tcod.console.Console(screen_width, 10)

    def clear(self):
        """Limpa todos os consoles."""
        self.console.clear()
        self.map_console.clear()
        self.ui_console.clear()

    def render_map(self, game_map: Union[GameMap, LayeredMap], player: Player,
                   camera_x: int = 0, camera_y: int = 0):
        """
        Renderiza o mapa do jogo (suporta GameMap e LayeredMap).

        Args:
            game_map: O mapa a ser renderizado (GameMap ou LayeredMap)
            player: O jogador
            camera_x: Offset X da câmera
            camera_y: Offset Y da câmera
        """
        self.map_console.clear()

        # Renderiza tiles
        for y in range(self.map_height):
            for x in range(self.map_width):
                map_x = x + camera_x
                map_y = y + camera_y

                # Suporta ambos os tipos de mapa
                if isinstance(game_map, LayeredMap):
                    tile = game_map.get_terrain_tile(map_x, map_y)
                else:
                    tile = game_map.get_tile(map_x, map_y)

                if tile:
                    self.map_console.print(
                        x, y,
                        tile.symbol,
                        fg=tile.color
                    )

                # Para LayeredMap, renderiza objetos e NPCs por cima
                if isinstance(game_map, LayeredMap):
                    # Renderiza objeto (se houver)
                    obj = game_map.get_object_at(map_x, map_y)
                    if obj and obj.get("symbol"):
                        obj_color = tuple(obj.get("color", [255, 255, 255]))
                        self.map_console.print(x, y, obj["symbol"], fg=obj_color)

                    # Renderiza NPC (se houver)
                    npc = game_map.get_npc_at(map_x, map_y)
                    if npc and npc.get("symbol"):
                        npc_color = tuple(npc.get("color", [255, 255, 255]))
                        self.map_console.print(x, y, npc["symbol"], fg=npc_color)

        # Renderiza jogador (sempre no centro da tela ou na posição relativa)
        player_screen_x = player.x - camera_x
        player_screen_y = player.y - camera_y

        if 0 <= player_screen_x < self.map_width and 0 <= player_screen_y < self.map_height:
            self.map_console.print(
                player_screen_x, player_screen_y,
                "@",
                fg=(255, 255, 255)
            )

    def render_ui(self, player: Player, message: str = ""):
        """Renderiza a interface do usuário (status do jogador, mensagens)."""
        self.ui_console.clear()

        # Linha separadora
        self.ui_console.print(0, 0, "─" * self.screen_width, fg=(100, 100, 100))

        # Status do jogador
        status_line = f"Jogador: {player.name}"
        self.ui_console.print(1, 1, status_line, fg=(255, 255, 255))

        # Criatura ativa
        if player.active_creature:
            creature = player.active_creature
            creature_info = f"{creature.name} Lv.{creature.stats.level} HP:{creature.stats.hp}/{creature.stats.max_hp}"
            self.ui_console.print(1, 2, creature_info, fg=creature.color)

        # Itens
        items_info = f"Pokeballs: {player.pokeballs} | Potions: {player.potions}"
        self.ui_console.print(1, 3, items_info, fg=(200, 200, 200))

        # Mensagem
        if message:
            # Quebra mensagem em linhas se for muito longa
            max_msg_width = self.screen_width - 4
            if len(message) > max_msg_width:
                # Simples quebra de linha
                lines = []
                current_line = ""
                for word in message.split():
                    if len(current_line) + len(word) + 1 <= max_msg_width:
                        current_line += word + " "
                    else:
                        lines.append(current_line.strip())
                        current_line = word + " "
                if current_line:
                    lines.append(current_line.strip())

                for i, line in enumerate(lines[:3]):  # Max 3 linhas
                    self.ui_console.print(1, 5 + i, line, fg=(255, 255, 100))
            else:
                self.ui_console.print(1, 5, message, fg=(255, 255, 100))

    def render_battle_scene(self, player_creature, wild_creature, options: list[str],
                           selected_index: int = 0, message: str = ""):
        """
        Renderiza a cena de batalha com arte ASCII das criaturas.

        Args:
            player_creature: Criatura do jogador
            wild_creature: Criatura selvagem
            options: Lista de opções disponíveis
            selected_index: Índice da opção selecionada
            message: Mensagem para exibir
        """
        self.map_console.clear()
        self.ui_console.clear()

        # ===== ÁREA DO MAPA: Arte ASCII das Criaturas =====

        # Criatura selvagem (topo)
        wild_art = wild_creature.ascii_art
        wild_color = wild_creature.color
        wild_start_y = 2
        wild_start_x = self.map_width // 2 - 15

        # Box da criatura selvagem
        box_width = 30
        self.map_console.print(wild_start_x, wild_start_y, "┌" + "─" * (box_width - 2) + "┐", fg=(150, 150, 150))

        # Nome e nível
        wild_header = f" {wild_creature.name} Lv.{wild_creature.stats.level} "
        header_x = wild_start_x + (box_width - len(wild_header)) // 2
        self.map_console.print(header_x, wild_start_y + 1, wild_header, fg=(255, 255, 255))

        # Arte ASCII com mapa de cores
        wild_color_map = wild_creature.color_map if hasattr(wild_creature, 'color_map') else None
        for i, line in enumerate(wild_art):
            art_x = wild_start_x + (box_width - len(line)) // 2

            # Se tem mapa de cores, renderiza caractere por caractere
            if wild_color_map and i < len(wild_color_map):
                self._render_colored_line(
                    art_x, wild_start_y + 3 + i,
                    line, wild_color_map[i],
                    wild_color
                )
            else:
                # Fallback: usa cor única
                self.map_console.print(art_x, wild_start_y + 3 + i, line, fg=wild_color)

        # Barra de HP
        hp_percent = wild_creature.stats.hp / wild_creature.stats.max_hp
        hp_bar_length = box_width - 10
        hp_filled = int(hp_percent * hp_bar_length)
        hp_bar = "█" * hp_filled + "░" * (hp_bar_length - hp_filled)

        # Cor da barra baseada no HP
        if hp_percent > 0.5:
            hp_color = (0, 255, 0)
        elif hp_percent > 0.2:
            hp_color = (255, 255, 0)
        else:
            hp_color = (255, 0, 0)

        hp_text = f"HP: {wild_creature.stats.hp}/{wild_creature.stats.max_hp}"
        self.map_console.print(wild_start_x + 2, wild_start_y + 8, hp_text, fg=(200, 200, 200))
        self.map_console.print(wild_start_x + 2, wild_start_y + 9, hp_bar, fg=hp_color)

        self.map_console.print(wild_start_x, wild_start_y + 10, "└" + "─" * (box_width - 2) + "┘", fg=(150, 150, 150))

        # Criatura do jogador (baixo)
        player_art = player_creature.ascii_art
        player_color = player_creature.color
        player_start_y = self.map_height - 15
        player_start_x = self.map_width // 2 - 15

        # Box da criatura do jogador
        self.map_console.print(player_start_x, player_start_y, "┌" + "─" * (box_width - 2) + "┐", fg=(150, 150, 150))

        # Nome e nível
        player_header = f" {player_creature.name} Lv.{player_creature.stats.level} "
        header_x = player_start_x + (box_width - len(player_header)) // 2
        self.map_console.print(header_x, player_start_y + 1, player_header, fg=(255, 255, 100))

        # Arte ASCII com mapa de cores
        player_color_map = player_creature.color_map if hasattr(player_creature, 'color_map') else None
        for i, line in enumerate(player_art):
            art_x = player_start_x + (box_width - len(line)) // 2

            # Se tem mapa de cores, renderiza caractere por caractere
            if player_color_map and i < len(player_color_map):
                self._render_colored_line(
                    art_x, player_start_y + 3 + i,
                    line, player_color_map[i],
                    player_color
                )
            else:
                # Fallback: usa cor única
                self.map_console.print(art_x, player_start_y + 3 + i, line, fg=player_color)

        # Barra de HP
        hp_percent = player_creature.stats.hp / player_creature.stats.max_hp
        hp_filled = int(hp_percent * hp_bar_length)
        hp_bar = "█" * hp_filled + "░" * (hp_bar_length - hp_filled)

        # Cor da barra
        if hp_percent > 0.5:
            hp_color = (0, 255, 0)
        elif hp_percent > 0.2:
            hp_color = (255, 255, 0)
        else:
            hp_color = (255, 0, 0)

        hp_text = f"HP: {player_creature.stats.hp}/{player_creature.stats.max_hp}"
        self.map_console.print(player_start_x + 2, player_start_y + 8, hp_text, fg=(200, 200, 200))
        self.map_console.print(player_start_x + 2, player_start_y + 9, hp_bar, fg=hp_color)

        self.map_console.print(player_start_x, player_start_y + 10, "└" + "─" * (box_width - 2) + "┘", fg=(150, 150, 150))

        # ===== ÁREA DA UI: Mensagens e Opções =====

        self.ui_console.clear()

        # Linha separadora
        self.ui_console.print(0, 0, "═" * self.screen_width, fg=(100, 100, 100))

        # Mensagem de batalha
        if message:
            msg_lines = message.split('\n')
            for i, line in enumerate(msg_lines[:3]):
                self.ui_console.print(2, 1 + i, line, fg=(255, 255, 255))

        # Opções
        if options:
            options_y = 7
            self.ui_console.print(2, options_y - 1, "Ações:", fg=(150, 150, 150))

            options_line = ""
            for i, option in enumerate(options):
                if i == selected_index:
                    options_line += f"▶ {option} ◀  "
                else:
                    options_line += f"  {option}    "

            self.ui_console.print(2, options_y, options_line, fg=(255, 255, 100))

    def render_battle_ui(self, battle_status: str, options: list[str],
                        selected_index: int = 0):
        """Renderiza a UI de batalha (versão antiga - mantida para compatibilidade)."""
        self.ui_console.clear()

        # Linha separadora
        self.ui_console.print(0, 0, "─" * self.screen_width, fg=(100, 100, 100))

        # Status da batalha (simplificado para caber)
        lines = battle_status.split('\n')
        for i, line in enumerate(lines[:8]):
            self.ui_console.print(1, 1 + i, line[:self.screen_width - 2], fg=(255, 255, 255))

        # Opções
        if options:
            options_y = 9
            options_line = ""
            for i, option in enumerate(options):
                if i == selected_index:
                    options_line += f"[{option}] "
                else:
                    options_line += f" {option}  "

            self.ui_console.print(1, options_y, options_line, fg=(255, 255, 100))

    def render_menu(self, title: str, options: list[str], selected_index: int = 0,
                   extra_info: str = ""):
        """Renderiza um menu genérico."""
        self.console.clear()

        # Título
        title_x = (self.screen_width - len(title)) // 2
        self.console.print(title_x, 3, title, fg=(255, 255, 100))

        # Opções
        start_y = 6
        for i, option in enumerate(options):
            x = (self.screen_width - len(option) - 4) // 2

            if i == selected_index:
                # Opção selecionada
                self.console.print(x - 2, start_y + i * 2, ">", fg=(255, 255, 100))
                self.console.print(x, start_y + i * 2, option, fg=(255, 255, 255))
                self.console.print(x + len(option) + 2, start_y + i * 2, "<",
                                 fg=(255, 255, 100))
            else:
                # Opção não selecionada
                self.console.print(x, start_y + i * 2, option, fg=(150, 150, 150))

        # Informação extra
        if extra_info:
            info_lines = extra_info.split('\n')
            info_y = start_y + len(options) * 2 + 2
            for i, line in enumerate(info_lines):
                self.console.print(2, info_y + i, line, fg=(200, 200, 200))

    def compose(self):
        """Compõe os consoles (mapa + UI) no console principal."""
        # Copia mapa para o console principal
        self.map_console.blit(self.console, 0, 0)

        # Copia UI para o console principal (parte inferior)
        self.ui_console.blit(self.console, 0, self.map_height)

    def _render_colored_line(self, x: int, y: int, char_line: str, color_line: str, default_color: tuple):
        """
        Renderiza uma linha de caracteres com mapa de cores GBC.

        Args:
            x, y: Posição inicial
            char_line: Linha de caracteres ASCII
            color_line: Linha de códigos de cor (mesmo tamanho que char_line)
            default_color: Cor padrão para caracteres sem cor definida
        """
        from ui.gbc_palette import get_color_from_code

        for i, char in enumerate(char_line):
            if i < len(color_line):
                color_code = color_line[i]
                color = get_color_from_code(color_code, default_color)
            else:
                color = default_color

            if char != ' ':  # Não renderiza espaços
                self.map_console.print(x + i, y, char, fg=color)

    def render_centered_message(self, message: str, y_offset: int = 0):
        """Renderiza uma mensagem centralizada."""
        lines = message.split('\n')
        start_y = (self.screen_height - len(lines)) // 2 + y_offset

        for i, line in enumerate(lines):
            x = (self.screen_width - len(line)) // 2
            self.console.print(x, start_y + i, line, fg=(255, 255, 255))

    def present(self, context: tcod.context.Context):
        """Apresenta o console na tela."""
        context.present(self.console, keep_aspect=True, integer_scaling=True)


def calculate_camera_position(player_x: int, player_y: int,
                              map_width: int, map_height: int,
                              screen_width: int, screen_height: int) -> tuple[int, int]:
    """
    Calcula a posição da câmera para centralizar o jogador.

    Args:
        player_x, player_y: Posição do jogador
        map_width, map_height: Dimensões do mapa
        screen_width, screen_height: Dimensões da tela

    Returns:
        (camera_x, camera_y): Offset da câmera
    """
    # Centraliza a câmera no jogador
    camera_x = player_x - screen_width // 2
    camera_y = player_y - screen_height // 2

    # Limita a câmera aos limites do mapa
    camera_x = max(0, min(camera_x, map_width - screen_width))
    camera_y = max(0, min(camera_y, map_height - screen_height))

    return camera_x, camera_y
