"""Sistema de jogador."""
from typing import List, Optional
from entities.creature import Creature


class Player:
    """Representa o jogador."""

    def __init__(self, name: str, x: int = 0, y: int = 0):
        self.name = name
        self.x = x
        self.y = y
        self.party: List[Creature] = []  # Equipe de criaturas (max 6)
        self.storage: List[Creature] = []  # Armazenamento
        self.pokeballs: int = 5  # Item para capturar criaturas
        self.potions: int = 3  # Itens de cura

    @property
    def active_creature(self) -> Optional[Creature]:
        """Retorna a criatura ativa (primeira da equipe que está viva)."""
        for creature in self.party:
            if creature.stats.is_alive():
                return creature
        return None

    def add_to_party(self, creature: Creature) -> bool:
        """
        Adiciona uma criatura à equipe.
        Retorna True se foi adicionada, False se a equipe está cheia.
        """
        if len(self.party) < 6:
            self.party.append(creature)
            return True
        else:
            self.storage.append(creature)
            return False

    def remove_from_party(self, index: int) -> Optional[Creature]:
        """Remove uma criatura da equipe."""
        if 0 <= index < len(self.party):
            return self.party.pop(index)
        return None

    def swap_party_members(self, index1: int, index2: int):
        """Troca a posição de duas criaturas na equipe."""
        if 0 <= index1 < len(self.party) and 0 <= index2 < len(self.party):
            self.party[index1], self.party[index2] = self.party[index2], self.party[index1]

    def has_alive_creatures(self) -> bool:
        """Verifica se o jogador tem criaturas vivas."""
        return any(creature.stats.is_alive() for creature in self.party)

    def heal_all(self):
        """Cura todas as criaturas da equipe."""
        for creature in self.party:
            creature.stats.heal(creature.stats.max_hp)

    def use_potion(self, creature_index: int) -> bool:
        """
        Usa uma poção para curar uma criatura.
        Retorna True se conseguiu usar.
        """
        if self.potions > 0 and 0 <= creature_index < len(self.party):
            self.party[creature_index].stats.heal(50)
            self.potions -= 1
            return True
        return False

    def get_party_info(self) -> str:
        """Retorna informações formatadas da equipe."""
        if not self.party:
            return "Sua equipe está vazia!"

        info = f"=== {self.name}'s Party ===\n"
        for i, creature in enumerate(self.party):
            status = "OK" if creature.stats.is_alive() else "FAINTED"
            info += f"{i+1}. {creature.name} Lv.{creature.stats.level} [{status}] HP: {creature.stats.hp}/{creature.stats.max_hp}\n"

        info += f"\nItens: Pokeballs: {self.pokeballs} | Potions: {self.potions}"
        return info

    def move(self, dx: int, dy: int):
        """Move o jogador."""
        self.x += dx
        self.y += dy
