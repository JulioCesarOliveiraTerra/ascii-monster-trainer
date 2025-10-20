"""Sistema de IA para batalhas."""
import random
from typing import List, Dict, Any, Optional, Tuple
from entities.stats import ElementType


class BattleAI:
    """
    Sistema de IA para escolha de movimentos em batalha.

    Suporta múltiplas estratégias customizáveis via JSON.
    """

    # Estratégias predefinidas
    STRATEGIES = {
        "random": {
            "weights": {
                "power": 0.0,
                "effectiveness": 0.0,
                "hp_threshold": 0.0,
                "accuracy": 0.0,
                "same_type": 0.0
            },
            "behavior": "random"
        },
        "aggressive": {
            "weights": {
                "power": 2.0,
                "effectiveness": 0.5,
                "hp_threshold": 0.0,
                "accuracy": 0.3,
                "same_type": 0.2
            },
            "behavior": "max_damage"
        },
        "defensive": {
            "weights": {
                "power": 0.5,
                "effectiveness": 0.3,
                "hp_threshold": 1.5,
                "accuracy": 1.0,
                "same_type": 0.5
            },
            "behavior": "conservative"
        },
        "smart": {
            "weights": {
                "power": 1.0,
                "effectiveness": 2.0,
                "hp_threshold": 0.5,
                "accuracy": 0.8,
                "same_type": 1.0
            },
            "behavior": "strategic"
        },
        "balanced": {
            "weights": {
                "power": 1.0,
                "effectiveness": 1.0,
                "hp_threshold": 1.0,
                "accuracy": 1.0,
                "same_type": 1.0
            },
            "behavior": "balanced"
        },
        "high_power": {
            "weights": {
                "power": 3.0,
                "effectiveness": 0.2,
                "hp_threshold": 0.0,
                "accuracy": 0.1,
                "same_type": 0.0
            },
            "behavior": "always_strongest"
        },
        "type_specialist": {
            "weights": {
                "power": 0.8,
                "effectiveness": 1.2,
                "hp_threshold": 0.3,
                "accuracy": 0.5,
                "same_type": 2.5
            },
            "behavior": "type_focused"
        },
        "adaptive": {
            "weights": {
                "power": 1.0,
                "effectiveness": 1.0,
                "hp_threshold": 2.0,
                "accuracy": 0.8,
                "same_type": 0.7
            },
            "behavior": "hp_dependent"
        }
    }

    def __init__(self, strategy_name: str = "random", custom_strategy: Optional[Dict] = None):
        """
        Inicializa o sistema de IA.

        Args:
            strategy_name: Nome da estratégia predefinida
            custom_strategy: Estratégia customizada (sobrescreve strategy_name)
        """
        if custom_strategy:
            self.strategy = custom_strategy
        elif strategy_name in self.STRATEGIES:
            self.strategy = self.STRATEGIES[strategy_name]
        else:
            # Fallback para random
            self.strategy = self.STRATEGIES["random"]

        self.strategy_name = strategy_name

    def choose_move(self,
                    attacker_stats,
                    defender_stats,
                    available_moves: List[str],
                    attacker_element: str,
                    defender_element: str) -> str:
        """
        Escolhe o melhor movimento baseado na estratégia.

        Args:
            attacker_stats: Stats da criatura que ataca
            defender_stats: Stats do defensor
            available_moves: Lista de nomes de movimentos disponíveis
            attacker_element: Tipo elemental do atacante
            defender_element: Tipo elemental do defensor

        Returns:
            Nome do movimento escolhido
        """
        if not available_moves:
            return "tackle"  # Fallback

        # Comportamento especial: random
        if self.strategy["behavior"] == "random":
            return random.choice(available_moves)

        # Comportamento especial: always_strongest
        if self.strategy["behavior"] == "always_strongest":
            return self._choose_highest_power(available_moves)

        # Sistema de scoring
        move_scores = {}
        for move_name in available_moves:
            score = self._calculate_move_score(
                move_name,
                attacker_stats,
                defender_stats,
                attacker_element,
                defender_element
            )
            move_scores[move_name] = score

        # Comportamento adaptativo baseado em HP
        if self.strategy["behavior"] == "hp_dependent":
            return self._choose_adaptive(move_scores, attacker_stats, defender_stats)

        # Comportamento conservador (defensive)
        if self.strategy["behavior"] == "conservative":
            return self._choose_conservative(move_scores, attacker_stats)

        # Escolhe movimento com maior score
        best_move = max(move_scores.items(), key=lambda x: x[1])

        # Adiciona um pouco de randomização (10% chance de não escolher o melhor)
        if random.random() < 0.1 and len(available_moves) > 1:
            # Escolhe segundo melhor ou aleatório
            sorted_moves = sorted(move_scores.items(), key=lambda x: x[1], reverse=True)
            if len(sorted_moves) > 1:
                return sorted_moves[1][0]

        return best_move[0]

    def _calculate_move_score(self,
                             move_name: str,
                             attacker_stats,
                             defender_stats,
                             attacker_element: str,
                             defender_element: str) -> float:
        """
        Calcula score de um movimento baseado nos pesos da estratégia.

        Returns:
            Score do movimento (quanto maior, melhor)
        """
        from combat.moves import get_move

        move = get_move(move_name)
        if not move:
            return 0.0

        weights = self.strategy["weights"]
        score = 0.0

        # Fator 1: Power do movimento
        if weights["power"] > 0:
            power_score = move.power / 100.0  # Normaliza (0-1)
            score += power_score * weights["power"]

        # Fator 2: Efetividade de tipo
        if weights["effectiveness"] > 0:
            effectiveness = ElementType.get_effectiveness(move.element_type, defender_element)
            # Converte: 2.0 → 1.0, 1.0 → 0.5, 0.5 → 0.0
            if effectiveness > 1.0:
                effectiveness_score = 1.0
            elif effectiveness == 1.0:
                effectiveness_score = 0.5
            else:  # 0.5
                effectiveness_score = 0.0
            score += effectiveness_score * weights["effectiveness"]

        # Fator 3: Threshold de HP (quanto menor HP, mais importante)
        if weights["hp_threshold"] > 0:
            attacker_hp_percent = attacker_stats.hp / attacker_stats.max_hp
            defender_hp_percent = defender_stats.hp / defender_stats.max_hp

            # Se HP do atacante está baixo, movimentos seguros ganham valor
            if attacker_hp_percent < 0.3:
                hp_score = move.accuracy / 100.0  # Prioriza acurácia
            # Se HP do defensor está baixo, movimentos fortes ganham valor
            elif defender_hp_percent < 0.3:
                hp_score = move.power / 100.0  # Prioriza poder
            else:
                hp_score = 0.5

            score += hp_score * weights["hp_threshold"]

        # Fator 4: Acurácia
        if weights["accuracy"] > 0:
            accuracy_score = move.accuracy / 100.0  # Normaliza (0-1)
            score += accuracy_score * weights["accuracy"]

        # Fator 5: STAB (Same Type Attack Bonus)
        if weights["same_type"] > 0:
            if move.element_type == attacker_element:
                stab_score = 1.0
            else:
                stab_score = 0.0
            score += stab_score * weights["same_type"]

        return score

    def _choose_highest_power(self, available_moves: List[str]) -> str:
        """Escolhe movimento com maior power."""
        from combat.moves import get_move

        best_move = available_moves[0]
        best_power = 0

        for move_name in available_moves:
            move = get_move(move_name)
            if move and move.power > best_power:
                best_power = move.power
                best_move = move_name

        return best_move

    def _choose_adaptive(self,
                        move_scores: Dict[str, float],
                        attacker_stats,
                        defender_stats) -> str:
        """
        Escolha adaptativa baseada em HP.

        - HP alto (>70%): Agressivo
        - HP médio (30-70%): Balanceado
        - HP baixo (<30%): Defensivo/seguro
        """
        attacker_hp_percent = attacker_stats.hp / attacker_stats.max_hp
        defender_hp_percent = defender_stats.hp / defender_stats.max_hp

        # HP baixo: prioriza acurácia
        if attacker_hp_percent < 0.3:
            from combat.moves import get_move
            # Filtra movimentos com alta acurácia
            safe_moves = {}
            for move_name, score in move_scores.items():
                move = get_move(move_name)
                if move and move.accuracy >= 90:
                    safe_moves[move_name] = score

            if safe_moves:
                return max(safe_moves.items(), key=lambda x: x[1])[0]

        # Defensor com HP baixo: finalizar
        if defender_hp_percent < 0.2:
            from combat.moves import get_move
            # Prioriza movimentos de alto poder
            power_moves = {}
            for move_name, score in move_scores.items():
                move = get_move(move_name)
                if move:
                    power_moves[move_name] = score + (move.power / 100.0)

            if power_moves:
                return max(power_moves.items(), key=lambda x: x[1])[0]

        # Caso normal: melhor score
        return max(move_scores.items(), key=lambda x: x[1])[0]

    def _choose_conservative(self,
                           move_scores: Dict[str, float],
                           attacker_stats) -> str:
        """
        Escolha conservadora (defensive).

        Prioriza movimentos seguros quando HP está baixo.
        """
        attacker_hp_percent = attacker_stats.hp / attacker_stats.max_hp

        # HP crítico: apenas movimentos 100% acurácia
        if attacker_hp_percent < 0.25:
            from combat.moves import get_move
            perfect_moves = {}
            for move_name, score in move_scores.items():
                move = get_move(move_name)
                if move and move.accuracy == 100:
                    perfect_moves[move_name] = score

            if perfect_moves:
                return max(perfect_moves.items(), key=lambda x: x[1])[0]

        # Caso normal
        return max(move_scores.items(), key=lambda x: x[1])[0]


