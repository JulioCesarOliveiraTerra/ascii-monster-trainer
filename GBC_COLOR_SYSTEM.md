# 🎨 Sistema de Cores GBC (Game Boy Color)

## Visão Geral

O jogo usa um sistema de **mapa de cores** inspirado no Game Boy Color, onde cada caractere da arte ASCII pode ter sua própria cor definida por um código.

### Como Funciona

1. **`ascii_art`**: Array de strings com os caracteres
2. **`color_map`**: Array de strings com códigos de cor (mesma dimensão)
3. **Renderização**: Cada caractere é renderizado com a cor correspondente

## 📝 Exemplo Básico

```json
{
  "ascii_art": [
    "  /\\_/\\  ",
    " ( o.o) ",
    "  > ^ <  "
  ],
  "color_map": [
    "  RRRRR  ",
    " R 020 R ",
    "  R R R  "
  ]
}
```

**Resultado**: Corpo vermelho (R) com olhos pretos (0) e highlights brancos (2)

---

## 🎨 Códigos de Cores Disponíveis

### Cinza (4 tons)
| Código | Nome | RGB | Uso |
|--------|------|-----|-----|
| `0` | Preto | (15, 15, 15) | Olhos, sombras profundas |
| `1` | Cinza Escuro | (85, 85, 85) | Sombras, detalhes escuros |
| `2` | Cinza Claro | (170, 170, 170) | Highlights, brilhos |
| `3` | Branco | (255, 255, 255) | Brilhos máximos |

### Vermelhos/Laranjas (Fire) 🔥
| Código | Nome | RGB | Uso |
|--------|------|-----|-----|
| `r` | Vermelho Escuro | (136, 0, 0) | Sombras de fogo |
| `R` | Vermelho | (255, 68, 68) | Corpo principal |
| `o` | Laranja | (255, 136, 68) | Transições |
| `O` | Laranja Claro | (255, 187, 136) | Highlights quentes |

### Azuis (Water) 💧
| Código | Nome | RGB | Uso |
|--------|------|-----|-----|
| `b` | Azul Escuro | (0, 68, 136) | Água profunda |
| `B` | Azul | (68, 136, 255) | Corpo principal |
| `c` | Ciano | (68, 255, 255) | Efeitos aquáticos |
| `C` | Ciano Claro | (187, 255, 255) | Brilhos de água |

### Verdes (Grass) 🌿
| Código | Nome | RGB | Uso |
|--------|------|-----|-----|
| `g` | Verde Escuro | (0, 119, 34) | Folhas escuras |
| `G` | Verde | (68, 204, 68) | Corpo principal |
| `l` | Lima | (187, 255, 68) | Verde-amarelado |
| `L` | Verde Claro | (136, 255, 136) | Highlights |

### Amarelos (Electric) ⚡
| Código | Nome | RGB | Uso |
|--------|------|-----|-----|
| `y` | Amarelo Escuro | (204, 136, 0) | Amarelo dourado |
| `Y` | Amarelo | (255, 238, 68) | Corpo principal |
| `d` | Dourado | (255, 204, 68) | Detalhes metálicos |

### Roxos/Rosas (Psychic) 🔮
| Código | Nome | RGB | Uso |
|--------|------|-----|-----|
| `p` | Roxo Escuro | (119, 34, 136) | Sombras místicas |
| `P` | Roxo | (187, 68, 255) | Corpo principal |
| `k` | Rosa | (255, 136, 187) | Toques suaves |
| `K` | Rosa Claro | (255, 187, 221) | Highlights |

### Marrons (Rock) 🪨
| Código | Nome | RGB | Uso |
|--------|------|-----|-----|
| `n` | Marrom Escuro | (102, 68, 34) | Sombras rochosas |
| `N` | Marrom | (170, 119, 68) | Corpo principal |
| `t` | Bege | (238, 221, 187) | Highlights |

### Especiais
| Código | Nome | Efeito |
|--------|------|--------|
| `.` ou ` ` | Transparente | Usa cor padrão da criatura |

---

## 📐 Guia de Uso

### 1. Tamanhos Devem Coincidir

```json
// CORRETO ✓
"ascii_art": [
  "  /\\_/\\  "
],
"color_map": [
  "  RRRRR  "
]

// ERRADO ✗
"ascii_art": [
  "  /\\_/\\  "
],
"color_map": [
  "  RR"  // Muito curto!
]
```

### 2. Um Código por Caractere

```
Arte:       ( o . o )
Color Map:  R 0 2 0 R
            │ │ │ │ │
            │ │ │ │ └─ Parêntese vermelho
            │ │ │ └─── Olho preto
            │ │ └───── Ponto branco (highlight)
            │ └─────── Olho preto
            └───────── Parêntese vermelho
```

### 3. Espaços São Ignorados

```
Arte:       "   /\\   "
Color Map:  "   RR   "
```
Os espaços não são renderizados, apenas os caracteres visíveis.

---

## 🎯 Exemplos Completos

### Criatura Elétrica (Sparkrat)

```json
{
  "ascii_art": [
    "   (\\__/)  ",
    "  (o . o)  ",
    "  (\") (\")~",
    "    ~~~    "
  ],
  "color_map": [
    "   yYYYy   ",
    "  y00200y  ",
    "  yyyyyy Y ",
    "    YYY    "
  ]
}
```

