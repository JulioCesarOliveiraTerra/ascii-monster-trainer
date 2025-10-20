"""
Sistema de Scripting para Movimentos, Habilidades e Itens.

Permite injetar código Python customizado via JSON para criar efeitos especiais
que não estão programados no sistema base.
"""

import math
import random
from typing import Any, Dict, Optional, Callable
from dataclasses import dataclass


@dataclass
class ScriptContext:
    """
    Contexto disponível para scripts.

    Contém todas as variáveis e objetos que scripts podem acessar/modificar.
    """
    battle: Any  # Instância de Battle
    attacker: Any  # Creature atacando
    defender: Any  # Creature defendendo
    move: Optional[Any] = None  # Move sendo usado (se aplicável)
    item: Optional[Any] = None  # Item sendo usado (se aplicável)
    ability: Optional[Any] = None  # Ability sendo ativada (se aplicável)
    damage: int = 0  # Dano calculado (pode ser modificado)

    # Estado adicional
    success: bool = True  # Se a ação foi bem sucedida
    message: str = ""  # Mensagem customizada

    # Funções helper disponíveis para scripts
    helpers: Dict[str, Callable] = None

    def __post_init__(self):
        """Inicializa helpers se não foram fornecidos."""
        if self.helpers is None:
            self.helpers = {}


class ScriptEngine:
    """
    Motor de execução de scripts Python para batalhas.

    Executa código Python de forma segura e controlada, com acesso
    limitado ao estado da batalha.
    """

    # Funções built-in permitidas (whitelist)
    ALLOWED_BUILTINS = {
        'abs': abs,
        'int': int,
        'float': float,
        'str': str,
        'bool': bool,
        'min': min,
        'max': max,
        'round': round,
        'len': len,
        'range': range,
        'enumerate': enumerate,
        'zip': zip,
        'sum': sum,
        'any': any,
        'all': all,
    }

    # Módulos permitidos
    ALLOWED_MODULES = {
        'math': math,
        'random': random,
    }

    def __init__(self):
        """Inicializa o script engine."""
        self.last_error = None

    def create_sandbox(self, context: ScriptContext) -> Dict[str, Any]:
        """
        Cria um sandbox seguro para execução de scripts.

        Args:
            context: Contexto de execução

        Returns:
            Dicionário com variáveis disponíveis para o script
        """
        sandbox = {
            # Built-ins permitidos
            '__builtins__': self.ALLOWED_BUILTINS,

            # Módulos permitidos
            'math': math,
            'random': random,

            # Contexto da batalha
            'battle': context.battle,
            'attacker': context.attacker,
            'defender': context.defender,
            'move': context.move,
            'item': context.item,
            'ability': context.ability,
            'damage': context.damage,

            # Variáveis de controle (podem ser modificadas pelo script)
            'ctx': context,  # Contexto completo

            # Helpers
            **context.helpers,
        }

        return sandbox

    def execute(self, script: str, context: ScriptContext) -> ScriptContext:
        """
        Executa um script Python de forma segura.

        Args:
            script: Código Python a ser executado
            context: Contexto de execução

        Returns:
            Contexto atualizado após execução

        Raises:
            ScriptExecutionError: Se houver erro na execução
        """
        if not script or not script.strip():
            return context

        try:
            # Cria sandbox
            sandbox = self.create_sandbox(context)

            # Executa script
            exec(script, sandbox)

            # Atualiza contexto com possíveis modificações
            # (scripts podem modificar ctx.damage, ctx.success, etc.)
            context.damage = sandbox.get('damage', context.damage)

            self.last_error = None
            return context

        except Exception as e:
            self.last_error = str(e)
            context.success = False
            context.message = f"Erro no script: {str(e)}"

            # Em produção, você pode querer logar o erro
            import traceback
            print(f"Script Error: {traceback.format_exc()}")

            return context

    def execute_safe(self, script: str, context: ScriptContext) -> ScriptContext:
        """
        Versão segura de execute que nunca levanta exceções.

        Args:
            script: Código Python a ser executado
            context: Contexto de execução

        Returns:
            Contexto atualizado (com success=False se houver erro)
        """
        try:
            return self.execute(script, context)
        except Exception as e:
            context.success = False
            context.message = f"Erro crítico no script: {str(e)}"
            self.last_error = str(e)
            return context


