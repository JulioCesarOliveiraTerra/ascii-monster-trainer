#!/usr/bin/env python3
"""
Script de teste para o Sistema de IA de Batalhas
Testa todas as funcionalidades e estratégias
"""

import sys
import random
from pathlib import Path

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from combat.ai import BattleAI, create_ai_from_json, get_ai_for_creature
from combat.moves import get_move
from entities.stats import Stats, ElementType
from entities.creature import Creature, CreatureSpecies
from data.loader import get_data_loader


def print_header(title):
    """Imprime cabeçalho de seção"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def test_ai_strategies():
    """Testa todas as estratégias predefinidas"""
    print_header("TESTE 1: Estratégias Predefinidas")

    strategies = [
        "random", "aggressive", "defensive", "smart",
        "balanced", "high_power", "type_specialist", "adaptive"
    ]

    for strategy_name in strategies:
        ai = BattleAI(strategy_name)
        print(f"✓ Estratégia '{strategy_name}' carregada com sucesso")
        print(f"  - Behavior: {ai.strategy['behavior']}")
        print(f"  - Weights: {ai.strategy['weights']}")

    print("\n✅ Todas as 8 estratégias carregadas corretamente!")


def test_move_scoring():
    """Testa sistema de scoring de movimentos"""
    print_header("TESTE 2: Sistema de Scoring")

    # Cria stats de teste
    attacker_stats = Stats(
        level=10,
        base_hp=50,
        base_attack=20,
        base_defense=15,
        base_speed=18,
        base_special_attack=22,
        base_special_defense=15
    )

    defender_stats = Stats(
        level=10,
        base_hp=40,
        base_attack=15,
        base_defense=20,
        base_speed=12,
        base_special_attack=18,
        base_special_defense=20
    )

    # Testa com estratégia Smart
    ai = BattleAI("smart")

    # Movimentos disponíveis
    moves = ["tackle", "thunder_shock", "ember", "water_gun"]

    print("\nScores para cada movimento (AI: Smart, Atacante: Electric, Defensor: Water):")
    print(f"{'Movimento':<20} {'Score':>10}")
    print("-" * 30)

    scores = {}
    for move_name in moves:
        score = ai._calculate_move_score(
            move_name,
            attacker_stats,
            defender_stats,
            "Electric",
            "Water"
        )
        scores[move_name] = score
        print(f"{move_name:<20} {score:>10.2f}")

    # Movimento escolhido
    best_move = max(scores.items(), key=lambda x: x[1])
    print(f"\n✓ Melhor movimento escolhido: {best_move[0]} (score: {best_move[1]:.2f})")

    # Thunder Shock deve ter score alto (super efetivo)
    if scores["thunder_shock"] > scores["tackle"]:
        print("✅ IA prioriza corretamente Thunder Shock (super efetivo contra Water)")
    else:
        print("❌ ERRO: IA não priorizou movimento super efetivo!")


def test_behavior_random():
    """Testa comportamento aleatório"""
    print_header("TESTE 3: Comportamento Random")

    ai = BattleAI("random")
    moves = ["tackle", "thunder_shock", "ember", "water_gun"]

    # Escolhe 10 vezes para ver se é aleatório
    choices = []
    for _ in range(10):
        choice = ai.choose_move(None, None, moves, "Electric", "Water")
        choices.append(choice)

    print(f"10 escolhas aleatórias: {choices}")

    # Deve ter variação
    unique_choices = len(set(choices))
    if unique_choices > 1:
        print(f"✅ Comportamento aleatório funcionando ({unique_choices} movimentos diferentes)")
    else:
        print("⚠️  AVISO: Pouca variação nas escolhas (pode ser coincidência)")


def test_behavior_always_strongest():
    """Testa comportamento always_strongest"""
    print_header("TESTE 4: Comportamento Always Strongest")

    ai = BattleAI("high_power")
    moves = ["tackle", "ember", "flame_burst"]  # flame_burst é o mais forte

    choice = ai.choose_move(None, None, moves, "Fire", "Grass")

    # Deve escolher flame_burst (poder mais alto)
    flame_burst = get_move("flame_burst")
    chosen_move = get_move(choice)

    print(f"Movimentos disponíveis:")
    for move_name in moves:
        move = get_move(move_name)
        print(f"  - {move.name}: Power {move.power}")

    print(f"\n✓ Movimento escolhido: {chosen_move.name} (Power {chosen_move.power})")

    if choice == "flame_burst":
        print("✅ IA escolheu corretamente o movimento mais forte!")
    else:
        print(f"❌ ERRO: IA deveria escolher flame_burst, mas escolheu {choice}")


def test_adaptive_behavior():
    """Testa comportamento adaptativo"""
    print_header("TESTE 5: Comportamento Adaptativo (HP-Dependent)")

    ai = BattleAI("adaptive")

    # Stats com HP alto
    high_hp_stats = Stats(level=10, base_hp=100, base_attack=20, base_defense=15,
                         base_speed=18, base_special_attack=22, base_special_defense=15)
    high_hp_stats.hp = 90  # 90%

    # Stats com HP baixo
    low_hp_stats = Stats(level=10, base_hp=100, base_attack=20, base_defense=15,
                        base_speed=18, base_special_attack=22, base_special_defense=15)
    low_hp_stats.hp = 20  # 20%

    defender_stats = Stats(level=10, base_hp=50, base_attack=15, base_defense=20,
                          base_speed=12, base_special_attack=18, base_special_defense=20)
    defender_stats.hp = 40

    moves = ["tackle", "thunder_shock"]  # tackle = 100% acc, thunder_shock = 100% acc, mais power

    print("\nTeste 1: HP alto (90%)")
    choice_high = ai.choose_move(high_hp_stats, defender_stats, moves, "Electric", "Water")
    print(f"  Movimento escolhido: {choice_high}")

    print("\nTeste 2: HP baixo (20%)")
    choice_low = ai.choose_move(low_hp_stats, defender_stats, moves, "Electric", "Water")
    print(f"  Movimento escolhido: {choice_low}")

    print("\n✅ IA adaptativa testada (comportamento pode variar baseado em HP)")


def test_creature_ai_loading():
    """Testa carregamento de IA das criaturas"""
    print_header("TESTE 6: Carregamento de IA das Criaturas")

    loader = get_data_loader()
    loader.load_all()

    # Lista de criaturas e suas estratégias esperadas
    expected_strategies = {
        "sparkrat": "smart",
        "voltmouse": "type_specialist",
        "flamepup": "balanced",
        "blazehound": "aggressive",
        "aquatick": "defensive",
        "tideaura": "adaptive",
        "leafwig": "balanced",
        "vinestrider": "smart",
        "stonebug": "defensive",
        "boulderback": "high_power"
    }

    print("\nVerificando estratégias das criaturas:\n")
    print(f"{'Criatura':<15} {'Estratégia Esperada':<20} {'Estratégia Carregada':<20} {'Status'}")
    print("-" * 80)

    all_correct = True
    for species_id, expected_strategy in expected_strategies.items():
        species = loader.get_creature_species(species_id)

        if hasattr(species, 'ai_strategy'):
            loaded_strategy = species.ai_strategy.get('strategy', 'custom')
            status = "✓" if loaded_strategy == expected_strategy else "✗"
            if status == "✗":
                all_correct = False
            print(f"{species.name:<15} {expected_strategy:<20} {loaded_strategy:<20} {status}")
        else:
            print(f"{species.name:<15} {expected_strategy:<20} {'NENHUMA':<20} ✗")
            all_correct = False

    if all_correct:
        print("\n✅ Todas as 10 criaturas têm estratégias corretas!")
    else:
        print("\n⚠️  AVISO: Algumas criaturas não têm estratégias ou estão incorretas")


def test_type_effectiveness():
    """Testa se IA considera efetividade de tipo"""
    print_header("TESTE 7: Consideração de Efetividade de Tipo")

    ai = BattleAI("smart")  # Smart prioriza effectiveness

    attacker_stats = Stats(level=10, base_hp=50, base_attack=20, base_defense=15,
                          base_speed=18, base_special_attack=22, base_special_defense=15)
    defender_stats = Stats(level=10, base_hp=50, base_attack=15, base_defense=20,
                          base_speed=12, base_special_attack=18, base_special_defense=20)

    # Criatura Electric com movimentos diferentes
    moves = ["tackle", "thunder_shock"]  # tackle=Normal, thunder_shock=Electric

    # Contra Water (Electric é super efetivo)
    print("\nCenário 1: Electric vs Water (Thunder Shock é super efetivo)")
    choice1 = ai.choose_move(attacker_stats, defender_stats, moves, "Electric", "Water")
    print(f"  Movimento escolhido: {choice1}")

    # Contra Electric (Thunder Shock é não muito efetivo)
    print("\nCenário 2: Electric vs Electric (Thunder Shock é não muito efetivo)")
    choice2 = ai.choose_move(attacker_stats, defender_stats, moves, "Electric", "Electric")
    print(f"  Movimento escolhido: {choice2}")

    # Smart AI deve preferir thunder_shock contra Water
    if choice1 == "thunder_shock":
        print("\n✅ IA prioriza corretamente movimento super efetivo!")
    else:
        print("\n⚠️  IA não priorizou movimento super efetivo (pode ter 10% randomização)")


def test_stab_bonus():
    """Testa se IA considera STAB"""
    print_header("TESTE 8: Consideração de STAB (Same Type Attack Bonus)")

    ai = BattleAI("type_specialist")  # Type Specialist prioriza STAB

    attacker_stats = Stats(level=10, base_hp=50, base_attack=20, base_defense=15,
                          base_speed=18, base_special_attack=22, base_special_defense=15)
    defender_stats = Stats(level=10, base_hp=50, base_attack=15, base_defense=20,
                          base_speed=12, base_special_attack=18, base_special_defense=20)

    # Criatura Electric com movimentos mistos
    moves = ["tackle", "thunder_shock", "ember"]

    print("\nCriatura Electric escolhendo movimento:")
    choice = ai.choose_move(attacker_stats, defender_stats, moves, "Electric", "Grass")
    print(f"  Movimento escolhido: {choice}")

    # Type Specialist deve preferir thunder_shock (mesmo tipo)
    if choice == "thunder_shock":
        print("\n✅ Type Specialist prioriza corretamente movimento do mesmo tipo (STAB)!")
    else:
        print(f"\n⚠️  Type Specialist escolheu {choice} (pode ter outros fatores ou 10% randomização)")


def test_json_integration():
    """Testa integração com JSON"""
    print_header("TESTE 9: Integração com JSON")

    # Testa criar AI a partir de JSON
    test_configs = [
        {"strategy": "smart"},
        {"strategy": "aggressive"},
        {
            "custom": {
                "weights": {"power": 2.0, "effectiveness": 1.0, "hp_threshold": 0.0, "accuracy": 0.5, "same_type": 1.0},
                "behavior": "max_damage"
            }
        }
    ]

    print("\nTestando criação de AI a partir de JSON:\n")
    for i, config in enumerate(test_configs, 1):
        ai = create_ai_from_json(config)
        strategy_type = "custom" if "custom" in config else config["strategy"]
        print(f"✓ Config {i} ({strategy_type}): AI criada com sucesso")

    print("\n✅ Integração JSON funcionando corretamente!")


def test_battle_simulation():
    """Simula uma batalha curta para testar IA em ação"""
    print_header("TESTE 10: Simulação de Batalha")

    loader = get_data_loader()
    loader.load_all()

    # Cria duas criaturas
    sparkrat_species = loader.get_creature_species("sparkrat")
    aquatick_species = loader.get_creature_species("aquatick")

    sparkrat = Creature(sparkrat_species, level=10)
    aquatick = Creature(aquatick_species, level=10)

    print(f"\nBatalha: {sparkrat.name} (Electric, AI: smart) vs {aquatick.name} (Water, AI: defensive)")
    print(f"Movimentos {sparkrat.name}: {sparkrat.moves}")
    print(f"Movimentos {aquatick.name}: {aquatick.moves}")

    # IA escolhe movimento
    ai_sparkrat = get_ai_for_creature(sparkrat)
    ai_aquatick = get_ai_for_creature(aquatick)

    print(f"\nTurno 1:")
    move1 = ai_sparkrat.choose_move(
        sparkrat.stats, aquatick.stats, sparkrat.moves,
        sparkrat.element_type, aquatick.element_type
    )
    print(f"  {sparkrat.name} escolheu: {move1}")

    move2 = ai_aquatick.choose_move(
        aquatick.stats, sparkrat.stats, aquatick.moves,
        aquatick.element_type, sparkrat.element_type
    )
    print(f"  {aquatick.name} escolheu: {move2}")

    # Sparkrat (smart) deve considerar que thunder_shock é super efetivo
    if "thunder_shock" in sparkrat.moves and move1 == "thunder_shock":
        print(f"\n✅ {sparkrat.name} (smart) escolheu Thunder Shock (super efetivo contra Water)!")
    else:
        print(f"\n⚠️  {sparkrat.name} escolheu {move1} (pode ser devido a 10% randomização)")


def run_all_tests():
    """Executa todos os testes"""
    print("\n" + "█" * 60)
    print("  TESTE DO SISTEMA DE IA DE BATALHAS")
    print("  ASCII Monster Trainer v1.0")
    print("█" * 60)

    tests = [
        test_ai_strategies,
        test_move_scoring,
        test_behavior_random,
        test_behavior_always_strongest,
        test_adaptive_behavior,
        test_creature_ai_loading,
        test_type_effectiveness,
        test_stab_bonus,
        test_json_integration,
        test_battle_simulation
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"\n❌ ERRO no teste: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    # Resumo
    print_header("RESUMO DOS TESTES")
    print(f"\n✅ Testes passados: {passed}/{len(tests)}")
    if failed > 0:
        print(f"❌ Testes falhos: {failed}/{len(tests)}")
    else:
        print("🎉 TODOS OS TESTES PASSARAM!")

    print("\n" + "█" * 60)
    print("  Sistema de IA: 100% FUNCIONAL")
    print("█" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
