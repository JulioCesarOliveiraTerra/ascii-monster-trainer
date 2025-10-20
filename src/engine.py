"""Engine principal do jogo."""
import tcod
from enum import Enum
from typing import Optional

from entities.player import Player
from entities.creature import get_random_wild_creature, get_species
from world.map import GameMap, create_starter_map
from combat.battle import Battle, BattleAction, BattleResult
from ui.renderer import Renderer, calculate_camera_position
from ui.menus import (
    MainMenu, PauseMenu, BattleMenu, MovesMenu, PartyMenu,
    ConfirmDialog, MenuResult, create_info_box
)


class GameState(Enum):
    """Estados possíveis do jogo."""
    MAIN_MENU = "main_menu"
    PLAYING = "playing"
    PAUSED = "paused"
    BATTLE = "battle"
    BATTLE_MENU = "battle_menu"
    MOVES_MENU = "moves_menu"
    PARTY_MENU = "party_menu"
    DIALOG = "dialog"
    GAME_OVER = "game_over"


class GameEngine:
    """Engine principal que gerencia o jogo."""

    def __init__(self, screen_width: int = 80, screen_height: int = 50):
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Inicializa renderizador
        self.renderer = Renderer(screen_width, screen_height)

        # Estado do jogo
        self.state = GameState.MAIN_MENU
        self.running = True

        # Entidades do jogo
        self.player: Optional[Player] = None
        self.game_map: Optional[GameMap] = None
        self.current_battle: Optional[Battle] = None

        # Menus
        self.main_menu = MainMenu()
        self.pause_menu = PauseMenu()
        self.battle_menu: Optional[BattleMenu] = None
        self.moves_menu: Optional[MovesMenu] = None
        self.party_menu: Optional[PartyMenu] = None

        # Mensagens
        self.message = ""
        self.message_timer = 0

        # Câmera
        self.camera_x = 0
        self.camera_y = 0

    def new_game(self):
        """Inicia um novo jogo."""
        # Cria jogador
        self.game_map = create_starter_map()
        start_x, start_y = self.game_map.get_random_walkable_position()
        self.player = Player("Trainer", start_x, start_y)

        # Dá uma criatura inicial ao jogador
        starter_species = get_species("sparkrat")
        if starter_species:
            starter = starter_species.create_instance(level=5)
            starter.nickname = "Sparky"
            self.player.add_to_party(starter)

        # Inicia o jogo
        self.state = GameState.PLAYING
        self.set_message("Bem-vindo ao mundo de ASCII Monster Trainer!")

    def set_message(self, message: str, duration: int = 5):
        """Define uma mensagem temporária."""
        self.message = message
        self.message_timer = duration

    def update_camera(self):
        """Atualiza a posição da câmera para seguir o jogador."""
        if self.player and self.game_map:
            self.camera_x, self.camera_y = calculate_camera_position(
                self.player.x, self.player.y,
                self.game_map.width, self.game_map.height,
                self.renderer.map_width, self.renderer.map_height
            )

    def handle_input(self, event: tcod.event.Event):
        """Processa entrada do usuário."""
        if isinstance(event, tcod.event.Quit):
            self.running = False

        elif isinstance(event, tcod.event.KeyDown):
            if self.state == GameState.MAIN_MENU:
                self._handle_main_menu_input(event)
            elif self.state == GameState.PLAYING:
                self._handle_playing_input(event)
            elif self.state == GameState.PAUSED:
                self._handle_pause_menu_input(event)
            elif self.state == GameState.BATTLE_MENU:
                self._handle_battle_menu_input(event)
            elif self.state == GameState.MOVES_MENU:
                self._handle_moves_menu_input(event)
            elif self.state == GameState.PARTY_MENU:
                self._handle_party_menu_input(event)

    def _handle_main_menu_input(self, event: tcod.event.KeyDown):
        """Processa input no menu principal."""
        if event.sym == tcod.event.KeySym.UP:
            self.main_menu.move_selection(-1)
        elif event.sym == tcod.event.KeySym.DOWN:
            self.main_menu.move_selection(1)
        elif event.sym == tcod.event.KeySym.RETURN:
            option = self.main_menu.get_selected_option()
            if option == "New Game":
                self.new_game()
            elif option == "Quit":
                self.running = False

    def _handle_playing_input(self, event: tcod.event.KeyDown):
        """Processa input durante o jogo."""
        if event.sym == tcod.event.KeySym.ESCAPE:
            self.state = GameState.PAUSED

        elif event.sym == tcod.event.KeySym.i:
            # Abre menu da equipe
            self._open_party_menu()

        else:
            # Movimento
            dx, dy = 0, 0

            if event.sym in (tcod.event.KeySym.UP, tcod.event.KeySym.w):
                dy = -1
            elif event.sym in (tcod.event.KeySym.DOWN, tcod.event.KeySym.s):
                dy = 1
            elif event.sym in (tcod.event.KeySym.LEFT, tcod.event.KeySym.a):
                dx = -1
            elif event.sym in (tcod.event.KeySym.RIGHT, tcod.event.KeySym.d):
                dx = 1

            if dx != 0 or dy != 0:
                self._move_player(dx, dy)

    def _handle_pause_menu_input(self, event: tcod.event.KeyDown):
        """Processa input no menu de pausa."""
        if event.sym == tcod.event.KeySym.ESCAPE:
            self.state = GameState.PLAYING

        elif event.sym == tcod.event.KeySym.UP:
            self.pause_menu.move_selection(-1)
        elif event.sym == tcod.event.KeySym.DOWN:
            self.pause_menu.move_selection(1)
        elif event.sym == tcod.event.KeySym.RETURN:
            option = self.pause_menu.get_selected_option()
            if option == "Resume":
                self.state = GameState.PLAYING
            elif option == "Party":
                self._open_party_menu()
            elif option == "Quit to Menu":
                self.state = GameState.MAIN_MENU

    def _handle_battle_menu_input(self, event: tcod.event.KeyDown):
        """Processa input no menu de batalha."""
        if not self.battle_menu or not self.current_battle:
            return

        if event.sym == tcod.event.KeySym.LEFT:
            self.battle_menu.move_selection(-1)
        elif event.sym == tcod.event.KeySym.RIGHT:
            self.battle_menu.move_selection(1)
        elif event.sym == tcod.event.KeySym.RETURN:
            option = self.battle_menu.get_selected_option()

            if option == "Fight":
                # Abre menu de movimentos
                if self.player.active_creature:
                    self.moves_menu = MovesMenu(self.player.active_creature.moves)
                    self.state = GameState.MOVES_MENU

            elif option == "Catch":
                result = self.current_battle.execute_turn(BattleAction.CATCH)
                self._check_battle_result(result)

            elif option == "Flee":
                result = self.current_battle.execute_turn(BattleAction.FLEE)
                self._check_battle_result(result)

    def _handle_moves_menu_input(self, event: tcod.event.KeyDown):
        """Processa input no menu de movimentos."""
        if not self.moves_menu or not self.current_battle:
            return

        if event.sym == tcod.event.KeySym.ESCAPE:
            self.state = GameState.BATTLE_MENU

        elif event.sym == tcod.event.KeySym.UP:
            self.moves_menu.move_selection(-1)
        elif event.sym == tcod.event.KeySym.DOWN:
            self.moves_menu.move_selection(1)
        elif event.sym == tcod.event.KeySym.RETURN:
            move_index = self.moves_menu.get_selected_index()
            result = self.current_battle.execute_turn(BattleAction.FIGHT, move_index)
            self._check_battle_result(result)
            self.state = GameState.BATTLE_MENU

    def _handle_party_menu_input(self, event: tcod.event.KeyDown):
        """Processa input no menu da equipe."""
        if not self.party_menu:
            return

        if event.sym == tcod.event.KeySym.ESCAPE:
            if self.current_battle:
                self.state = GameState.BATTLE_MENU
            else:
                self.state = GameState.PLAYING

        elif event.sym == tcod.event.KeySym.UP:
            self.party_menu.move_selection(-1)
        elif event.sym == tcod.event.KeySym.DOWN:
            self.party_menu.move_selection(1)

    def _move_player(self, dx: int, dy: int):
        """Move o jogador e verifica colisões/encontros."""
        if not self.player or not self.game_map:
            return

        new_x = self.player.x + dx
        new_y = self.player.y + dy

        # Verifica se pode andar
        if self.game_map.is_walkable(new_x, new_y):
            self.player.move(dx, dy)
            self.update_camera()

            # Verifica tile especial
            tile = self.game_map.get_tile(new_x, new_y)
            if tile and tile.name == "Monster Center":
                self.player.heal_all()
                self.set_message("Suas criaturas foram curadas!")

            # Verifica encontro com criatura
            elif self.game_map.check_encounter(new_x, new_y):
                self._start_wild_battle()

    def _start_wild_battle(self):
        """Inicia uma batalha com criatura selvagem."""
        if not self.player or not self.player.active_creature:
            return

        wild = get_random_wild_creature(1, 7)
        self.current_battle = Battle(self.player, wild)
        self.battle_menu = BattleMenu()
        self.state = GameState.BATTLE_MENU

        self.set_message(f"Um {wild.name} selvagem apareceu!")

    def _open_party_menu(self):
        """Abre o menu da equipe."""
        if not self.player:
            return

        party_info = []
        for i, creature in enumerate(self.player.party):
            status = "OK" if creature.stats.is_alive() else "FAINT"
            info = f"{creature.name} Lv.{creature.stats.level} [{status}]"
            party_info.append(info)

        self.party_menu = PartyMenu(party_info)
        self.state = GameState.PARTY_MENU

    def _check_battle_result(self, result: BattleResult):
        """Verifica o resultado da batalha e atualiza estado."""
        if result == BattleResult.PLAYER_WIN:
            self.set_message("Você venceu a batalha!")
            self.current_battle = None
            self.state = GameState.PLAYING

        elif result == BattleResult.CAPTURED:
            self.set_message("Criatura capturada!")
            self.current_battle = None
            self.state = GameState.PLAYING

        elif result == BattleResult.FLED:
            self.set_message("Você fugiu da batalha.")
            self.current_battle = None
            self.state = GameState.PLAYING

        elif result == BattleResult.PLAYER_LOSS:
            self.set_message("Você foi derrotado!")
            self.current_battle = None
            self.state = GameState.GAME_OVER

    def render(self):
        """Renderiza o jogo."""
        self.renderer.clear()

        if self.state == GameState.MAIN_MENU:
            self.renderer.render_menu(
                self.main_menu.title,
                self.main_menu.options,
                self.main_menu.selected_index
            )

        elif self.state == GameState.PLAYING:
            if self.game_map and self.player:
                self.renderer.render_map(self.game_map, self.player,
                                        self.camera_x, self.camera_y)
                self.renderer.render_ui(self.player, self.message)
                self.renderer.compose()

        elif self.state == GameState.PAUSED:
            # Renderiza jogo em segundo plano
            if self.game_map and self.player:
                self.renderer.render_map(self.game_map, self.player,
                                        self.camera_x, self.camera_y)
                self.renderer.render_ui(self.player, "")
                self.renderer.compose()

            # Renderiza menu por cima
            # (Simplificado - em versão completa criaria overlay)

        elif self.state in (GameState.BATTLE_MENU, GameState.MOVES_MENU):
            if self.current_battle:
                # Pega as criaturas
                player_creature = self.current_battle.player_creature
                wild_creature = self.current_battle.wild_creature

                # Pega mensagens recentes
                recent_logs = self.current_battle.get_recent_logs(2)
                message = "\n".join(recent_logs) if recent_logs else ""

                # Renderiza com a nova visualização de arte ASCII
                if self.state == GameState.BATTLE_MENU and self.battle_menu:
                    self.renderer.render_battle_scene(
                        player_creature,
                        wild_creature,
                        self.battle_menu.options,
                        self.battle_menu.selected_index,
                        message
                    )
                elif self.state == GameState.MOVES_MENU and self.moves_menu:
                    self.renderer.render_battle_scene(
                        player_creature,
                        wild_creature,
                        self.moves_menu.options,
                        self.moves_menu.selected_index,
                        message
                    )

                self.renderer.compose()

        elif self.state == GameState.PARTY_MENU:
            if self.party_menu and self.player:
                info = self.player.get_party_info()
                self.renderer.render_menu(
                    self.party_menu.title,
                    self.party_menu.options,
                    self.party_menu.selected_index,
                    info
                )

        elif self.state == GameState.GAME_OVER:
            self.renderer.render_centered_message(
                "GAME OVER\n\nPress ESC to return to menu"
            )

    def update(self, dt: float):
        """Atualiza o estado do jogo."""
        # Atualiza timer de mensagens
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""
