# 🗺️ Sistema de Mapas em Camadas (Layered Map System)

## Visão Geral

O jogo usa um **sistema de mapas em camadas** onde cada mapa é composto por múltiplas matrizes numéricas, cada uma representando um aspecto diferente do mapa.

Este sistema permite total personalização via JSON, sem necessidade de tocar no código!

---

## 📐 Estrutura do Sistema

### Arquivos Principais

1. **`data/map_definitions.json`** - Define o que cada ID significa
   - Tipos de terreno (grama, água, árvore, etc.)
   - Tipos de objeto (portas, baús, items, etc.)
   - Tipos de NPC (treinadores, vendedores, etc.)
   - Grupos de encontro (quais criaturas aparecem onde)
   - Tipos de evento (cura, armadilha, teletransporte, etc.)

2. **`data/maps/*.json`** - Mapas individuais
   - Cada mapa tem 6 camadas (layers)
   - Matrizes de números que referenciam os IDs das definições
   - Exemplo: `data/maps/route1.json`

---

## 🎨 As 6 Camadas (Layers)

Cada mapa possui estas 6 camadas:

### 1. **Terrain** (Terreno)
Define o tipo de chão/terreno em cada posição.

**IDs Disponíveis:**
- `0` = void (vazio/preto)
- `1` = grass (grama)
- `2` = tall_grass (grama alta)
- `3` = water (água)
- `4` = tree (árvore)
- `5` = rock (pedra)
- `6` = path (caminho)
- `7` = sand (areia)
- `8` = flower (flor)
- `9` = mountain (montanha)

**Exemplo:**
```json
"terrain": [
  [4, 4, 4, 4, 4],  // Linha de árvores (borda)
  [4, 1, 1, 1, 4],  // Grama no meio
  [4, 2, 2, 2, 4],  // Grama alta
  [4, 1, 1, 1, 4],
  [4, 4, 4, 4, 4]
]
```

### 2. **Collision** (Colisão)
Define onde o jogador pode ou não andar.

**Valores:**
- `0` = walkable (pode andar)
- `1` = blocked (bloqueado)

**Exemplo:**
```json
"collision": [
  [1, 1, 1, 1, 1],  // Borda bloqueada
  [1, 0, 0, 0, 1],  // Interior livre
  [1, 0, 0, 0, 1],
  [1, 0, 0, 0, 1],
  [1, 1, 1, 1, 1]
]
```

### 3. **Objects** (Objetos)
Objetos interativos no mapa.

**IDs Disponíveis:**
- `0` = none (nenhum objeto)
- `1` = sign (placa com mensagem)
- `2` = door_closed (porta fechada)
- `3` = door_open (porta aberta)
- `4` = chest_closed (baú fechado)
- `5` = chest_open (baú aberto)
- `6` = pokeball_item (pokeball no chão)
- `7` = potion_item (potion no chão)

**Exemplo:**
```json
"objects": [
  [0, 0, 0, 0, 0],
  [0, 1, 0, 0, 0],  // Placa em (1, 1)
  [0, 0, 0, 6, 0],  // Pokeball em (3, 2)
  [0, 0, 0, 0, 0],
  [0, 0, 0, 0, 0]
]
```

### 4. **NPCs** (Personagens)
Posições de NPCs no mapa.

**IDs Disponíveis:**
- `0` = none (sem NPC)
- `1` = trainer_basic (treinador básico)
- `2` = trainer_advanced (treinador avançado)
- `3` = healer (curador)
- `4` = shopkeeper (lojista)
- `5` = npc_friendly (NPC amigável)

**Exemplo:**
```json
"npcs": [
  [0, 0, 0, 0, 0],
  [0, 0, 0, 0, 0],
  [0, 1, 0, 0, 0],  // Treinador em (1, 2)
  [0, 0, 0, 3, 0],  // Curador em (3, 3)
  [0, 0, 0, 0, 0]
]
```

### 5. **Encounters** (Encontros)
Grupos de encontro de criaturas.

**IDs Disponíveis:**
- `0` = none (sem encontros)
- `1` = route_1_common (criaturas comuns - Route 1)
- `2` = route_1_rare (criaturas raras - Route 1)
- `3` = water_encounters (encontros aquáticos)
- `4` = forest_encounters (encontros florestais)
- `5` = mountain_encounters (encontros montanhosos)

**Exemplo:**
```json
"encounters": [
  [0, 0, 0, 0, 0],
  [0, 1, 1, 1, 0],  // Área com criaturas comuns
  [0, 1, 1, 1, 0],
  [0, 2, 2, 2, 0],  // Área com criaturas raras
  [0, 0, 0, 0, 0]
]
```

### 6. **Events** (Eventos)
Eventos especiais que ocorrem ao pisar em um tile.

**IDs Disponíveis:**
- `0` = none (sem evento)
- `1` = heal_spot (ponto de cura)
- `2` = trap (armadilha)
- `3` = item_pokeball (encontra pokeball)
- `4` = item_potion (encontra potion)
- `5` = warp_point (ponto de teleporte)

