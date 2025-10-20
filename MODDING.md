# 🎨 Guia de Modding - ASCII Monster Trainer

Este guia ensina como customizar e modificar o jogo editando arquivos JSON.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Adicionando Criaturas](#adicionando-criaturas)
- [Criando Movimentos](#criando-movimentos)
- [Desenhando Arte ASCII](#desenhando-arte-ascii)
- [Criando Mapas](#criando-mapas)
- [Modificando Tiles](#modificando-tiles)
- [Adicionando NPCs](#adicionando-npcs)
- [Validação e Testes](#validação-e-testes)

---

## Visão Geral

Todo o conteúdo do jogo está em arquivos JSON no diretório `data/`:

```
data/
├── creatures.json    # Todas as criaturas do jogo
├── moves.json        # Todos os movimentos/ataques
├── tiles.json        # Tipos de terreno
├── maps.json         # Metadados de mapas
├── npcs.json         # NPCs e treinadores
└── maps/            # Arquivos .txt com layouts de mapas
    └── dungeon1.txt
```

**Hot Reload**: As mudanças nos JSONs são carregadas automaticamente quando o jogo inicia!

---

## Adicionando Criaturas

### 1. Abra `data/creatures.json`

### 2. Adicione sua criatura seguindo este template:

```json
{
  "minha_criatura": {
    "name": "Nome da Criatura",
    "symbol": "x",
    "color": [255, 100, 50],
    "element_type": "Fire",
    "base_stats": {
      "hp": 35,
      "attack": 15,
      "defense": 12,
      "speed": 14,
      "special_attack": 16,
      "special_defense": 13
    },
    "evolution_level": 18,
    "evolves_into": "evolucao",
    "description": "Descrição da sua criatura.",
    "ascii_art": [
      "  /\\_/\\  ",
      " ( o.o) ",
      "  > ^ <  ",
      " /|   |\\ "
    ],
    "default_moves": ["tackle", "ember"]
  }
}
```

### 3. Campos Explicados:

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `name` | String | Nome exibido no jogo |
| `symbol` | String | Símbolo no mapa (1 caractere) |
| `color` | Array [R, G, B] | Cor RGB (0-255 para cada) |
| `element_type` | String | "Fire", "Water", "Grass", "Electric", "Rock", "Psychic", "Dark", "Normal" |
| `base_stats` | Object | Stats base (veja abaixo) |
| `evolution_level` | Number/null | Nível para evoluir (null se não evolui) |
| `evolves_into` | String/null | ID da evolução |
| `description` | String | Descrição da criatura |
| `ascii_art` | Array de Strings | Arte ASCII (4-6 linhas) |
| `default_moves` | Array de Strings | Movimentos iniciais |

### 4. Balanceando Stats:

**Criaturas Básicas** (Lv. 5):
- HP: 30-40
- Attack/Defense: 10-15
- Speed: 8-15
- Special: 10-16

**Evoluções** (Lv. 16+):
- HP: 50-70
- Attack/Defense: 18-25
- Speed: 14-25
- Special: 18-26

**Fórmula**: Stats finais = base_stats + (level - 1) * multiplicador
- HP: +5 por nível
- ATK/DEF/SP.ATK/SP.DEF: +2 por nível
- SPD: +1 por nível

---

## Criando Movimentos

### 1. Abra `data/moves.json`

### 2. Adicione seu movimento:

```json
{
  "meu_ataque": {
    "name": "Nome do Ataque",
    "element_type": "Fire",
    "power": 60,
    "accuracy": 90,
    "is_physical": true,
    "description": "Descrição do ataque."
  }
}
```

### 3. Campos:

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `name` | String | Nome exibido |
| `element_type` | String | Tipo do ataque |
| `power` | Number | Poder base (20-120) |
| `accuracy` | Number | Precisão (0-100, 100 = sempre acerta) |
| `is_physical` | Boolean | true = físico (usa ATK/DEF), false = especial (usa SP.ATK/SP.DEF) |
| `description` | String | Descrição |

### 4. Balanceamento de Poder:

- **Fraco**: 30-40 (movimentos iniciais)
- **Médio**: 50-70 (movimentos intermediários)
- **Forte**: 75-100 (movimentos evoluídos)
- **Muito Forte**: 100+ (movimentos raros/lendários)

### 5. Efetividade de Tipos:

- Fire → Grass (2x)
- Water → Fire (2x)
- Grass → Water (2x)
- Electric → Water (2x)
- Rock → Fire (2x)
- Psychic → Dark (0.5x)
- Dark → Psychic (2x)

---

## Desenhando Arte ASCII

### Dicas para Arte ASCII de Criaturas:

1. **Tamanho**: 4-6 linhas de altura, 9-12 caracteres de largura
2. **Centralização**: Use espaços para centralizar
3. **Consistência**: Todas as linhas devem ter o mesmo comprimento (preencha com espaços)

### Exemplo Passo a Passo:

```
Criatura: Rato elétrico

Linha 1: "   (\\_/)   "  (orelhas)
Linha 2: "  (o,o)   "  (olhos)
Linha 3: "  (\")(\")~⚡"  (patas + raio)
Linha 4: "   ~~~    "  (eletricidade)
```

### Caracteres Úteis:

```
Olhos: o O . ^ - ~ ≈
Corpo: ( ) { } [ ] < >
Bordas: / \\ | _
Decoração: ~ * ● ◆ ♦ ▲ ▼
Efeitos: λ (fogo) ~ (água) ⚡ (elétrico) ♣ (grama)
Unicode: ≈ → ← ↑ ↓ ║ ═ ╔ ╗ ╚ ╝
```

### Templates Prontos:

**Animal Quadrúpede**:
```
  /\\_/\\
 ( o.o)
  ) ~ (
 /|   |\\
```

**Criatura Aquática**:
```
   .---.
  ( o.o)
  \\~~~~/
 ~~|  |~~
```

**Criatura Voadora**:
```
  \\  |  /
 --( o.o)--
  /  |  \\
   ~~|~~
```

---

## Criando Mapas

### Método 1: Geração Procedural

Em `data/maps.json`:

```json
{
  "meu_mapa": {
    "name": "Nome do Mapa",
    "description": "Descrição",
    "layout_file": null,
    "procedural": true,
    "width": 60,
    "height": 40,
    "encounters": {
      "enabled": true,
      "creatures": ["sparkrat", "flamepup"],
      "min_level": 3,
      "max_level": 7
    },
    "npcs": []
  }
}
```

### Método 2: Mapa Customizado

1. Em `data/maps.json`:

```json
{
  "meu_mapa": {
    "name": "Minha Dungeon",
    "layout_file": "minha_dungeon.txt",
    "procedural": false,
    "encounters": {
      "enabled": true,
      "creatures": ["stonebug"],
      "min_level": 5,
      "max_level": 10
    }
  }
}
```

2. Crie `data/maps/minha_dungeon.txt`:

```
███████████████████
█·············H···█
█·███·███·███·███·█
█·················█
███████████████████
```

### Símbolos de Tiles:

| Símbolo | Tile | Caminhável? | Encontros? |
|---------|------|-------------|------------|
| `.` | Grama | Sim | Baixo (5%) |
| `,` | Grama Alta | Sim | Alto (15%) |
| `~` | Água | Não | Não |
| `♣` | Árvore | Não | Não |
| `▲` | Pedra | Não | Não |
| `=` | Estrada | Sim | Não |
| `·` | Chão | Sim | Não |
| `█` | Parede | Não | Não |
| `+` | Porta | Sim | Não |
| `H` | Centro de Cura | Sim | Não |

---

## Modificando Tiles

Edite `data/tiles.json` para mudar cores, símbolos ou comportamento:

```json
{
  "lava": {
    "symbol": "≈",
    "name": "Lava",
    "color": [255, 50, 0],
    "walkable": false,
    "encounter_rate": 0.0
  }
}
```

Depois, use em mapas e adicione ao `SYMBOL_TO_TILE` em `src/world/tiles.py`.

---

## Adicionando NPCs

Em `data/npcs.json`:

```json
{
  "trainer_bob": {
    "name": "Trainer Bob",
    "symbol": "T",
    "color": [100, 100, 255],
    "dialog_before_battle": "Vamos batalhar!",
    "dialog_after_battle": "Você é forte!",
    "party": [
      {
        "species": "sparkrat",
        "level": 10,
        "nickname": "Sparky"
      },
      {
        "species": "flamepup",
        "level": 12,
        "nickname": null
      }
    ],
    "position": {
      "map": "starter_map",
      "x": 25,
      "y": 15
    },
    "defeated": false
  }
}
```

**Nota**: Sistema de NPCs está preparado mas não totalmente implementado no código atual.

---

## Validação e Testes

### 1. Verifique a Sintaxe JSON

Use um validador online ou:
```bash
python -m json.tool data/creatures.json
```

### 2. Teste no Jogo

```bash
./run.sh
```

Se houver erros, o jogo mostrará mensagens no console.

### 3. Checklist de Criatura:

- [ ] Nome único em lowercase
- [ ] Símbolo de 1 caractere
- [ ] Cor RGB válida (0-255)
- [ ] Tipo elemental existe
- [ ] Stats balanceados
- [ ] Arte ASCII tem 4-6 linhas
- [ ] Todas as linhas de arte têm mesmo tamanho
- [ ] Movimentos padrão existem em moves.json
- [ ] Se evolui, `evolves_into` existe no JSON

### 4. Checklist de Movimento:

- [ ] Nome único
- [ ] Tipo existe
- [ ] Power entre 20-120
- [ ] Accuracy entre 0-100
- [ ] Descrição clara

---

## 🎯 Exemplos Práticos

### Exemplo 1: Criatura de Gelo

```json
{
  "frostkit": {
    "name": "Frostkit",
    "symbol": "f",
    "color": [100, 200, 255],
    "element_type": "Water",
    "base_stats": {
      "hp": 32,
      "attack": 11,
      "defense": 15,
      "speed": 10,
      "special_attack": 16,
      "special_defense": 14
    },
    "evolution_level": 16,
    "evolves_into": "glaceon",
    "description": "Um filhote coberto de gelo.",
    "ascii_art": [
      "  /\\_/\\   ",
      " (*.*) * ",
      "  > ❄ <  ",
      " /|   |\\ "
    ],
    "default_moves": ["tackle", "water_gun"]
  }
}
```

### Exemplo 2: Movimento de Gelo

```json
{
  "ice_shard": {
    "name": "Ice Shard",
    "element_type": "Water",
    "power": 55,
    "accuracy": 95,
    "is_physical": false,
    "description": "Lança fragmentos de gelo afiados."
  }
}
```

---

## 🔧 Troubleshooting

### Erro: "Criatura não encontrada"
- Verifique o ID em lowercase
- Certifique-se que está em `data/creatures.json`

### Erro: "Movimento não encontrado"
- Movimento deve existir em `data/moves.json`
- IDs devem estar em lowercase

### Arte ASCII não aparece
- Todas as linhas devem ter comprimento igual
- Use espaços para preencher

### Criatura não evolui
- Verifique `evolution_level`
- Certifique-se que `evolves_into` existe

---

## 📚 Recursos Adicionais

- **ASCII Art Generator**: https://www.asciiart.eu/
- **Color Picker RGB**: https://www.google.com/search?q=color+picker
- **JSON Validator**: https://jsonlint.com/

---

## 💡 Dicas Avançadas

### 1. Balanceamento

Use esta fórmula para stats totais:
- Básico: 100-120 total
- Evoluído: 180-220 total

### 2. Linhas Evolutivas

Crie famílias de 2-3 criaturas:
```
Básico (Lv. 1-15) → Intermediário (Lv. 16-30) → Final (Lv. 30+)
```

### 3. Movimentos Progressivos

Criaturas devem aprender movimentos melhores ao evoluir:
```
Básico: ["tackle", "ember"]
Evoluído: ["tackle", "ember", "flame_burst"]
```

### 4. Temas e Coesão

Mantenha coerência visual e temática:
- Fire: Vermelho/laranja, símbolos λ
- Water: Azul, símbolos ~≈
- Grass: Verde, símbolos \|/
- Electric: Amarelo, símbolos ⚡

---

## 🎉 Compartilhe Suas Criações!

Crie mods e compartilhe com a comunidade!

**Formato de Mod**:
1. Copie seus JSONs modificados
2. Crie um arquivo README descrevendo as mudanças
3. Compartilhe em uma pasta ou repositório

**Boas Práticas**:
- Documente suas criações
- Teste extensivamente
- Mantenha compatibilidade com o jogo base
- Seja criativo!

---

Divirta-se criando! 🎮✨
