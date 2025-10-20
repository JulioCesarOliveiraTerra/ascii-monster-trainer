# 🧠 Sistema de Inteligência Artificial para Batalhas

**Versão**: 1.0.0
**Data**: 2025-10-18
**Status**: ✅ Completo e Testado

---

## 📋 Sumário

1. [Visão Geral](#visão-geral)
2. [Como Funciona](#como-funciona)
3. [Estratégias Predefinidas](#estratégias-predefinidas)
4. [Sistema de Pesos](#sistema-de-pesos)
5. [Comportamentos Especiais](#comportamentos-especiais)
6. [Configuração JSON](#configuração-json)
7. [Exemplos Práticos](#exemplos-práticos)
8. [Criando Estratégias Customizadas](#criando-estratégias-customizadas)
9. [Integração com Criaturas e NPCs](#integração-com-criaturas-e-npcs)
10. [Guia para Modders](#guia-para-modders)

---

## 🎯 Visão Geral

O **Sistema de IA para Batalhas** substitui a escolha aleatória de movimentos por um sistema inteligente e configurável que permite:

✅ **Decisões Estratégicas**: IA calcula um score para cada movimento baseado em múltiplos fatores
✅ **Variedade de Oponentes**: 8 estratégias predefinidas + estratégias customizadas ilimitadas
✅ **100% JSON**: Todas as configurações são via JSON, sem necessidade de código
✅ **Adaptabilidade**: IA pode mudar comportamento baseado em HP, tipo de oponente, etc.
✅ **Balanceado**: Sistema de pesos permite criar desde IA aleatória até IA muito estratégica

### O Que Mudou?

**ANTES (sistema antigo):**
```python
# Escolha aleatória
move_name = random.choice(self.wild_creature.moves)
```

**DEPOIS (novo sistema):**
```python
# Escolha estratégica baseada em IA
ai = get_ai_for_creature(self.wild_creature)
move_name = ai.choose_move(
    attacker_stats, defender_stats, available_moves,
    attacker_element, defender_element
)
```

---

## ⚙️ Como Funciona

### Fluxo de Decisão da IA

```
1. Batalha solicita movimento ao oponente
   ↓
2. Sistema carrega estratégia da criatura (ai_strategy no JSON)
   ↓
3. Para cada movimento disponível:
   a. Calcula score baseado em 5 fatores ponderados:
      - Power (força do movimento)
      - Effectiveness (efetividade de tipo)
      - HP Threshold (situação de HP)
      - Accuracy (precisão do movimento)
      - Same Type (STAB - bônus de mesmo tipo)
   ↓
4. Aplica comportamento especial se houver
   (random, always_strongest, adaptive, etc.)
   ↓
5. Escolhe movimento com maior score
   (com 10% de chance de escolher 2º melhor para imprevisibilidade)
   ↓
6. Retorna movimento escolhido
```

### Cálculo de Score

Cada movimento recebe um score calculado assim:

```python
score = (power_normalized * weight_power) +
        (effectiveness_normalized * weight_effectiveness) +
        (hp_situation * weight_hp_threshold) +
        (accuracy_normalized * weight_accuracy) +
        (stab_bonus * weight_same_type)
```

**Exemplo Prático:**

Movimento: **Thunder Shock** (Electric, Power=40, Accuracy=100)
Atacante: Sparkrat (Electric)
Defensor: Aquatick (Water)
Estratégia: **Smart** (prioriza effectiveness)

```
Cálculo:
- Power: 40/100 = 0.4 → 0.4 * 1.0 = 0.4
- Effectiveness: 2x (super efetivo) → 1.0 * 2.0 = 2.0
- HP: Situação normal → 0.5 * 0.5 = 0.25
- Accuracy: 100/100 = 1.0 → 1.0 * 0.8 = 0.8
- Same Type: Sim (Electric) → 1.0 * 1.0 = 1.0

Score Final = 0.4 + 2.0 + 0.25 + 0.8 + 1.0 = 4.45
```

---

## 🎮 Estratégias Predefinidas

### 1. **Random** (Aleatória)
**Uso**: Criaturas fracas, encontros iniciais
**Comportamento**: Ignora todos os pesos, escolhe movimento aleatoriamente

```json
{
  "weights": {
    "power": 0.0,
    "effectiveness": 0.0,
    "hp_threshold": 0.0,
    "accuracy": 0.0,
    "same_type": 0.0
  },
  "behavior": "random"
}
```

**Quando Usar**: Criaturas de nível baixo, NPCs fracos, debugging

---

### 2. **Aggressive** (Agressiva)
**Uso**: Criaturas ofensivas, boss fights
**Comportamento**: Prioriza poder absoluto, ignora defesa

```json
{
  "weights": {
    "power": 2.0,        // FOCO MÁXIMO
    "effectiveness": 0.5,
    "hp_threshold": 0.0, // Ignora HP próprio
    "accuracy": 0.3,
    "same_type": 0.2
  },
  "behavior": "max_damage"
}
```

**Características**:
- Sempre busca causar máximo dano
- Não se importa com HP baixo
- Pode usar movimentos arriscados
- Ideal para criaturas com alto Attack

**Exemplos**: Blazehound, Boulderback (evoluções finais)

---

### 3. **Defensive** (Defensiva)
**Uso**: Tanques, criaturas com alta defesa
**Comportamento**: Conservadora, prioriza movimentos seguros

```json
{
  "weights": {
    "power": 0.5,
    "effectiveness": 0.3,
    "hp_threshold": 1.5,  // MUITO IMPORTANTE
    "accuracy": 1.0,      // Evita errar
    "same_type": 0.5
  },
  "behavior": "conservative"
}
```

**Características**:
- Com HP < 25%, só usa movimentos 100% acurácia
- Prioriza sobrevivência sobre dano
- Evita riscos desnecessários
- Ideal para criaturas com alta defesa/HP

**Exemplos**: Stonebug, Aquatick (tanques)

---

### 4. **Smart** (Inteligente)
**Uso**: IA competente, NPCs intermediários
**Comportamento**: Considera efetividade de tipos e situação

```json
{
  "weights": {
    "power": 1.0,
    "effectiveness": 2.0,  // PRIORIZA SUPER EFETIVO
    "hp_threshold": 0.5,
    "accuracy": 0.8,
    "same_type": 1.0
  },
  "behavior": "strategic"
}
```

**Características**:
- Foca em explorar fraquezas de tipo
- Balanceia dano e segurança
- Estratégia versátil
- Ideal para a maioria das situações

**Exemplos**: Sparkrat, Vinestrider, trainer_advanced

---

### 5. **Balanced** (Equilibrada)
**Uso**: IA padrão, NPCs iniciantes
**Comportamento**: Considera todos os fatores igualmente

```json
{
  "weights": {
    "power": 1.0,
    "effectiveness": 1.0,
    "hp_threshold": 1.0,
    "accuracy": 1.0,
    "same_type": 1.0
  },
  "behavior": "balanced"
}
```

**Características**:
- Sem vieses específicos
- Boa escolha geral
- Previsível mas competente
- Ideal para trainer_basic

**Exemplos**: Flamepup, Leafwig, trainer_basic

---

### 6. **High Power** (Poder Máximo)
**Uso**: Criaturas brutas, boss finais
**Comportamento**: SEMPRE usa o movimento mais forte disponível

```json
{
  "weights": {
    "power": 3.0,  // EXTREMO
    "effectiveness": 0.2,
    "hp_threshold": 0.0,
    "accuracy": 0.1,
    "same_type": 0.0
  },
  "behavior": "always_strongest"
}
```

**Características**:
- Ignora efetividade de tipo
- Ignora acurácia (pode errar muito)
- Comportamento especial: pega movimento com maior power
- Muito arriscado mas intimidador

**Exemplos**: Boulderback (tanque ofensivo)

---

### 7. **Type Specialist** (Especialista de Tipo)
**Uso**: Criaturas focadas em seu elemento
**Comportamento**: Prioriza movimentos do próprio tipo (STAB)

```json
{
  "weights": {
    "power": 0.8,
    "effectiveness": 1.2,
    "hp_threshold": 0.3,
    "accuracy": 0.5,
    "same_type": 2.5  // FOCO MÁXIMO EM STAB
  },
  "behavior": "type_focused"
}
```

**Características**:
- Explora bônus STAB (1.5x damage)
- Só usa outros tipos se necessário
- Identidade de tipo forte
- Ideal para evoluções

**Exemplos**: Voltmouse (Electric specialist)

---

### 8. **Adaptive** (Adaptativa)
**Uso**: IA avançada, boss estratégicos
**Comportamento**: Muda estratégia baseado em HP

```json
{
  "weights": {
    "power": 1.0,
    "effectiveness": 1.0,
    "hp_threshold": 2.0,  // MUITO IMPORTANTE
    "accuracy": 0.8,
    "same_type": 0.7
  },
  "behavior": "hp_dependent"
}
```

**Características**:
- **HP > 70%**: Comportamento agressivo (prioriza poder)
- **HP 30-70%**: Comportamento balanceado
- **HP < 30%**: Comportamento defensivo (só movimentos 90%+ acurácia)
- Se oponente HP < 20%: Prioriza finalizar (alto poder)

**Exemplos**: Tideaura (evolução estratégica)

---

## 📊 Sistema de Pesos

Cada fator tem um peso que determina sua importância na decisão.

### Fator 1: **Power** (Poder do Movimento)
**Range**: 0.0 - 3.0
**Normalização**: `move.power / 100.0` (0.0 - 1.0)

```python
# Exemplo: Thunder Shock (power=40)
power_score = 40 / 100.0 = 0.4
final = 0.4 * weight_power
```

**Quando Aumentar**:
- Criaturas ofensivas (high Attack)
- Boss fights
- Estratégias agressivas

**Quando Diminuir**:
- Criaturas defensivas
- NPCs iniciantes
- Estratégias conservadoras

---

### Fator 2: **Effectiveness** (Efetividade de Tipo)
**Range**: 0.0 - 3.0
**Normalização**:
- Super efetivo (2x) → 1.0
- Normal (1x) → 0.5
- Não muito efetivo (0.5x) → 0.0

```python
# Exemplo: Electric vs Water
effectiveness = ElementType.get_effectiveness("Electric", "Water")  # 2.0
effectiveness_score = 1.0  # Super efetivo
final = 1.0 * weight_effectiveness
```

**Quando Aumentar**:
- IA estratégica
- Treinadores avançados
- Criaturas versáteis

**Quando Diminuir**:
- IA aleatória/simples
- Criaturas especializadas (já sabem o que fazer)

---

### Fator 3: **HP Threshold** (Limiar de HP)
**Range**: 0.0 - 3.0
**Comportamento Complexo**:

```python
attacker_hp_percent = attacker.hp / attacker.max_hp
defender_hp_percent = defender.hp / defender.max_hp

if attacker_hp_percent < 0.3:
    # HP baixo: prioriza segurança (acurácia)
    hp_score = move.accuracy / 100.0
elif defender_hp_percent < 0.3:
    # Oponente fraco: prioriza finalizar (poder)
    hp_score = move.power / 100.0
else:
    # Situação normal
    hp_score = 0.5
```

**Quando Aumentar**:
- Estratégias adaptativas
- IA defensiva
- Criaturas que mudam comportamento

**Quando Diminuir**:
- Estratégias suicidas/agressivas
- IA que ignora consequências

---

### Fator 4: **Accuracy** (Acurácia)
**Range**: 0.0 - 5.0
**Normalização**: `move.accuracy / 100.0` (0.0 - 1.0)

```python
# Exemplo: Thunder Shock (accuracy=100)
accuracy_score = 100 / 100.0 = 1.0
final = 1.0 * weight_accuracy
```

**Quando Aumentar**:
- Estratégias conservadoras
- Criaturas com HP baixo
- NPCs que não podem errar

**Quando Diminuir**:
- Estratégias arriscadas
- Criaturas com alta evasão/luck
- Boss que usam high-risk high-reward

---

### Fator 5: **Same Type** (STAB - Same Type Attack Bonus)
**Range**: 0.0 - 3.0
**Normalização**:
- Movimento = Tipo da criatura → 1.0
- Movimento ≠ Tipo da criatura → 0.0

```python
# Exemplo: Sparkrat (Electric) usando Thunder Shock (Electric)
if move.element_type == attacker.element_type:
    stab_score = 1.0
else:
    stab_score = 0.0
final = stab_score * weight_same_type
```

**Quando Aumentar**:
- Criaturas especializadas
- Type specialists
- Moveset focado em um tipo

**Quando Diminuir**:
- Criaturas versáteis
- Movesets multi-tipo
- Estratégias que priorizam cobertura

---

## 🎭 Comportamentos Especiais

Além dos pesos, estratégias podem ter **behaviors** que modificam drasticamente a lógica de escolha.

### `"random"` - Completamente Aleatório
```python
if behavior == "random":
    return random.choice(available_moves)
```
Ignora todos os pesos, escolha pura aleatória.

---

### `"always_strongest"` - Sempre o Mais Forte
```python
if behavior == "always_strongest":
    return movimento_com_maior_power()
```
Ignora scores, sempre usa o movimento com maior `power`.

---

### `"hp_dependent"` - Adaptativo por HP
```python
if behavior == "hp_dependent":
    if attacker_hp < 30%:
        # Defensivo: só movimentos 90%+ acurácia
        return melhor_movimento_seguro()
    elif defender_hp < 20%:
        # Finalizar: prioriza poder
        return movimento_mais_forte()
    else:
        # Normal: usa scores
        return melhor_score()
```

---

### `"conservative"` - Conservador
```python
if behavior == "conservative":
    if attacker_hp < 25%:
        # Crítico: só movimentos 100% acurácia
        return movimento_perfeito()
    else:
        return melhor_score()
```

---

### Outros Behaviors
- `"max_damage"`: Foco em dano (usado por aggressive)
- `"strategic"`: Usa scores normalmente (usado por smart)
- `"balanced"`: Usa scores normalmente (usado por balanced)
- `"type_focused"`: Usa scores normalmente (usado por type_specialist)

---

## 📝 Configuração JSON

### Para Criaturas (`data/creatures.json`)

```json
{
  "sparkrat": {
    "name": "Sparkrat",
    "element_type": "Electric",
    "default_moves": ["tackle", "thunder_shock"],
    "ai_strategy": {"strategy": "smart"}
  }
}
```

### Para NPCs (`data/map_definitions.json`)

```json
{
  "npc_types": {
    "1": {
      "name": "trainer_advanced",
      "team": ["voltmouse", "aquatick", "leafwig"],
      "ai_strategy": {"strategy": "smart"}
    }
  }
}
```

### Estratégia Customizada

```json
{
  "my_creature": {
    "name": "My Creature",
    "ai_strategy": {
      "custom": {
        "weights": {
          "power": 2.5,
          "effectiveness": 1.5,
          "hp_threshold": 0.0,
          "accuracy": 0.0,
          "same_type": 1.0
        },
        "behavior": "max_damage"
      }
    }
  }
}
```

---

## 💡 Exemplos Práticos

### Exemplo 1: Criatura de Início de Jogo

**Objetivo**: Fácil de derrotar, previsível

```json
{
  "weak_rat": {
    "ai_strategy": {"strategy": "random"}
  }
}
```

---

### Exemplo 2: Boss Agressivo

**Objetivo**: Muito perigoso, alto dano

```json
{
  "fire_boss": {
    "ai_strategy": {"strategy": "aggressive"}
  }
}
```

Comportamento esperado:
- Sempre escolhe movimentos fortes
- Ignora HP baixo (luta até o fim)
- Pode usar movimentos arriscados

---

### Exemplo 3: Tanque Defensivo

**Objetivo**: Difícil de derrotar, jogo longo

```json
{
  "rock_tank": {
    "ai_strategy": {"strategy": "defensive"}
  }
}
```

Comportamento esperado:
- Prioriza sobrevivência
- Com HP < 25%, só usa movimentos 100% acurácia
- Evita riscos

---

### Exemplo 4: Boss Final Estratégico

**Objetivo**: IA avançada, adaptativa

```json
{
  "final_boss": {
    "ai_strategy": {"strategy": "adaptive"}
  }
}
```

Comportamento esperado:
- HP alto: agressivo
- HP médio: balanceado
- HP baixo: defensivo (só movimentos seguros)
- Oponente fraco: finaliza com movimento forte

---

### Exemplo 5: Estratégia Customizada - Glass Cannon

**Objetivo**: Máximo dano, zero defesa

```json
{
  "glass_cannon": {
    "ai_strategy": {
      "custom": {
        "weights": {
          "power": 3.0,
          "effectiveness": 2.0,
          "hp_threshold": 0.0,
          "accuracy": 0.0,
          "same_type": 1.0
        },
        "behavior": "max_damage"
      }
    }
  }
}
```

---

## 🛠️ Criando Estratégias Customizadas

### Passo 1: Defina o Objetivo

Pergunte-se:
- Qual é o papel desta criatura? (tank, attacker, support?)
- Como ela deve se comportar? (agressiva, defensiva, estratégica?)
- Quando ela deve mudar de tática? (HP baixo, oponente fraco?)

---

### Passo 2: Escolha os Pesos

**Regras Gerais**:
- **Pesos altos (2.0-3.0)**: Fator é MUITO importante
- **Pesos médios (0.8-1.5)**: Fator é importante
- **Pesos baixos (0.1-0.7)**: Fator é secundário
- **Peso 0.0**: Ignora completamente

**Template**:
```json
{
  "weights": {
    "power": 1.0,        // Quão importante é o dano?
    "effectiveness": 1.0, // Quão importante é explorar fraquezas?
    "hp_threshold": 1.0,  // Quão importante é a situação de HP?
    "accuracy": 1.0,      // Quão importante é não errar?
    "same_type": 1.0      // Quão importante é usar STAB?
  }
}
```

---

### Passo 3: Escolha o Behavior

- `"random"`: Ignora tudo, aleatório
- `"always_strongest"`: Sempre o mais forte
- `"hp_dependent"`: Muda com HP
- `"conservative"`: Defensivo quando HP baixo
- `"strategic"`: Usa scores normalmente (padrão)
- `"max_damage"`: Foco em dano
- `"balanced"`: Usa scores normalmente
- `"type_focused"`: Usa scores normalmente

---

### Passo 4: Teste e Ajuste

1. Crie a estratégia no JSON
2. Teste em batalha
3. Observe o comportamento
4. Ajuste os pesos conforme necessário

---

### Exemplos de Estratégias Customizadas

#### Tank Extremo
```json
{
  "weights": {
    "power": 0.2,
    "effectiveness": 0.5,
    "hp_threshold": 2.5,
    "accuracy": 1.5,
    "same_type": 0.3
  },
  "behavior": "conservative"
}
```

#### Calculista (Effectiveness Acima de Tudo)
```json
{
  "weights": {
    "power": 0.5,
    "effectiveness": 3.0,
    "hp_threshold": 0.5,
    "accuracy": 1.0,
    "same_type": 1.5
  },
  "behavior": "strategic"
}
```

#### Desesperado (Tudo ou Nada)
```json
{
  "weights": {
    "power": 2.5,
    "effectiveness": 1.5,
    "hp_threshold": 0.0,
    "accuracy": 0.0,
    "same_type": 0.5
  },
  "behavior": "max_damage"
}
```

#### Metódico (Só 100% Acurácia)
```json
{
  "weights": {
    "power": 1.0,
    "effectiveness": 1.0,
    "hp_threshold": 1.0,
    "accuracy": 5.0,
    "same_type": 1.0
  },
  "behavior": "conservative"
}
```

---

## 🔗 Integração com Criaturas e NPCs

### Como o Sistema Carrega a IA

```python
# 1. Criatura é criada
creature = Creature(species_data, level)

# 2. Battle inicia
battle = Battle(player, wild_creature)

# 3. Quando oponente ataca:
def _wild_attack(self):
    ai = get_ai_for_creature(self.wild_creature)
    move_name = ai.choose_move(...)
```

### Onde a IA é Definida

1. **Criaturas Selvagens**: `data/creatures.json` → campo `ai_strategy`
2. **NPCs Treinadores**: `data/map_definitions.json` → `npc_types[X].ai_strategy`
3. **Padrão**: Se não definido, usa `"random"`

### Hierarquia de Carregamento

```
1. Checa criatura.species.ai_strategy
   ↓
2. Se houver "custom": usa estratégia customizada
   ↓
3. Se houver "strategy": usa estratégia predefinida
   ↓
4. Se nada: usa "random" (fallback)
```

---

## 📚 Guia para Modders

### Cenário 1: Criar Uma Nova Criatura com IA

```json
{
  "my_new_creature": {
    "name": "My New Creature",
    "element_type": "Fire",
    "default_moves": ["tackle", "ember", "flame_burst"],
    "ai_strategy": {"strategy": "aggressive"}
  }
}
```

---

### Cenário 2: Criar Um NPC Treinador com Estratégia Específica

```json
{
  "npc_types": {
    "10": {
      "id": 10,
      "name": "elite_trainer",
      "symbol": "E",
      "color": [255, 0, 0],
      "dialog": "Prepare-se!",
      "team": ["voltmouse", "blazehound", "tideaura"],
      "ai_strategy": {"strategy": "adaptive"}
    }
  }
}
```

---

### Cenário 3: Boss com Estratégia Customizada Única

```json
{
  "gym_leader_fire": {
    "name": "Fire Gym Leader",
    "team": ["blazehound", "flamepup"],
    "ai_strategy": {
      "custom": {
        "weights": {
          "power": 2.0,
          "effectiveness": 1.5,
          "hp_threshold": 1.0,
          "accuracy": 0.5,
          "same_type": 2.0
        },
        "behavior": "type_focused"
      }
    }
  }
}
```

---

### Cenário 4: Alterar Estratégia de Criatura Existente

```json
{
  "sparkrat": {
    // ... outros campos ...
    "ai_strategy": {"strategy": "smart"}  // Era "random", agora é "smart"
  }
}
```

---

### Cenário 5: Testar Nova Estratégia

1. Edite `data/ai_strategies.json` (opcional, para referência)
2. Adicione `ai_strategy` customizada na criatura
3. Inicie o jogo e force um encontro
4. Observe o comportamento em batalha
5. Ajuste pesos conforme necessário

---

## 🧪 Debugging e Testes

### Verificar Qual Estratégia Uma Criatura Usa

```python
from combat.ai import get_ai_for_creature

ai = get_ai_for_creature(my_creature)
print(ai.strategy_name)  # Ex: "smart"
print(ai.strategy)       # Dicionário completo
```

### Testar Score de Um Movimento

```python
ai = BattleAI("smart")
score = ai._calculate_move_score(
    "thunder_shock",
    attacker_stats,
    defender_stats,
    "Electric",
    "Water"
)
print(f"Score: {score}")
```

### Ver Todos os Scores em Batalha

Adicione em `src/combat/ai.py` (linha ~156):

```python
# DEBUG: imprime scores
for move_name, score in move_scores.items():
    print(f"{move_name}: {score:.2f}")
```

---

## 📖 Referência Rápida

### Estratégias Predefinidas

| Nome | Uso Principal | Características |
|------|--------------|-----------------|
| `random` | Criaturas fracas | Completamente aleatório |
| `aggressive` | Boss ofensivos | Máximo dano, ignora HP |
| `defensive` | Tanques | Prioriza sobrevivência |
| `smart` | IA competente | Exploita fraquezas de tipo |
| `balanced` | IA padrão | Equilibrado em tudo |
| `high_power` | Boss brutais | Sempre movimento mais forte |
| `type_specialist` | Especialistas | Foca em STAB |
| `adaptive` | IA avançada | Muda com HP |

### Pesos Recomendados

| Tipo de IA | power | effectiveness | hp_threshold | accuracy | same_type |
|-----------|-------|---------------|--------------|----------|-----------|
| Agressiva | 2.0-3.0 | 0.5-1.0 | 0.0 | 0.1-0.5 | 0.2-1.0 |
| Defensiva | 0.2-0.8 | 0.3-0.8 | 1.5-2.5 | 1.0-1.5 | 0.3-0.8 |
| Estratégica | 0.8-1.5 | 1.5-3.0 | 0.5-1.0 | 0.8-1.2 | 1.0-1.5 |
| Balanceada | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| Especialista | 0.8-1.2 | 1.0-1.5 | 0.3-0.8 | 0.5-1.0 | 2.0-3.0 |

---

## 🎓 Conclusão

O Sistema de IA para Batalhas transforma combates aleatórios em experiências estratégicas e variadas. Com 8 estratégias predefinidas e suporte total a customização, você pode criar desde oponentes triviais até boss extremamente desafiadores.

**Principais Vantagens**:
- ✅ 100% configurável via JSON
- ✅ Variedade infinita de comportamentos
- ✅ Sistema de pesos flexível
- ✅ Comportamentos especiais adaptativos
- ✅ Fácil de testar e ajustar
- ✅ Backward compatible (criaturas sem IA = random)

**Próximos Passos**:
1. Teste as estratégias predefinidas
2. Crie suas próprias estratégias customizadas
3. Ajuste NPCs para terem personalidades únicas
4. Balance o jogo conforme feedback dos jogadores

---

**Versão**: 1.0.0
**Data**: 2025-10-18
**Autor**: Sistema de IA ASCII Monster Trainer
**Status**: ✅ Completo e Testado

🎮 **Divirta-se criando oponentes estratégicos!** ✨