**Exemplo:**
```json
"events": [
  [0, 0, 0, 0, 0],
  [0, 0, 0, 0, 0],
  [0, 0, 1, 0, 0],  // Ponto de cura em (2, 2)
  [0, 0, 0, 0, 0],
  [0, 0, 0, 0, 0]
]
```

---

## 📝 Criando Seu Próprio Mapa

### Passo 1: Criar Arquivo JSON

Crie um arquivo em `data/maps/` com o nome do seu mapa, ex: `meu_mapa.json`

### Passo 2: Estrutura Básica

```json
{
  "id": "meu_mapa",
  "name": "Meu Mapa Incrível",
  "width": 20,
  "height": 15,
  "description": "Um mapa personalizado para minha aventura!",
  "layers": {
    "terrain": [ /* matriz 20x15 */ ],
    "collision": [ /* matriz 20x15 */ ],
    "objects": [ /* matriz 20x15 */ ],
    "npcs": [ /* matriz 20x15 */ ],
    "encounters": [ /* matriz 20x15 */ ],
    "events": [ /* matriz 20x15 */ ]
  },
  "spawn_point": {
    "x": 10,
    "y": 7
  }
}
```

### Passo 3: Preencher as Camadas

**Dicas:**
1. Comece com **terrain** - desenhe o mapa visualmente
2. Depois faça **collision** - copie terrain e troque por 0/1
3. Adicione **objects** - só onde quer objetos
4. Coloque **npcs** - posições específicas
5. Defina **encounters** - áreas de grama alta geralmente
6. Por último **events** - eventos especiais raros

### Passo 4: Carregar no Jogo

```python
from data.loader import get_data_loader

loader = get_data_loader()
meu_mapa = loader.create_layered_map("meu_mapa")
```

---

## 🎯 Exemplos Práticos

### Exemplo 1: Mapa Pequeno (10x10)

```json
{
  "id": "teste",
  "name": "Mapa de Teste",
  "width": 10,
  "height": 10,
  "description": "Mapa pequeno para testes",
  "layers": {
    "terrain": [
      [4, 4, 4, 4, 4, 4, 4, 4, 4, 4],
      [4, 1, 1, 1, 1, 1, 1, 1, 1, 4],
      [4, 1, 2, 2, 2, 1, 1, 1, 1, 4],
      [4, 1, 2, 2, 2, 1, 1, 1, 1, 4],
      [4, 1, 1, 1, 1, 1, 1, 1, 1, 4],
      [4, 1, 1, 1, 1, 6, 6, 6, 1, 4],
      [4, 1, 1, 1, 1, 6, 1, 6, 1, 4],
      [4, 1, 1, 1, 1, 6, 1, 6, 1, 4],
      [4, 1, 1, 1, 1, 1, 1, 1, 1, 4],
      [4, 4, 4, 4, 4, 4, 4, 4, 4, 4]
    ],
    "collision": [
      [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
      [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ],
    "objects": [
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    ],
    "npcs": [
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 1, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    ],
    "encounters": [
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 1, 1, 1, 0, 0, 0, 0, 0],
      [0, 0, 1, 1, 1, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    ],
    "events": [
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    ]
  },
  "spawn_point": {
    "x": 5,
    "y": 5
  }
}
```

Este mapa tem:
- Bordas de árvores (4)
- Área de grama alta no canto superior esquerdo (2)
- Caminho no meio direito (6)
- Uma placa (objeto ID 1) em (4, 3)
- Um treinador (NPC ID 1) em (5, 6)
- Encontros em (2-4, 2-3)
- Ponto de cura (evento ID 1) em (1, 8)

---

## 🔧 Personalizando Definições

### Adicionar Novo Tipo de Terreno

Edite `data/map_definitions.json`:

```json
"terrain_types": {
  "10": {
    "id": 10,
    "name": "lava",
    "symbol": "≈",
    "color": [255, 69, 0],
    "walkable": false
  }
}
```

Agora você pode usar `10` na camada terrain!

### Criar Novo Grupo de Encontro

```json
"encounter_groups": {
  "6": {
    "id": 6,
    "name": "boss_area",
    "creatures": [
      {
        "species": "voltmouse",
        "weight": 50,
        "min_level": 15,
        "max_level": 20
      },
      {
        "species": "blazehound",
        "weight": 50,
        "min_level": 18,
        "max_level": 22
      }
    ],
    "encounter_rate": 0.30
  }
}
```

### Criar Novo Tipo de NPC

```json
"npc_types": {
  "6": {
    "id": 6,
    "name": "gym_leader",
    "symbol": "G",
    "color": [255, 215, 0],
    "dialog": "You dare challenge the Gym Leader?!",
    "team": ["tideaura", "vinestrider", "boulderback"],
    "defeated_dialog": "You've earned this badge!"
  }
}
```

---

## 🎮 Como o Sistema Funciona

### Renderização