class ScriptHelpers:
    """
    Funções helper disponíveis para scripts.

    Providencia funções comuns para facilitar a escrita de scripts.
    """

    @staticmethod
    def apply_stat_change(creature, stat_name: str, multiplier: float, battle=None):
        """
        Aplica mudança de stat em uma criatura.

        Args:
            creature: Criatura alvo
            stat_name: Nome do stat (hp, attack, defense, etc.)
            multiplier: Multiplicador (0.5 = -50%, 1.5 = +50%)
            battle: Instância de Battle (opcional, para logs)
        """
        if not hasattr(creature.stats, stat_name):
            return

        old_value = getattr(creature.stats, stat_name)
        new_value = int(old_value * multiplier)
        setattr(creature.stats, stat_name, new_value)

        if battle:
            change = "aumentou" if multiplier > 1.0 else "diminuiu"
            stat_display = stat_name.replace("_", " ").title()
            battle.add_log(f"{stat_display} de {creature.name} {change}!")

    @staticmethod
    def apply_damage(creature, damage: int, battle=None):
        """
        Aplica dano a uma criatura.

        Args:
            creature: Criatura alvo
            damage: Quantidade de dano
            battle: Instância de Battle (opcional, para logs)

        Returns:
            True se a criatura foi derrotada
        """
        defeated = creature.stats.take_damage(damage)

        if battle:
            if defeated:
                battle.add_log(f"{creature.name} foi derrotado!")
            else:
                battle.add_log(f"{creature.name} tomou {damage} de dano!")

        return defeated

    @staticmethod
    def heal_creature(creature, amount: int, battle=None):
        """
        Cura uma criatura.

        Args:
            creature: Criatura alvo
            amount: Quantidade de HP a restaurar
            battle: Instância de Battle (opcional, para logs)
        """
        old_hp = creature.stats.hp
        creature.stats.heal(amount)
        actual_heal = creature.stats.hp - old_hp

        if battle and actual_heal > 0:
            battle.add_log(f"{creature.name} recuperou {actual_heal} HP!")

    @staticmethod
    def swap_stats(creature1, creature2, stat_name: str, battle=None):
        """
        Troca um stat entre duas criaturas.

        Args:
            creature1: Primeira criatura
            creature2: Segunda criatura
            stat_name: Nome do stat a trocar
            battle: Instância de Battle (opcional, para logs)
        """
        if not hasattr(creature1.stats, stat_name) or not hasattr(creature2.stats, stat_name):
            return

        temp = getattr(creature1.stats, stat_name)
        setattr(creature1.stats, stat_name, getattr(creature2.stats, stat_name))
        setattr(creature2.stats, stat_name, temp)

        if battle:
            stat_display = stat_name.replace("_", " ").title()
            battle.add_log(f"{creature1.name} e {creature2.name} trocaram seus {stat_display}!")

    @staticmethod
    def prevent_action(battle, action_type: str, target=None):
        """
        Impede uma ação na batalha.

        Args:
            battle: Instância de Battle
            action_type: Tipo de ação ("flee", "switch", "item")
            target: Alvo específico (se aplicável)
        """
        if not hasattr(battle, 'blocked_actions'):
            battle.blocked_actions = {}

        if action_type not in battle.blocked_actions:
            battle.blocked_actions[action_type] = []

        if target:
            battle.blocked_actions[action_type].append(target)
        else:
            battle.blocked_actions[action_type] = True

    @staticmethod
    def is_action_blocked(battle, action_type: str, target=None) -> bool:
        """
        Verifica se uma ação está bloqueada.

        Args:
            battle: Instância de Battle
            action_type: Tipo de ação
            target: Alvo específico (se aplicável)

        Returns:
            True se a ação está bloqueada
        """
        if not hasattr(battle, 'blocked_actions'):
            return False

        if action_type not in battle.blocked_actions:
            return False

        blocked = battle.blocked_actions[action_type]

        if blocked is True:
            return True

        if isinstance(blocked, list) and target in blocked:
            return True

        return False

    @staticmethod
    def add_status_effect(creature, effect_name: str, duration: int = -1, battle=None):
        """
        Adiciona um efeito de status a uma criatura.

        Args:
            creature: Criatura alvo
            effect_name: Nome do efeito (poison, burn, sleep, etc.)
            duration: Duração em turnos (-1 = permanente)
            battle: Instância de Battle (opcional, para logs)
        """
        if not hasattr(creature, 'status_effects'):
            creature.status_effects = []

        effect = {
            'name': effect_name,
            'duration': duration,
            'applied_turn': getattr(battle, 'turn_count', 0) if battle else 0
        }

        creature.status_effects.append(effect)

        if battle:
            battle.add_log(f"{creature.name} foi afetado por {effect_name}!")

    @staticmethod
    def has_status_effect(creature, effect_name: str) -> bool:
        """
        Verifica se uma criatura tem um efeito de status.

        Args:
            creature: Criatura a verificar
            effect_name: Nome do efeito

        Returns:
            True se a criatura tem o efeito
        """
        if not hasattr(creature, 'status_effects'):
            return False

        return any(effect['name'] == effect_name for effect in creature.status_effects)

    @staticmethod
    def remove_status_effect(creature, effect_name: str, battle=None):
        """
        Remove um efeito de status de uma criatura.

        Args:
            creature: Criatura alvo
            effect_name: Nome do efeito
            battle: Instância de Battle (opcional, para logs)
        """
        if not hasattr(creature, 'status_effects'):
            return

        creature.status_effects = [
            effect for effect in creature.status_effects
            if effect['name'] != effect_name
        ]

        if battle:
            battle.add_log(f"{effect_name} de {creature.name} foi removido!")

    @staticmethod
    def calculate_type_damage(base_damage: int, move_type: str, defender_type: str) -> int:
        """
        Calcula dano considerando efetividade de tipo.

        Args:
            base_damage: Dano base
            move_type: Tipo do movimento
            defender_type: Tipo do defensor

        Returns:
            Dano ajustado pela efetividade
        """
        from entities.stats import ElementType

        effectiveness = ElementType.get_effectiveness(move_type, defender_type)
        return int(base_damage * effectiveness)

    @staticmethod
    def random_chance(percentage: float) -> bool:
        """
        Retorna True com uma chance percentual.

        Args:
            percentage: Chance (0-100)

        Returns:
            True se o random passou
        """
        return random.random() < (percentage / 100.0)


def get_standard_helpers() -> Dict[str, Callable]:
    """
    Retorna dicionário com funções helper padrão para scripts.

    Returns:
        Dict com funções helper
    """
    return {
        'apply_stat_change': ScriptHelpers.apply_stat_change,
        'apply_damage': ScriptHelpers.apply_damage,
        'heal_creature': ScriptHelpers.heal_creature,
        'swap_stats': ScriptHelpers.swap_stats,
        'prevent_action': ScriptHelpers.prevent_action,
        'is_action_blocked': ScriptHelpers.is_action_blocked,
        'add_status_effect': ScriptHelpers.add_status_effect,
        'has_status_effect': ScriptHelpers.has_status_effect,
        'remove_status_effect': ScriptHelpers.remove_status_effect,
        'calculate_type_damage': ScriptHelpers.calculate_type_damage,
        'random_chance': ScriptHelpers.random_chance,
    }


# Instância global do script engine
_script_engine = None


def get_script_engine() -> ScriptEngine:
    """
    Retorna a instância global do script engine.

    Returns:
        Instância de ScriptEngine
    """
    global _script_engine
    if _script_engine is None:
        _script_engine = ScriptEngine()
    return _script_engine
