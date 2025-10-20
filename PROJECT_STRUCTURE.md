# Estrutura do Projeto ASCII Monster Trainer

```
ascii-monster-trainer/
│
├── README.md                  # Documentação principal
├── QUICKSTART.md             # Guia rápido de início
├── DEVELOPMENT.md            # Guia de desenvolvimento
├── PROJECT_STRUCTURE.md      # Este arquivo
├── .gitignore               # Arquivos ignorados pelo git
├── requirements.txt         # Dependências Python
├── run.sh                   # Script para executar o jogo
│
├── assets/                  # Assets do jogo (futuro)
│   └── tilesets/           # Tilesets opcionais
│
├── venv/                   # Ambiente virtual Python (não commitado)
│
└── src/                    # Código fonte
    ├── __init__.py
    ├── main.py            # Ponto de entrada do jogo
    ├── engine.py          # Engine principal e loop do jogo
    │
    ├── entities/          # Sistema de entidades
    │   ├── __init__.py
    │   ├── stats.py       # Sistema de stats e tipos
    │   ├── creature.py    # Criaturas e espécies
    │   └── player.py      # Jogador
    │
    ├── combat/            # Sistema de combate
    │   ├── __init__.py
    │   ├── moves.py       # Movimentos/ataques
    │   └── battle.py      # Engine de batalha
    │
    ├── world/             # Sistema de mundo
    │   ├── __init__.py
    │   ├── tiles.py       # Tipos de terreno
    │   └── map.py         # Mapas e geração
    │
    └── ui/                # Interface do usuário
        ├── __init__.py
        ├── renderer.py    # Renderização ASCII
        └── menus.py       # Sistema de menus
```

## Descrição dos Módulos

### Core (`src/`)

#### `main.py` (65 linhas)
- Ponto de entrada do jogo
- Inicializa contexto tcod
- Loop principal do jogo
- Tratamento de erros

#### `engine.py` (~370 linhas)
- GameEngine: classe principal que orquestra tudo
- Gerenciamento de estados (menu, jogando, batalha, etc.)
- Processamento de input por estado
- Coordenação entre renderização e lógica

### Entities (`src/entities/`)

#### `stats.py` (~100 linhas)
- **Stats**: Dataclass com HP, ATK, DEF, SPD, etc.
- Sistema de níveis e experiência
- Cálculo de dano e cura
- **ElementType**: Tipos elementais e tabela de efetividade

#### `creature.py` (~200 linhas)
- **CreatureSpecies**: Define espécies de criaturas
- **Creature**: Instância individual de uma criatura
- **SPECIES_DATABASE**: 10 espécies pré-definidas
- Sistema de evolução
- Geração de criaturas aleatórias

#### `player.py` (~90 linhas)
- **Player**: Representa o jogador
- Gerencia equipe de até 6 criaturas
- Sistema de armazenamento
- Inventário (Pokeballs, Potions)
- Troca e gerenciamento de criaturas

### Combat (`src/combat/`)

#### `moves.py` (~160 linhas)
- **Move**: Define um movimento/ataque
- Cálculo de dano baseado em stats
- Verificação de acerto
- **MOVES_DATABASE**: ~15 movimentos pré-definidos
- Movimentos padrão por tipo elemental

#### `battle.py` (~270 linhas)
- **Battle**: Engine de batalha por turnos
- Gerencia combate entre jogador e selvagem
- Sistema de captura com taxa baseada em HP/nível
- Sistema de fuga
- IA básica (escolha aleatória de movimento)
- Log de batalha
- Distribuição de experiência

### World (`src/world/`)

#### `tiles.py` (~80 linhas)
- **Tile**: Define um tipo de terreno
- **TileType**: Tipos pré-definidos (grama, água, árvore, etc.)
- Taxa de encontro de criaturas por tile
- Propriedades de walkability
- Mapeamento símbolo→tile

#### `map.py` (~160 linhas)
- **GameMap**: Representa um mapa do jogo
- Sistema de colisão
- Verificação de encontros
- Geração procedural de mapas
- Carregamento de mapas de strings
- Funções helper (mapa inicial, dungeon de teste)

### UI (`src/ui/`)

#### `renderer.py` (~200 linhas)
- **Renderer**: Renderização usando tcod
- Renderiza mapa com sistema de câmera
- UI de jogo (status, mensagens)
- UI de batalha
- Sistema de menus genérico
- Composição de consoles múltiplos

