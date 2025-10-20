# Guia de Desenvolvimento

## Estrutura do Código

### entities/
Gerencia todas as entidades do jogo (criaturas, jogador, stats).

- **stats.py**: Sistema de stats e tipos elementais
  - Define Stats (HP, ATK, DEF, etc.)
  - Sistema de níveis e experiência
  - Tabela de efetividade de tipos

- **creature.py**: Sistema de criaturas
  - Define espécies de criaturas (CreatureSpecies)
  - Database de criaturas com stats base
  - Sistema de evolução
  - Geração de criaturas selvagens

- **player.py**: Sistema do jogador
  - Gerencia equipe de criaturas (máx 6)
  - Inventário de itens
  - Sistema de armazenamento

### combat/
Sistema de batalha por turnos.

- **moves.py**: Movimentos/ataques
  - Database de movimentos
  - Cálculo de dano
  - Movimentos por tipo elemental

- **battle.py**: Engine de batalha
  - Batalhas por turnos
  - Sistema de captura
  - Sistema de fuga
  - IA básica para oponentes

### world/
Sistema de mundo e mapas.

- **tiles.py**: Tipos de terreno
  - Define tiles do jogo
  - Taxa de encontro de criaturas
  - Walkability

- **map.py**: Geração e gerenciamento de mapas
  - Geração procedural de mapas
  - Carregamento de mapas de strings
  - Sistema de colisão

### ui/
Interface do usuário.

- **renderer.py**: Renderização ASCII com tcod
  - Renderiza mapa com câmera
  - UI de batalha
  - Menus

- **menus.py**: Sistema de menus
  - Menus de navegação
  - Diálogos
  - Formatação de texto

## Como Adicionar Conteúdo

### Adicionar Nova Criatura

Em `entities/creature.py`, adicione à `SPECIES_DATABASE`:

```python
"novacriat": CreatureSpecies(
    name="NovaCriat",
    symbol="x",
    color=(R, G, B),
    element_type=ElementType.FIRE,
    base_stats={"hp": 30, "attack": 12, ...},
    evolution_level=16,
    evolves_into="evolucao",
    description="Descrição da criatura."
),
```

### Adicionar Novo Movimento

Em `combat/moves.py`, adicione à `MOVES_DATABASE`:

```python
"novo_ataque": Move(
    name="Novo Ataque",
    element_type=ElementType.FIRE,
    power=60,
    accuracy=90,
    is_physical=True,
    description="Descrição do ataque."
),
```

### Criar Novo Mapa

Em `world/map.py`:

```python
def create_meu_mapa() -> GameMap:
    mapa_string = """
    ███████
    █.....█
    █..H..█
    █.....█
    ███████
    """

    game_map = GameMap(7, 5)
    game_map.load_from_string(mapa_string)
    return game_map
```

### Adicionar Novo Tipo Elemental

1. Em `entities/stats.py`, adicione à classe `ElementType`:
```python
NOVO_TIPO = "NovoTipo"
```

2. Adicione interações na tabela `EFFECTIVENESS`

3. Crie movimentos desse tipo em `combat/moves.py`

## Ideias para Expansão

### Curto Prazo
- [ ] Sistema de salvamento/carregamento
- [ ] Mais espécies de criaturas (objetivo: 30+)
- [ ] Mais movimentos (objetivo: 40+)
- [ ] Sistema de itens expandido (super poções, revive, etc.)
- [ ] NPCs treinadores
- [ ] Múltiplas áreas/mapas
- [ ] Sistema de diálogo

### Médio Prazo
- [ ] Geração procedural de dungeons
- [ ] Sistema de quests
- [ ] Lojas para comprar itens
- [ ] Criaturas lendárias raras
- [ ] Movimentos especiais (status effects: paralisia, queimadura)
- [ ] Sistema de clima (afeta tipos)
- [ ] Animações de batalha (texto/efeitos)
- [ ] Música/sons (opcional)

### Longo Prazo
- [ ] Multiplayer (batalhas entre jogadores)
- [ ] Sistema de breeding (cruzamento de criaturas)
- [ ] Torneios
- [ ] Mundo aberto expandido
- [ ] Sistema de crafting para itens
- [ ] Customização visual do personagem
- [ ] Achievements/conquistas
- [ ] Diferentes dificuldades

## Dicas de Desenvolvimento

### Testando Batalhas
Para testar batalhas rapidamente, modifique `engine.py` e adicione no `new_game()`:
```python
# Adiciona mais criaturas para teste
for species_name in ["flamepup", "aquatick", "leafwig"]:
    species = get_species(species_name)
    if species:
        creature = species.create_instance(level=5)
        self.player.add_to_party(creature)
```

### Debug Mode
Adicione uma flag de debug no `GameEngine.__init__`:
```python
self.debug = True
```

E use para cheats úteis durante desenvolvimento:
```python
if self.debug and event.sym == tcod.event.KeySym.F1:
    self.player.pokeballs = 99
    self.player.potions = 99
```

### Performance
- Use `cProfile` para identificar bottlenecks
- Cache cálculos pesados (ex: pathfinding)
- Limite redesenho apenas ao necessário

## Arquitetura

O jogo segue uma arquitetura modular:

1. **engine.py** - Loop principal e gerenciamento de estados
2. **entities/** - Lógica de entidades
3. **combat/** - Lógica de batalha
4. **world/** - Lógica de mundo/mapas
5. **ui/** - Apresentação visual

Cada módulo é independente e pode ser testado separadamente.

## Testes

Para testar componentes individualmente, crie scripts em `tests/`:

```python
# tests/test_battle.py
from entities.player import Player
from entities.creature import get_species
from combat.battle import Battle

player = Player("Test")
player.add_to_party(get_species("sparkrat").create_instance(5))

wild = get_species("flamepup").create_instance(3)

battle = Battle(player, wild)
# ... testes
```

## Recursos Úteis

- [tcod documentation](https://python-tcod.readthedocs.io/)
- [RogueBasin](http://www.roguebasin.com/) - Tutoriais de roguelikes
- [/r/roguelikedev](https://www.reddit.com/r/roguelikedev/)

## Contribuindo

Ideias para melhorias são bem-vindas! Áreas que precisam de atenção:

1. Balanceamento de stats das criaturas
2. IA mais inteligente para batalhas
3. Geração de mapas mais interessante
4. Sistema de evolução mais complexo
5. Arte ASCII para criaturas evoluídas
