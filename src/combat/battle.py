"""Sistema de batalha por turnos."""
import random
from enum import Enum
from typing import Optional, List, Tuple
from entities.creature import Creature
from entities.player import Player
from combat.moves import get_move, get_default_moves_for_type


class BattleResult(Enum):
    """Resultados possíveis de uma batalha."""
    ONGOING = "ongoing"
    PLAYER_WIN = "player_win"
    PLAYER_LOSS = "player_loss"
    CAPTURED = "captured"
    FLED = "fled"


class BattleAction(Enum):
    """Ações possíveis em batalha."""
    FIGHT = "fight"
    CATCH = "catch"
    SWITCH = "switch"
    FLEE = "flee"


class Battle:
    """Gerencia uma batalha entre o jogador e uma criatura selvagem."""

    def __init__(self, player: Player, wild_creature: Creature):
        self.player = player
        self.wild_creature = wild_creature
        self.player_creature = player.active_creature
        self.result = BattleResult.ONGOING
        self.battle_log: List[str] = []
        self.turn_count = 0

        # Adiciona movimentos padrão se as criaturas não tiverem
        if not self.player_creature.moves:
            # Tenta usar os movimentos padrão da espécie primeiro
            if hasattr(self.player_creature.species, 'default_moves') and self.player_creature.species.default_moves:
                self.player_creature.moves = self.player_creature.species.default_moves.copy()
            else:
                self.player_creature.moves = get_default_moves_for_type(
                    self.player_creature.element_type
                )
        if not self.wild_creature.moves:
            # Tenta usar os movimentos padrão da espécie primeiro
            if hasattr(self.wild_creature.species, 'default_moves') and self.wild_creature.species.default_moves:
                self.wild_creature.moves = self.wild_creature.species.default_moves.copy()
            else:
                self.wild_creature.moves = get_default_moves_for_type(
                    self.wild_creature.element_type
                )

        # Ativa habilidades on_enter
        from combat.abilities import trigger_ability
        trigger_ability(self.player_creature, "on_enter", self, self.wild_creature)
        trigger_ability(self.wild_creature, "on_enter", self, self.player_creature)

    def add_log(self, message: str):
        """Adiciona mensagem ao log de batalha."""
        self.battle_log.append(message)

    def get_recent_logs(self, count: int = 5) -> List[str]:
        """Retorna as mensagens mais recentes do log."""
        return self.battle_log[-count:]

    def execute_turn(self, action: BattleAction, move_index: int = 0,
                     creature_index: int = 0) -> BattleResult:
        """
        Executa um turno de batalha.

        Args:
            action: Ação do jogador
            move_index: Índice do movimento escolhido (se action == FIGHT)
            creature_index: Índice da criatura para trocar (se action == SWITCH)
        """
        if self.result != BattleResult.ONGOING:
            return self.result

        self.turn_count += 1

        # Processa ação do jogador
        if action == BattleAction.FIGHT:
            player_first = self.player_creature.stats.speed >= self.wild_creature.stats.speed

            if player_first:
                self._player_attack(move_index)
                if self.wild_creature.stats.is_alive():
                    self._wild_attack()
            else:
                self._wild_attack()
                if self.player_creature.stats.is_alive():
                    self._player_attack(move_index)

        elif action == BattleAction.CATCH:
            self._attempt_capture()

        elif action == BattleAction.SWITCH:
            if self._switch_creature(creature_index):
                self.add_log(f"Você trocou para {self.player_creature.name}!")
                self._wild_attack()  # Oponente ataca ao trocar
            else:
                self.add_log("Não foi possível trocar de criatura!")
                return self.result

        elif action == BattleAction.FLEE:
            self._attempt_flee()

        # Verifica condições de vitória/derrota
        self._check_battle_end()

        # Trigger: on_turn_end
        from combat.abilities import trigger_ability
        trigger_ability(self.player_creature, "on_turn_end", self, self.wild_creature)
        trigger_ability(self.wild_creature, "on_turn_end", self, self.player_creature)

        return self.result

    def _player_attack(self, move_index: int):
        """Executa ataque do jogador."""
        if move_index >= len(self.player_creature.moves):
            move_index = 0

        move_name = self.player_creature.moves[move_index]
        move = get_move(move_name)

        if not move:
            self.add_log(f"{self.player_creature.name} não conseguiu atacar!")
            return

        # Executa script se houver (timing: before_damage)
        if move.has_script() and move.script_timing == "before_damage":
            self._execute_move_script(move, self.player_creature, self.wild_creature, 0)

        # Calcula dano (pode ser 0 se script usar instead_damage)
        damage = 0
        if move.script_timing != "instead_damage":
            damage = move.calculate_damage(
                self.player_creature.stats,
                self.wild_creature.stats
            )

        # Executa script se houver (timing: instead_damage)
        if move.has_script() and move.script_timing == "instead_damage":
            damage = self._execute_move_script(move, self.player_creature, self.wild_creature, damage)

        # Trigger: on_deal_damage (antes de aplicar dano)
        from combat.abilities import trigger_ability
        damage = trigger_ability(self.player_creature, "on_deal_damage", self, self.wild_creature, move, damage)

        # Trigger: on_receive_damage (antes de aplicar dano)
        damage = trigger_ability(self.wild_creature, "on_receive_damage", self, self.player_creature, move, damage)

        if damage == 0 and not move.has_script():
            self.add_log(f"{self.player_creature.name} usou {move.name}, mas errou!")
        else:
            if damage > 0:
                defeated = self.wild_creature.stats.take_damage(damage)
                self.add_log(
                    f"{self.player_creature.name} usou {move.name}! "
                    f"Causou {damage} de dano!"
                )

                if defeated:
                    self.add_log(f"{self.wild_creature.name} foi derrotado!")
                    # Trigger: on_defeat_opponent
                    trigger_ability(self.player_creature, "on_defeat_opponent", self, self.wild_creature, move, damage)
            else:
                self.add_log(f"{self.player_creature.name} usou {move.name}!")

            # Executa script se houver (timing: after_damage)
            if move.has_script() and move.script_timing == "after_damage":
                self._execute_move_script(move, self.player_creature, self.wild_creature, damage)

    def _wild_attack(self):
        """Executa ataque da criatura selvagem."""
        if not self.wild_creature.stats.is_alive():
            return

        # Sistema de IA: escolhe movimento baseado em estratégia
        from combat.ai import get_ai_for_creature

        ai = get_ai_for_creature(self.wild_creature)
        move_name = ai.choose_move(
            self.wild_creature.stats,
            self.player_creature.stats,
            self.wild_creature.moves,
            self.wild_creature.element_type,
            self.player_creature.element_type
        )
        move = get_move(move_name)

        if not move:
            self.add_log(f"{self.wild_creature.name} não conseguiu atacar!")
            return

        # Executa script se houver (timing: before_damage)
        if move.has_script() and move.script_timing == "before_damage":
            self._execute_move_script(move, self.wild_creature, self.player_creature, 0)

        # Calcula dano (pode ser 0 se script usar instead_damage)
        damage = 0
        if move.script_timing != "instead_damage":
            damage = move.calculate_damage(
                self.wild_creature.stats,
                self.player_creature.stats
            )

        # Executa script se houver (timing: instead_damage)
        if move.has_script() and move.script_timing == "instead_damage":
            damage = self._execute_move_script(move, self.wild_creature, self.player_creature, damage)

        # Trigger: on_deal_damage (antes de aplicar dano)
        from combat.abilities import trigger_ability
        damage = trigger_ability(self.wild_creature, "on_deal_damage", self, self.player_creature, move, damage)

        # Trigger: on_receive_damage (antes de aplicar dano)
        damage = trigger_ability(self.player_creature, "on_receive_damage", self, self.wild_creature, move, damage)

        if damage == 0 and not move.has_script():
            self.add_log(f"{self.wild_creature.name} usou {move.name}, mas errou!")
        else:
            if damage > 0:
                defeated = self.player_creature.stats.take_damage(damage)
                self.add_log(
                    f"{self.wild_creature.name} usou {move.name}! "
                    f"Causou {damage} de dano!"
                )

                if defeated:
                    self.add_log(f"{self.player_creature.name} desmaiou!")
                    # Trigger: on_defeat_opponent
                    trigger_ability(self.wild_creature, "on_defeat_opponent", self, self.player_creature, move, damage)
            else:
                self.add_log(f"{self.wild_creature.name} usou {move.name}!")

            # Executa script se houver (timing: after_damage)
            if move.has_script() and move.script_timing == "after_damage":
                self._execute_move_script(move, self.wild_creature, self.player_creature, damage)

    def _attempt_capture(self):
        """Tenta capturar a criatura selvagem."""
        if self.player.pokeballs <= 0:
            self.add_log("Você não tem Pokeballs!")
            return

        self.player.pokeballs -= 1

        # Cálculo de taxa de captura
        hp_factor = (self.wild_creature.stats.max_hp - self.wild_creature.stats.hp) / self.wild_creature.stats.max_hp
        level_factor = 1.0 / (1.0 + self.wild_creature.stats.level * 0.1)
        catch_rate = (hp_factor * 0.5 + 0.3) * level_factor

        if random.random() < catch_rate:
            self.add_log(f"Você capturou {self.wild_creature.name}!")
            added = self.player.add_to_party(self.wild_creature)
            if added:
                self.add_log(f"{self.wild_creature.name} foi adicionado à sua equipe!")
            else:
                self.add_log(f"{self.wild_creature.name} foi enviado para o armazenamento.")
            self.result = BattleResult.CAPTURED
        else:
            self.add_log(f"{self.wild_creature.name} escapou da Pokeball!")
            self._wild_attack()  # Criatura ataca após escape

    def _attempt_flee(self):
        """Tenta fugir da batalha."""
        # Verifica se fuga está bloqueada
        from combat.script_engine import ScriptHelpers
        if ScriptHelpers.is_action_blocked(self, "flee"):
            self.add_log("Não é possível fugir!")
            return

        speed_ratio = self.player_creature.stats.speed / self.wild_creature.stats.speed
        flee_chance = min(0.9, speed_ratio * 0.5 + 0.3)

        if random.random() < flee_chance:
            self.add_log("Você fugiu com sucesso!")
            self.result = BattleResult.FLED
        else:
            self.add_log("Não conseguiu fugir!")
            self._wild_attack()

    def _switch_creature(self, creature_index: int) -> bool:
        """Troca a criatura ativa do jogador."""
        # Verifica se troca está bloqueada
        from combat.script_engine import ScriptHelpers
        if ScriptHelpers.is_action_blocked(self, "switch"):
            self.add_log("Não é possível trocar de criatura!")
            return False

        if creature_index >= len(self.player.party) or creature_index < 0:
            return False

        new_creature = self.player.party[creature_index]
        if not new_creature.stats.is_alive():
            self.add_log(f"{new_creature.name} está desmaiado!")
            return False

        if new_creature == self.player_creature:
            self.add_log(f"{new_creature.name} já está em batalha!")
            return False

        # Troca criaturas na ordem da equipe
        old_index = self.player.party.index(self.player_creature)
        self.player.swap_party_members(old_index, creature_index)
        self.player_creature = new_creature

        # Adiciona movimentos se necessário
        if not self.player_creature.moves:
            self.player_creature.moves = get_default_moves_for_type(
                self.player_creature.element_type
            )

        return True

    def _check_battle_end(self):
        """Verifica se a batalha terminou."""
        if not self.wild_creature.stats.is_alive():
            # Jogador vence - ganha experiência
            exp_gained = self.wild_creature.stats.level * 50
            self.add_log(f"{self.player_creature.name} ganhou {exp_gained} EXP!")

            leveled_up = self.player_creature.stats.add_experience(exp_gained)
            if leveled_up:
                self.add_log(
                    f"{self.player_creature.name} subiu para o nível "
                    f"{self.player_creature.stats.level}!"
                )

            self.result = BattleResult.PLAYER_WIN

        elif not self.player_creature.stats.is_alive():
            # Criatura atual do jogador desmaiou
            if self.player.has_alive_creatures():
                self.add_log("Escolha outra criatura para continuar!")
                # Batalha continua, jogador precisa trocar
            else:
                self.add_log("Todas as suas criaturas desmaiaram!")
                self.result = BattleResult.PLAYER_LOSS

    def _execute_move_script(self, move, attacker, defender, damage: int) -> int:
        """
        Executa o script de um movimento.

        Args:
            move: Movimento sendo usado
            attacker: Criatura atacando
            defender: Criatura defendendo
            damage: Dano calculado (pode ser modificado)

        Returns:
            Dano final (após modificações do script)
        """
        from combat.script_engine import get_script_engine, ScriptContext, get_standard_helpers

        engine = get_script_engine()

        # Cria contexto
        context = ScriptContext(
            battle=self,
            attacker=attacker,
            defender=defender,
            move=move,
            damage=damage,
            helpers=get_standard_helpers()
        )

        # Executa script
        result = engine.execute_safe(move.script, context)

        # Retorna dano (pode ter sido modificado)
        return result.damage

    def get_battle_status(self) -> str:
        """Retorna o status atual da batalha formatado."""
        status = "=== BATALHA ===\n\n"

        # Criatura selvagem
        status += f"SELVAGEM: {self.wild_creature.name} (Lv.{self.wild_creature.stats.level})\n"
        status += f"HP: {self.wild_creature.stats.hp}/{self.wild_creature.stats.max_hp}\n"
        hp_bar = self._create_hp_bar(
            self.wild_creature.stats.hp,
            self.wild_creature.stats.max_hp
        )
        status += f"{hp_bar}\n\n"

        # Criatura do jogador
        status += f"SEU: {self.player_creature.name} (Lv.{self.player_creature.stats.level})\n"
        status += f"HP: {self.player_creature.stats.hp}/{self.player_creature.stats.max_hp}\n"
        hp_bar = self._create_hp_bar(
            self.player_creature.stats.hp,
            self.player_creature.stats.max_hp
        )
        status += f"{hp_bar}\n\n"

        # Log recente
        status += "--- Log ---\n"
        for log in self.get_recent_logs(3):
            status += f"{log}\n"

        return status

    @staticmethod
    def _create_hp_bar(current_hp: int, max_hp: int, length: int = 20) -> str:
        """Cria uma barra de HP ASCII."""
        filled = int((current_hp / max_hp) * length)
        bar = "█" * filled + "░" * (length - filled)
        return f"[{bar}]"