#### `menus.py` (~140 linhas)
- **Menu**: Classe base para menus
- **MainMenu**: Menu principal
- **PauseMenu**: Menu de pausa
- **BattleMenu**: Menu de batalha
- **MovesMenu**: Menu de movimentos
- **PartyMenu**: Menu da equipe
- **ConfirmDialog**: Diálogos de confirmação
- Helpers de formatação (caixas ASCII)

## Estatísticas do Projeto

### Linhas de Código (aproximado)
- **Total**: ~1,800 linhas
- Core (main + engine): ~435 linhas
- Entities: ~390 linhas
- Combat: ~430 linhas
- World: ~240 linhas
- UI: ~340 linhas

### Features Implementadas
✅ Sistema completo de criaturas (10 espécies, 5 linhas evolutivas)
✅ Sistema de batalha por turnos
✅ Sistema de tipos e efetividade
✅ Captura de criaturas
✅ Sistema de experiência e níveis
✅ Evolução automática
✅ Geração procedural de mapas
✅ Sistema de câmera que segue jogador
✅ Múltiplos movimentos (~15)
✅ Centro de cura
✅ Inventário básico
✅ Menus completos (navegação, batalha, equipe)

### Arquivos de Configuração
- `requirements.txt`: 2 dependências (tcod, numpy)
- `.gitignore`: Ignora venv, cache, etc.
- `run.sh`: Script de execução

### Documentação
- `README.md`: ~60 linhas
- `QUICKSTART.md`: ~350 linhas
- `DEVELOPMENT.md`: ~270 linhas
- `PROJECT_STRUCTURE.md`: Este arquivo

## Dependências

### Runtime
- **tcod** (>=13.8.1): Biblioteca roguelike
  - Renderização de consoles ASCII
  - Sistema de input
  - Gerenciamento de janela
- **numpy** (>=1.24.0): Usado internamente pelo tcod

### Development (recomendado)
- **pytest**: Para testes
- **black**: Formatação de código
- **pylint**: Linting

## Fluxo de Execução

1. **main.py** inicializa o contexto tcod
2. Cria instância de **GameEngine**
3. Loop principal:
   - Processa eventos (input do usuário)
   - Atualiza estado do jogo
   - Renderiza frame
4. GameEngine gerencia estados:
   - **MAIN_MENU**: Menu inicial
   - **PLAYING**: Exploração do mundo
   - **BATTLE_MENU**: Escolha de ação em batalha
   - **MOVES_MENU**: Escolha de movimento
   - **PARTY_MENU**: Visualização da equipe
   - **GAME_OVER**: Fim de jogo

## Pontos de Extensão

### Fácil de Adicionar
- Novas criaturas (SPECIES_DATABASE)
- Novos movimentos (MOVES_DATABASE)
- Novos tipos de tile (TileType)
- Novos mapas (funções create_*)
- Novos menus (herdar de Menu)

### Moderado
- Sistema de salvamento (serialização do Player + GameMap)
- NPCs (nova entidade + diálogos)
- Itens adicionais (classe Item)
- Status effects (Poisoned, Burned, etc.)
- Animações (tcod.console.blit com efeitos)

### Complexo
- Multiplayer (networking)
- Breeding system (genética)
- IA avançada (algoritmos de decisão)
- Geração procedural avançada (dungeons complexas)

## Convenções de Código

- Classes em PascalCase
- Funções e variáveis em snake_case
- Constantes em UPPER_SNAKE_CASE
- Type hints sempre que possível
- Docstrings em todas as classes e funções públicas
- Imports organizados (stdlib → terceiros → locais)

## Performance

### Atual
- ~60 FPS em hardware moderno
- Renderização de mapas 60x40
- Sem otimizações agressivas

### Potenciais Melhorias
- Cache de tiles renderizados
- Dirty rectangles (renderizar só o que mudou)
- Spatial hashing para colisões
- Lazy loading de mapas grandes

## Testing

### Áreas para Testar
- [ ] Cálculo de dano de movimentos
- [ ] Sistema de captura
- [ ] Evolução de criaturas
- [ ] Geração de mapas
- [ ] Colisões e movimento
- [ ] Estados de batalha
- [ ] Sistema de experiência

### Como Testar
```bash
# Instalar pytest
pip install pytest

# Criar testes em tests/
# Executar
pytest tests/
```

## Contribuindo

Veja `DEVELOPMENT.md` para guia completo de desenvolvimento.

Áreas que precisam de atenção:
1. Balanceamento (stats das criaturas)
2. IA de batalha
3. Conteúdo (mais criaturas e movimentos)
4. Polish (animações, efeitos visuais)
5. UX (menus mais intuitivos)