1. **Renderer** pega a camada `terrain` e desenha cada tile
2. Por cima, desenha `objects` (se houver)
3. Por cima, desenha `npcs` (se houver)
4. Por último, desenha o jogador (`@`)

### Movimento

1. Jogador tenta andar para (x, y)
2. Sistema checa `collision[y][x]`
3. Se for `1`, bloqueia
4. Sistema checa se há objeto em `objects[y][x]`
5. Se objeto tem `walkable: false`, bloqueia
6. Se passou, jogador se move

### Encontros

1. Jogador anda em (x, y)
2. Sistema pega `encounters[y][x]`
3. Se não for `0`, pega o encounter group
4. Rola random() < encounter_rate
5. Se passou, escolhe criatura baseada em weights
6. Gera criatura com nível aleatório entre min/max
7. Inicia batalha!

### Eventos

1. Jogador pisa em (x, y)
2. Sistema pega `events[y][x]`
3. Se não for `0`, executa o evento
4. Exemplo: evento `1` (heal_spot) → cura todas as criaturas

---

## 💡 Dicas de Design

### 1. Bordas Sempre Bloqueadas
```json
// Borda de árvores ao redor do mapa
"terrain": primeira/última linha = [4, 4, 4, ...]
"collision": primeira/última linha = [1, 1, 1, ...]
```

### 2. Grama Alta = Encontros
```json
// Onde tem grama alta (terrain = 2), coloque encounters
"terrain": [..., 2, 2, 2, ...]
"encounters": [..., 1, 1, 1, ...]  // Grupo 1
```

### 3. Caminhos Claros
```json
// Use path (6) para criar rotas claras
"terrain": [..., 6, 6, 6, ...]
"collision": [..., 0, 0, 0, ...]  // Sempre walkable
"encounters": [..., 0, 0, 0, ...]  // Sem encontros
```

### 4. NPCs em Lugares Estratégicos
```json
// Coloque NPCs em posições visíveis
// Não coloque na borda ou muito escondido
// Exemplo: na frente de uma placa, no meio do caminho, etc.
```

### 5. Eventos Raros
```json
// Use eventos com moderação
// Máximo 1-3 eventos por mapa pequeno
// Eventos devem ser recompensa, não punição
```

---

## 📊 Referência Rápida de IDs

### Terrain
```
0=void 1=grass 2=tall_grass 3=water 4=tree
5=rock 6=path 7=sand 8=flower 9=mountain
```

### Collision
```
0=walkable 1=blocked
```

### Objects
```
0=none 1=sign 2=door_closed 3=door_open
4=chest_closed 5=chest_open 6=pokeball 7=potion
```

### NPCs
```
0=none 1=trainer_basic 2=trainer_advanced
3=healer 4=shopkeeper 5=npc_friendly
```

### Encounters
```
0=none 1=route_1_common 2=route_1_rare
3=water 4=forest 5=mountain
```

### Events
```
0=none 1=heal_spot 2=trap 3=item_pokeball
4=item_potion 5=warp_point
```

---

## 🚀 Testando Seu Mapa

Use o script de teste incluído:

```bash
cd /home/sycypher/repos/ascii-monster-trainer
source venv/bin/activate
python test_layered_map.py
```

Ou crie seu próprio teste:

```python
from data.loader import get_data_loader

loader = get_data_loader()
mapa = loader.create_layered_map("meu_mapa")

# Testa walkability
print(mapa.is_walkable(5, 5))

# Testa tile
tile = mapa.get_terrain_tile(5, 5)
print(f"Tile: {tile.symbol} {tile.color}")

# Testa objeto
obj = mapa.get_object_at(3, 3)
if obj:
    print(f"Objeto: {obj['name']}")

# Testa NPC
npc = mapa.get_npc_at(10, 10)
if npc:
    print(f"NPC: {npc['name']}")

# Testa encounter
creature = mapa.get_random_creature_from_encounter(5, 5)
if creature:
    print(f"Criatura: {creature.name} Lv.{creature.stats.level}")
```

---

## ✅ Checklist de Criação de Mapa

- [ ] Definir tamanho (width, height)
- [ ] Desenhar camada terrain (terreno base)
- [ ] Configurar camada collision (onde pode andar)
- [ ] Adicionar objetos na camada objects
- [ ] Posicionar NPCs na camada npcs
- [ ] Definir áreas de encontro na camada encounters
- [ ] Adicionar eventos especiais na camada events
- [ ] Definir spawn_point (onde jogador começa)
- [ ] Testar o mapa com script de teste
- [ ] Jogar e verificar se está tudo correto

---

## 📚 Arquivos de Referência

- `data/map_definitions.json` - Todas as definições
- `data/maps/route1.json` - Exemplo completo de mapa
- `src/world/map.py` - Classe LayeredMap
- `src/data/loader.py` - Carregamento de mapas
- `test_layered_map.py` - Script de teste

---

**Divirta-se criando mapas incríveis!** 🎮✨
