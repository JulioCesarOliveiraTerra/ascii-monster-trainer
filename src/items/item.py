"""
Sistema de Itens com Scripts.

Itens podem ser usados em batalha ou fora dela para curar, aumentar stats, etc.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class Item:
    """Define um item usável."""
    id: str
    name: str
    description: str
    type: str  # healing, status_cure, stat_boost, revive, etc.
    usable_in_battle: bool = True
    usable_outside_battle: bool = True
    target: str = "single_ally"  # single_ally, all_allies, fainted_ally, all_fainted
    script: Optional[str] = None

    def has_script(self) -> bool:
        """Verifica se o item tem um script."""
        return self.script is not None and len(self.script.strip()) > 0


# Cache de itens
_ITEMS_CACHE: Optional[Dict[str, Item]] = None


def _load_items_from_json() -> Dict[str, Item]:
    """Carrega itens do JSON."""
    import json
    from pathlib import Path

    items_file = Path(__file__).parent.parent.parent / "data" / "items.json"

    if not items_file.exists():
        return {}

    with open(items_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    items_db = {}

    for item_id, item_data in data.items():
        # Pula comentários
        if item_id.startswith('_'):
            continue

        item = Item(
            id=item_data.get("id", item_id),
            name=item_data.get("name", item_id),
            description=item_data.get("description", ""),
            type=item_data.get("type", "misc"),
            usable_in_battle=item_data.get("usable_in_battle", True),
            usable_outside_battle=item_data.get("usable_outside_battle", True),
            target=item_data.get("target", "single_ally"),
            script=item_data.get("script", None)
        )
        items_db[item_id] = item

    return items_db


def get_items_database() -> Dict[str, Item]:
    """Retorna o database de itens."""
    global _ITEMS_CACHE

    if _ITEMS_CACHE is None:
        _ITEMS_CACHE = _load_items_from_json()

    return _ITEMS_CACHE


def get_item(item_id: str) -> Optional[Item]:
    """Retorna um item pelo ID."""
    db = get_items_database()
    return db.get(item_id.lower())


def reload_items():
    """Recarrega itens do JSON."""
    global _ITEMS_CACHE
    _ITEMS_CACHE = None
    get_items_database()


def use_item(item: Item, target, battle=None, player=None) -> bool:
    """
    Usa um item em um alvo.

    Args:
        item: Item sendo usado
        target: Criatura alvo
        battle: Instância de Battle (se em batalha)
        player: Instância de Player (se fora de batalha)

    Returns:
        True se o item foi usado com sucesso
    """
    if not item.has_script():
        return False

    from combat.script_engine import get_script_engine, ScriptContext, get_standard_helpers

    engine = get_script_engine()

    # Cria contexto
    context = ScriptContext(
        battle=battle,
        attacker=target,  # Para itens, "attacker" é o alvo
        defender=None,
        item=item,
        damage=0,
        helpers=get_standard_helpers()
    )

    # Adiciona variáveis extras para scripts de itens
    sandbox_extras = {
        'target': target,
        'player': player
    }

    # Executa script
    sandbox = engine.create_sandbox(context)
    sandbox.update(sandbox_extras)

    try:
        exec(item.script, sandbox)
        return True
    except Exception as e:
        if battle:
            battle.add_log(f"Erro ao usar {item.name}: {str(e)}")
        return False


def can_use_item(item: Item, target, in_battle: bool) -> tuple[bool, str]:
    """
    Verifica se um item pode ser usado.

    Args:
        item: Item a ser usado
        target: Criatura alvo
        in_battle: Se está em batalha

    Returns:
        (pode_usar, mensagem_erro)
    """
    # Verifica se pode ser usado neste contexto
    if in_battle and not item.usable_in_battle:
        return False, "Este item não pode ser usado em batalha!"

    if not in_battle and not item.usable_outside_battle:
        return False, "Este item só pode ser usado em batalha!"

    # Verifica target type
    if item.target == "fainted_ally" or item.target == "all_fainted":
        if target.stats.hp > 0:
            return False, "Este item só pode ser usado em criaturas desmaiadas!"

    if item.target == "single_ally" and item.type == "healing":
        if target.stats.hp >= target.stats.max_hp:
            return False, f"{target.name} já está com HP máximo!"

    if item.target == "single_ally" and item.type == "revive":
        if target.stats.hp > 0:
            return False, f"{target.name} não está desmaiado!"

    return True, ""
