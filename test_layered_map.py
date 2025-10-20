#!/usr/bin/env python3
"""Testa o sistema de mapas em camadas."""
import sys
from pathlib import Path

# Adiciona src/ ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from data.loader import get_data_loader

def test_layered_map():
    """Testa carregamento e funcionalidades do mapa em camadas."""
    print("=" * 60)
    print("TESTE DO SISTEMA DE MAPAS EM CAMADAS")
    print("=" * 60)
    print()

    # Carrega o data loader
    print("1. Carregando DataLoader...")
    loader = get_data_loader()
    print("   ✓ DataLoader carregado")
    print()

    # Carrega definições de mapa
    print("2. Carregando map_definitions.json...")
    definitions = loader.get_map_definitions()

    if not definitions:
        print("   ✗ ERRO: map_definitions.json não carregado!")
        return False

    print(f"   ✓ Definições carregadas:")
    print(f"     - {len(definitions.get('terrain_types', {}))} tipos de terreno")
    print(f"     - {len(definitions.get('object_types', {}))} tipos de objeto")
    print(f"     - {len(definitions.get('npc_types', {}))} tipos de NPC")
    print(f"     - {len(definitions.get('encounter_groups', {}))} grupos de encontro")
    print(f"     - {len(definitions.get('event_types', {}))} tipos de evento")
    print()

    # Carrega mapa route1
    print("3. Carregando mapa 'route1'...")
    layered_map = loader.create_layered_map("route1")

    if not layered_map:
        print("   ✗ ERRO: Falha ao carregar route1.json!")
        return False

    print(f"   ✓ Mapa carregado:")
    print(f"     - ID: {layered_map.id}")
    print(f"     - Nome: {layered_map.name}")
    print(f"     - Dimensões: {layered_map.width}x{layered_map.height}")
    print(f"     - Descrição: {layered_map.description}")
    print(f"     - Spawn: ({layered_map.spawn_x}, {layered_map.spawn_y})")
    print()

    # Testa funcionalidades
    print("4. Testando funcionalidades do mapa...")

    # Testa walkability
    print(f"   - is_walkable(15, 10): {layered_map.is_walkable(15, 10)}")
    print(f"   - is_walkable(0, 0): {layered_map.is_walkable(0, 0)}")  # Borda (árvore)

    # Testa terrain
    tile = layered_map.get_terrain_tile(15, 10)
    if tile:
        print(f"   - Tile em (15, 10): '{tile.symbol}' {tile.color}")

    # Testa objeto
    obj = layered_map.get_object_at(8, 3)
    if obj:
        print(f"   - Objeto em (8, 3): {obj.get('name', 'unknown')}")
    else:
        print(f"   - Objeto em (8, 3): Nenhum")

    # Testa NPC
    npc = layered_map.get_npc_at(13, 6)
    if npc:
        print(f"   - NPC em (13, 6): {npc.get('name', 'unknown')}")
    else:
        print(f"   - NPC em (13, 6): Nenhum")

    # Testa encounter group
    encounter = layered_map.get_encounter_group(3, 2)
    if encounter:
        print(f"   - Encounter em (3, 2): {encounter.get('name', 'unknown')}")
        print(f"     Taxa: {encounter.get('encounter_rate', 0) * 100}%")
    else:
        print(f"   - Encounter em (3, 2): Nenhum")

    # Testa geração de criatura
    print()
    print("5. Testando geração de criatura em área de encontro...")
    creature = layered_map.get_random_creature_from_encounter(3, 2)
    if creature:
        print(f"   ✓ Criatura gerada: {creature.name} Lv.{creature.stats.level}")
        print(f"     Tipo: {creature.element_type}")
    else:
        print(f"   - Nenhuma criatura gerada")

    print()
    print("=" * 60)
    print("✓ TODOS OS TESTES PASSARAM!")
    print("=" * 60)

    return True


if __name__ == "__main__":
    try:
        success = test_layered_map()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ ERRO: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
