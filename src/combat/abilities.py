"""
Sistema de Habilidades (Abilities) com Scripts.

Habilidades são efeitos passivos ou triggers especiais que criaturas possuem.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class Ability:
    """Define uma habilidade de criatura."""
    id: str
    name: str
    description: str
    trigger: str = "passive"  # on_enter, on_exit, on_deal_damage, on_receive_damage, on_turn_end, on_defeat_opponent, passive
    script: Optional[str] = None

    def has_script(self) -> bool:
        """Verifica se a habilidade tem um script."""
        return self.script is not None and len(self.script.strip()) > 0


# Cache de habilidades
_ABILITIES_CACHE: Optional[Dict[str, Ability]] = None


def _load_abilities_from_json() -> Dict[str, Ability]:
    """Carrega habilidades do JSON."""
    import json
    from pathlib import Path

    abilities_file = Path(__file__).parent.parent.parent / "data" / "abilities.json"

    if not abilities_file.exists():
        return {}

    with open(abilities_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    abilities_db = {}

    for ability_id, ability_data in data.items():
        # Pula comentários
        if ability_id.startswith('_'):
            continue

        ability = Ability(
            id=ability_data.get("id", ability_id),
            name=ability_data.get("name", ability_id),
            description=ability_data.get("description", ""),
            trigger=ability_data.get("trigger", "passive"),
            script=ability_data.get("script", None)
        )
        abilities_db[ability_id] = ability

    return abilities_db


def get_abilities_database() -> Dict[str, Ability]:
    """Retorna o database de habilidades."""
    global _ABILITIES_CACHE

    if _ABILITIES_CACHE is None:
        _ABILITIES_CACHE = _load_abilities_from_json()

    return _ABILITIES_CACHE


def get_ability(ability_id: str) -> Optional[Ability]:
    """Retorna uma habilidade pelo ID."""
    db = get_abilities_database()
    return db.get(ability_id.lower())


def reload_abilities():
    """Recarrega habilidades do JSON."""
    global _ABILITIES_CACHE
    _ABILITIES_CACHE = None
    get_abilities_database()


def execute_ability_script(ability: Ability, battle, attacker, defender=None, move=None, damage=0) -> int:
    """
    Executa o script de uma habilidade.

    Args:
        ability: Habilidade sendo ativada
        battle: Instância de Battle
        attacker: Criatura dona da habilidade
        defender: Criatura oponente (se aplicável)
        move: Movimento sendo usado (se aplicável)
        damage: Dano sendo causado/recebido

    Returns:
        Dano modificado (se aplicável)
    """
    if not ability.has_script():
        return damage

    from combat.script_engine import get_script_engine, ScriptContext, get_standard_helpers

    engine = get_script_engine()

    # Cria contexto
    context = ScriptContext(
        battle=battle,
        attacker=attacker,
        defender=defender,
        move=move,
        ability=ability,
        damage=damage,
        helpers=get_standard_helpers()
    )

    # Executa script
    result = engine.execute_safe(ability.script, context)

    # Retorna dano modificado
    return result.damage


def trigger_ability(creature, trigger_type: str, battle, defender=None, move=None, damage=0) -> int:
    """
    Ativa habilidades de uma criatura baseado no trigger.

    Args:
        creature: Criatura dona da habilidade
        trigger_type: Tipo de trigger (on_enter, on_deal_damage, etc.)
        battle: Instância de Battle
        defender: Criatura oponente (se aplicável)
        move: Movimento sendo usado (se aplicável)
        damage: Dano sendo causado/recebido

    Returns:
        Dano modificado (se foi modificado pela habilidade)
    """
    # Verifica se criatura tem habilidade
    if not hasattr(creature, 'ability') or not creature.ability:
        return damage

    ability = get_ability(creature.ability)
    if not ability:
        return damage

    # Verifica se é o trigger correto
    if ability.trigger != trigger_type:
        return damage

    # Executa script da habilidade
    return execute_ability_script(ability, battle, creature, defender, move, damage)