**Explicação**:
- Corpo: Amarelo escuro (`y`) e brilhante (`Y`)
- Olhos: Preto (`0`)
- Nariz: Cinza claro (`2`) - destaque
- Raio: Amarelo brilhante (`Y`)

### Criatura de Fogo (Flamepup)

```json
{
  "ascii_art": [
    "  /\\_/\\    ",
    " ( ^.^ )   ",
    "  ) ~ (    ",
    " /|~o~|\\   "
  ],
  "color_map": [
    "  oOoOo    ",
    " o 020 o   ",
    "  o o o    ",
    " oo RRRoo  "
  ]
}
```

**Explicação**:
- Corpo: Gradiente laranja (`o` → `O`)
- Olhos/boca: Preto (`0`) com highlights brancos (`2`)
- Chamas: Vermelho (`R`) para fogo intenso

### Criatura Aquática (Aquatick)

```json
{
  "ascii_art": [
    "   .---.   ",
    "  ( o.o )  ",
    "  \\~~~~~/  ",
    " ~~|  |~~  "
  ],
  "color_map": [
    "   bBBBb   ",
    "  b 020 b  ",
    "  bCCCCCb  ",
    " CC B  BCC "
  ]
}
```

**Explicação**:
- Corpo: Azul (`B`) com sombras azul escuro (`b`)
- Tentáculos/água: Ciano (`C`) para efeito aquático
- Olhos: Preto (`0`)

---

## 💡 Dicas de Design

### 1. Use Degradês

Crie profundidade com tons:
```
Escuro → Médio → Claro
  r   →   R   →   O    (Fire)
  b   →   B   →   C    (Water)
  g   →   G   →   L    (Grass)
```

### 2. Olhos Sempre se Destacam

```
Fundo claro: use `0` (preto)
Fundo escuro: use `3` (branco) ou `2` (cinza claro)
```

### 3. Highlights para Profundidade

Adicione brilhos nos pontos altos:
```
  /\\_/\\         RRRRR
 ( o.o )   →   R 020 R
  >   <         R R R R
```

### 4. Sombras para Volume

Use tons escuros nas partes inferiores:
```
Topo:   Y (amarelo brilhante)
Meio:   y (amarelo escuro)
Base:   y (amarelo escuro)
```

### 5. Paleta por Tipo

**Fire**: `r R o O` (vermelho-laranja)
**Water**: `b B c C` (azul-ciano)
**Grass**: `g G l L n` (verde com marrom)
**Electric**: `y Y d` (amarelo-dourado)
**Rock**: `n N t 1 2` (marrom-cinza)
**Psychic**: `p P k K` (roxo-rosa)

---

## 🔧 Template Vazio

Use este template para criar suas criaturas:

```json
{
  "minha_criatura": {
    "name": "MinhaCriatura",
    "symbol": "x",
    "color": [255, 100, 100],
    "element_type": "Fire",
    "base_stats": { ... },
    "ascii_art": [
      "          ",
      "          ",
      "          ",
      "          "
    ],
    "color_map": [
      "          ",
      "          ",
      "          ",
      "          "
    ],
    "default_moves": ["tackle"]
  }
}
```

**Passo a passo**:
1. Desenhe a arte ASCII em `ascii_art`
2. Para cada linha, crie uma linha correspondente em `color_map`
3. Use códigos de cor para cada caractere
4. Use `.` ou espaço onde não quiser cor específica

---

## 🎨 Ferramentas Úteis

### Visualizador de Código

```python
# Teste suas cores
from ui.gbc_palette import get_color_from_code

print(get_color_from_code('R'))  # (255, 68, 68)
print(get_color_from_code('Y'))  # (255, 238, 68)
```

### Referência Rápida de Cores

```
Tons Quentes:  r R o O (fogo)
Tons Frios:    b B c C (água)
Naturais:      g G n N (grama/terra)
Metálicos:     y Y d 1 2 (ouro/prata)
Místicos:      p P k K (mágico)
```

---

## ⚠️ Erros Comuns

### 1. Tamanhos Diferentes
```
❌ ERRADO:
"ascii_art": ["  /\\_/\\  "],
"color_map": ["  RR"]  // Muito curto!

✓ CORRETO:
"ascii_art": ["  /\\_/\\  "],
"color_map": ["  RRRRR  "]
```

### 2. Código Inválido
```
❌ ERRADO:
"color_map": ["  XXX  "]  // X não existe!

✓ CORRETO:
"color_map": ["  RRR  "]  // R = vermelho
```

### 3. Esquecer Espaços
```
❌ ERRADO:
"ascii_art": ["  /\\_/\\  "],
"color_map": ["RRRRR"]  // Faltam espaços iniciais!

✓ CORRETO:
"ascii_art": ["  /\\_/\\  "],
"color_map": ["  RRRRR  "]
```

---

## 🚀 Resultado Final

Com este sistema, você pode criar criaturas com:
- ✅ Até 40+ cores diferentes
- ✅ Degradês e sombras
- ✅ Detalhes pixel-perfect
- ✅ Estética retrô GBC autêntica

**Exemplo Real no Jogo:**

```
        SELVAGEM: Sparkrat Lv.5

           (\_/)      <- Amarelo escuro
          (o . o)     <- Olhos pretos, nariz branco
          (") (")~    <- Raio amarelo brilhante
            ~~~       <- Eletricidade

        HP: ████████░░ 80/100
```

Divirta-se criando! 🎮✨