def create_ai_from_json(ai_config: Optional[Dict[str, Any]]) -> BattleAI:
    """
    Cria uma instância de BattleAI a partir de configuração JSON.

    Args:
        ai_config: Dicionário com:
            - "strategy": nome da estratégia predefinida, OU
            - "custom": dicionário de estratégia customizada

    Returns:
        Instância de BattleAI configurada

    Examples:
        >>> # Usando estratégia predefinida
        >>> ai = create_ai_from_json({"strategy": "smart"})

        >>> # Usando estratégia customizada
        >>> ai = create_ai_from_json({
        ...     "custom": {
        ...         "weights": {"power": 2.0, "effectiveness": 1.5},
        ...         "behavior": "aggressive"
        ...     }
        ... })
    """
    if not ai_config:
        return BattleAI("random")

    if "custom" in ai_config:
        return BattleAI(custom_strategy=ai_config["custom"])
    elif "strategy" in ai_config:
        return BattleAI(ai_config["strategy"])
    else:
        return BattleAI("random")


def get_ai_for_creature(creature) -> BattleAI:
    """
    Retorna a IA apropriada para uma criatura.

    Verifica se a criatura tem uma estratégia definida em species.ai_strategy
    """
    if hasattr(creature, 'species') and hasattr(creature.species, 'ai_strategy'):
        return create_ai_from_json(creature.species.ai_strategy)
    else:
        # Default: IA aleatória (comportamento atual)
        return BattleAI("random")
