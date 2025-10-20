# 🔧 Sistema de Scripting - Guia Completo

**Versão**: 1.0.0
**Data**: 2025-10-18
**Status**: ✅ Completo e Funcional

---

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Movimentos com Scripts](#movimentos-com-scripts)
3. [Habilidades com Scripts](#habilidades-com-scripts)
4. [Itens com Scripts](#itens-com-scripts)
5. [Script Engine](#script-engine)
6. [Funções Helper](#funções-helper)
7. [Exemplos Práticos](#exemplos-práticos)
8. [Guia de Criação](#guia-de-criação)
9. [Referência Completa](#referência-completa)

---

## 🎯 Visão Geral

O **Sistema de Scripting** permite injetar código Python customizado via JSON para criar efeitos especiais em:
- ⚔️ **Movimentos** (moves)
- ✨ **Habilidades** (abilities)
- 🧪 **Itens** (items)

### Por Que Usar Scripts?

**ANTES:**
Para criar um movimento que troca HP com o oponente, você precisaria:
1. Modificar `battle.py`
2. Adicionar lógica hardcoded
3. Testar e debugar
4. Recompilar/reiniciar

**DEPOIS:**
```json
{
  "heart_swap": {
    "name": "Heart Swap",
    "power": 0,
    "script": "swap_stats(attacker, defender, 'hp', battle)"
  }
}
```

✅ **Zero código** - Tudo via JSON
✅ **Flexibilidade total** - Qualquer lógica customizada
✅ **Seguro** - Sandbox controlado
✅ **Fácil de testar** - Hot-reload JSON

---

## ⚔️ Movimentos com Scripts

### Estrutura Básica

```json
{
  "move_id": {
    "name": "Move Name",
    "element_type": "Fire",
    "power": 50,
    "accuracy": 100,
    "is_physical": true,
    "description": "Descrição do movimento",
    "script": "CÓDIGO PYTHON AQUI",
    "script_timing": "after_damage"
  }
}
```

### Script Timings

| Timing | Quando Executa | Uso Comum |
|--------|---------------|-----------|
| `before_damage` | Antes de calcular dano | Modificar multiplicadores, adicionar efeitos pre-hit |
| `instead_damage` | No lugar do cálculo de dano | Movimentos sem dano (status, swaps) |
| `after_damage` | Após aplicar dano | Drain HP, recoil, efeitos pós-hit |

### Variáveis Disponíveis

- `battle` - Instância da batalha
- `attacker` - Criatura atacando
- `defender` - Criatura defendendo
- `move` - Objeto Move
- `damage` - Dano calculado
- `ctx` - Contexto completo

### Exemplos de Movimentos

#### 1. Troca de HP
```json
{
  "heart_swap": {
    "name": "Heart Swap",
    "power": 0,
    "script": "swap_stats(attacker, defender, 'hp', battle)",
    "script_timing": "instead_damage"
  }
}
```

#### 2. Impedir Fuga/Troca
```json
{
  "mean_look": {
    "name": "Mean Look",
    "power": 0,
    "script": "prevent_action(battle, 'flee'); prevent_action(battle, 'switch'); battle.add_log(f'{defender.name} não pode mais fugir!')",
    "script_timing": "instead_damage"
  }
}
```

#### 3. Drain HP
```json
{
  "drain_punch": {
    "name": "Drain Punch",
    "power": 60,
    "script": "heal_amount = int(damage * 0.5); heal_creature(attacker, heal_amount, battle)",
    "script_timing": "after_damage"
  }
}
```

#### 4. Reduzir Stat
```json
{
  "growl": {
    "name": "Growl",
    "power": 0,
    "script": "apply_stat_change(defender, 'attack', 0.75, battle)",
    "script_timing": "instead_damage"
  }
}
```

#### 5. Aumentar Stat
```json
{
  "swords_dance": {
    "name": "Swords Dance",
    "power": 0,
    "script": "apply_stat_change(attacker, 'attack', 1.5, battle)",
    "script_timing": "instead_damage"
  }
}
```

#### 6. Recoil Damage
```json
{
  "recoil_tackle": {
    "name": "Recoil Tackle",
    "power": 90,
    "script": "recoil = int(damage * 0.25); apply_damage(attacker, recoil, battle)",
    "script_timing": "after_damage"
  }
}
```

#### 7. Chance de Crítico
```json
{
  "lucky_punch": {
    "name": "Lucky Punch",
    "power": 40,
    "script": "if random_chance(30): ctx.damage = damage * 2; battle.add_log('Acerto crítico!')",
    "script_timing": "before_damage"
  }
}
```

#### 8. Aplicar Status
```json
{
  "burn_attack": {
    "name": "Burn Attack",
    "power": 50,
    "script": "if random_chance(20): add_status_effect(defender, 'burn', 3, battle)",
    "script_timing": "after_damage"
  }
}
```

---

## ✨ Habilidades com Scripts

### Estrutura Básica

```json
{
  "ability_id": {
    "id": "ability_id",
    "name": "Ability Name",
    "description": "Descrição da habilidade",
    "trigger": "on_enter",
    "script": "CÓDIGO PYTHON AQUI"
  }
}
```

### Triggers Disponíveis

| Trigger | Quando Ativa | Uso Comum |
|---------|-------------|-----------|
| `on_enter` | Ao entrar em batalha | Intimidate, Download |
| `on_exit` | Ao sair de batalha | Regenerator |
| `on_deal_damage` | Antes de causar dano | Blaze, Overgrow, Tough Claws |
| `on_receive_damage` | Antes de receber dano | Flash Fire, Sturdy, Static |
| `on_turn_end` | Final de cada turno | Speed Boost, Rain Dish |
| `on_defeat_opponent` | Ao derrotar oponente | Moxie |
| `passive` | Sempre ativa (sem script) | Magic Guard, Shield Dust |

### Variáveis Disponíveis

- `battle` - Instância da batalha
- `attacker` - Criatura dona da habilidade
- `defender` - Criatura oponente
- `move` - Movimento sendo usado (se aplicável)
- `damage` - Dano sendo causado/recebido
- `ctx` - Contexto completo

### Exemplos de Habilidades

#### 1. Intimidate (on_enter)
```json
{
  "intimidate": {
    "name": "Intimidate",
    "description": "Reduz Attack do oponente em 25% ao entrar.",
    "trigger": "on_enter",
    "script": "apply_stat_change(defender, 'attack', 0.75, battle)"
  }
}
```

#### 2. Flash Fire (on_receive_damage)
```json
{
  "flash_fire": {
    "name": "Flash Fire",
    "description": "Absorve ataques Fire.",
    "trigger": "on_receive_damage",
    "script": "if move and move.element_type == 'Fire': ctx.damage = 0; apply_stat_change(defender, 'special_attack', 1.5, battle)"
  }
}
```

#### 3. Blaze (on_deal_damage)
```json
{
  "blaze": {
    "name": "Blaze",
    "description": "Fire moves ganham 50% poder com HP < 33%.",
    "trigger": "on_deal_damage",
    "script": "hp_percent = attacker.stats.hp / attacker.stats.max_hp; if hp_percent < 0.33 and move.element_type == 'Fire': ctx.damage = int(damage * 1.5)"
  }
}
```

#### 4. Static (on_receive_damage)
```json
{
  "static": {
    "name": "Static",
    "description": "30% chance de paralisar ao receber ataque físico.",
    "trigger": "on_receive_damage",
    "script": "if move and move.is_physical and random_chance(30): add_status_effect(attacker, 'paralysis', -1, battle)"
  }
}
```

#### 5. Speed Boost (on_turn_end)
```json
{
  "speed_boost": {
    "name": "Speed Boost",
    "description": "Speed aumenta 25% a cada turno.",
    "trigger": "on_turn_end",
    "script": "apply_stat_change(attacker, 'speed', 1.25, battle)"
  }
}
```

#### 6. Sturdy (on_receive_damage)
```json
{
  "sturdy": {
    "name": "Sturdy",
    "description": "Sobrevive com 1 HP a um ataque letal se HP estiver cheio.",
    "trigger": "on_receive_damage",
    "script": "if defender.stats.hp == defender.stats.max_hp and damage >= defender.stats.hp: ctx.damage = defender.stats.hp - 1"
  }
}
```

#### 7. Moxie (on_defeat_opponent)
```json
{
  "moxie": {
    "name": "Moxie",
    "description": "Attack aumenta 50% ao derrotar oponente.",
    "trigger": "on_defeat_opponent",
    "script": "apply_stat_change(attacker, 'attack', 1.5, battle)"
  }
}
```

---

## 🧪 Itens com Scripts

### Estrutura Básica

```json
{
  "item_id": {
    "id": "item_id",
    "name": "Item Name",
    "description": "Descrição do item",
    "type": "healing",
    "usable_in_battle": true,
    "usable_outside_battle": true,
    "target": "single_ally",
    "script": "CÓDIGO PYTHON AQUI"
  }
}
```

### Tipos de Item

- `healing` - Restaura HP
- `status_cure` - Cura status effects
- `stat_boost` - Aumenta stats (temporário)
- `revive` - Revive criaturas
- `pp_restore` - Restaura PP
- `level_up` - Aumenta nível
- `vitamin` - Aumenta stats (permanente)

### Targets Disponíveis

- `single_ally` - Uma criatura aliada
- `all_allies` - Todas as criaturas aliadas
- `fainted_ally` - Uma criatura desmaiada
- `all_fainted` - Todas as criaturas desmaiadas

### Variáveis Disponíveis

- `target` - Criatura alvo
- `battle` - Instância da batalha (se em batalha)
- `player` - Instância do Player (se fora de batalha)

### Exemplos de Itens

#### 1. Potion (Cura HP)
```json
{
  "potion": {
    "name": "Potion",
    "type": "healing",
    "target": "single_ally",
    "script": "heal_creature(target, 20, battle)"
  }
}
```

#### 2. Max Potion (Cura Completa)
```json
{
  "max_potion": {
    "name": "Max Potion",
    "type": "healing",
    "target": "single_ally",
    "script": "heal_amount = target.stats.max_hp - target.stats.hp; heal_creature(target, heal_amount, battle)"
  }
}
```

#### 3. Revive
```json
{
  "revive": {
    "name": "Revive",
    "type": "revive",
    "target": "fainted_ally",
    "usable_in_battle": false,
    "script": "if target.stats.hp == 0: target.stats.hp = int(target.stats.max_hp * 0.5)"
  }
}
```

#### 4. Full Heal (Remove Status)
```json
{
  "full_heal": {
    "name": "Full Heal",
    "type": "status_cure",
    "target": "single_ally",
    "script": "if hasattr(target, 'status_effects'): target.status_effects = []"
  }
}
```

#### 5. X Attack (Boost Temporário)
```json
{
  "x_attack": {
    "name": "X Attack",
    "type": "stat_boost",
    "usable_in_battle": true,
    "target": "single_ally",
    "script": "apply_stat_change(target, 'attack', 1.5, battle)"
  }
}
```

#### 6. Rare Candy (Level Up)
```json
{
  "rare_candy": {
    "name": "Rare Candy",
    "type": "level_up",
    "usable_in_battle": false,
    "target": "single_ally",
    "script": "target.stats.level_up()"
  }
}
```

#### 7. Protein (Vitamin Permanente)
```json
{
  "protein": {
    "name": "Protein",
    "type": "vitamin",
    "usable_in_battle": false,
    "target": "single_ally",
    "script": "target.stats.attack += 2"
  }
}
```

---

## 🔧 Script Engine

### Sandbox Seguro

O Script Engine executa código em um **sandbox controlado** com:

✅ **Whitelist de built-ins**:
- `abs`, `int`, `float`, `str`, `bool`
- `min`, `max`, `round`
- `len`, `range`, `enumerate`, `zip`
- `sum`, `any`, `all`

✅ **Módulos permitidos**:
- `math` - Funções matemáticas
- `random` - Geração de números aleatórios

❌ **Bloqueados por segurança**:
- `open`, `eval`, `exec`, `compile`
- `import`, `__import__`
- Acesso a filesystem
- Network access

### Contexto de Execução

```python
ScriptContext(
    battle=battle_instance,      # Instância de Battle
    attacker=creature_attacking,  # Criatura atacando
    defender=creature_defending,  # Criatura defendendo
    move=move_used,               # Move sendo usado
    item=item_used,               # Item sendo usado
    ability=ability_activated,    # Ability sendo ativada
    damage=damage_calculated,     # Dano calculado
    helpers=helper_functions      # Funções helper
)
```

---

## 🛠️ Funções Helper

### 1. apply_stat_change
Aplica mudança de stat em uma criatura.

```python
apply_stat_change(creature, stat_name, multiplier, battle=None)
```

**Parâmetros:**
- `creature`: Criatura alvo
- `stat_name`: `"hp"`, `"attack"`, `"defense"`, `"speed"`, `"special_attack"`, `"special_defense"`
- `multiplier`: `0.5` = -50%, `1.5` = +50%, `2.0` = +100%
- `battle`: Opcional, para logs

**Exemplo:**
```python
# Reduz Attack em 25%
apply_stat_change(defender, 'attack', 0.75, battle)

# Aumenta Speed em 50%
apply_stat_change(attacker, 'speed', 1.5, battle)
```

---

### 2. swap_stats
Troca um stat entre duas criaturas.

```python
swap_stats(creature1, creature2, stat_name, battle=None)
```

**Exemplo:**
```python
# Troca HP
swap_stats(attacker, defender, 'hp', battle)

# Troca Attack
swap_stats(attacker, defender, 'attack', battle)
```

---

### 3. apply_damage
Aplica dano a uma criatura.

```python
apply_damage(creature, damage, battle=None)
```

**Retorna:** `True` se a criatura foi derrotada

**Exemplo:**
```python
# Recoil damage
recoil = int(damage * 0.25)
apply_damage(attacker, recoil, battle)
```

---

### 4. heal_creature
Cura uma criatura.

```python
heal_creature(creature, amount, battle=None)
```

**Exemplo:**
```python
# Drain HP (50% do dano)
heal_amount = int(damage * 0.5)
heal_creature(attacker, heal_amount, battle)

# Cura fixa
heal_creature(target, 20, battle)
```

---

### 5. prevent_action
Impede uma ação na batalha.

```python
prevent_action(battle, action_type, target=None)
```

**action_type:**
- `"flee"` - Impede fuga
- `"switch"` - Impede troca
- `"item"` - Impede uso de itens

**Exemplo:**
```python
# Impede fuga e troca
prevent_action(battle, 'flee')
prevent_action(battle, 'switch')
```

---

### 6. is_action_blocked
Verifica se uma ação está bloqueada.

```python
is_action_blocked(battle, action_type, target=None)
```

**Retorna:** `True` se bloqueado

**Exemplo:**
```python
if is_action_blocked(battle, 'flee'):
    battle.add_log("Não pode fugir!")
```

---

### 7. add_status_effect
Adiciona um efeito de status.

```python
add_status_effect(creature, effect_name, duration=-1, battle=None)
```

**effect_name:**
- `"burn"` - Queimadura
- `"poison"` - Envenenamento
- `"paralysis"` - Paralisia
- `"sleep"` - Sono
- `"freeze"` - Congelamento
- Custom effects

**duration:**
- `-1` = Permanente
- `N` = N turnos

**Exemplo:**
```python
# Paralisia permanente
add_status_effect(defender, 'paralysis', -1, battle)

# Queimadura por 3 turnos
add_status_effect(defender, 'burn', 3, battle)
```

---

### 8. has_status_effect
Verifica se criatura tem um status effect.

```python
has_status_effect(creature, effect_name)
```

**Retorna:** `True` se tem o efeito

---

### 9. remove_status_effect
Remove um efeito de status.

```python
remove_status_effect(creature, effect_name, battle=None)
```

---

### 10. random_chance
Retorna True com uma chance percentual.

```python
random_chance(percentage)
```

**Exemplo:**
```python
# 30% de chance de crítico
if random_chance(30):
    ctx.damage = damage * 2
    battle.add_log('Acerto crítico!')
```

---

### 11. calculate_type_damage
Calcula dano considerando efetividade de tipo.

```python
calculate_type_damage(base_damage, move_type, defender_type)
```

**Retorna:** Dano ajustado

---

## 💡 Exemplos Práticos Avançados

### 1. Movimento Complexo: Final Gambit
Causa dano igual ao HP atual, mas o usuário desmaia.

```json
{
  "final_gambit": {
    "name": "Final Gambit",
    "power": 0,
    "script": "damage = attacker.stats.hp; apply_damage(defender, damage, battle); attacker.stats.hp = 0; battle.add_log(f'{attacker.name} usou toda sua energia!')",
    "script_timing": "instead_damage"
  }
}
```

### 2. Habilidade Complexa: Download
Compara stats do oponente e aumenta o stat apropriado.

```json
{
  "download": {
    "name": "Download",
    "trigger": "on_enter",
    "script": "if defender.stats.defense < defender.stats.special_defense: apply_stat_change(attacker, 'attack', 1.5, battle); else: apply_stat_change(attacker, 'special_attack', 1.5, battle)"
  }
}
```

### 3. Item Complexo: Sacred Ash
Revive todas as criaturas com HP máximo.

```json
{
  "sacred_ash": {
    "name": "Sacred Ash",
    "type": "revive",
    "target": "all_fainted",
    "script": "for creature in player.party: if creature.stats.hp == 0: creature.stats.hp = creature.stats.max_hp"
  }
}
```

---

## 🎓 Guia de Criação

### Passo 1: Defina o Objetivo

Pergunte-se:
- O que o move/ability/item deve fazer?
- Quando deve ativar?
- Qual o efeito esperado?

### Passo 2: Escolha o Timing/Trigger

**Para Movimentos:**
- Use dano normal + efeito? → `after_damage`
- Substituir dano completamente? → `instead_damage`
- Modificar dano antes? → `before_damage`

**Para Habilidades:**
- Ao entrar? → `on_enter`
- Durante ataque? → `on_deal_damage` / `on_receive_damage`
- Todo turno? → `on_turn_end`

**Para Itens:**
- Só em batalha? → `usable_in_battle: true`
- Só fora? → `usable_outside_battle: true`
- Ambos? → Ambos `true`

### Passo 3: Escreva o Script

Use as funções helper disponíveis:
```python
# Modificar stats
apply_stat_change(creature, 'attack', 1.5, battle)

# Trocar stats
swap_stats(attacker, defender, 'hp', battle)

# Curar
heal_creature(target, 50, battle)

# Aplicar dano
apply_damage(creature, 25, battle)

# Status effects
add_status_effect(creature, 'burn', 3, battle)

# Impedir ações
prevent_action(battle, 'flee')

# Random
if random_chance(30):
    # 30% chance
```

### Passo 4: Teste

1. Adicione ao JSON
2. Reload do jogo
3. Use em batalha
4. Verifique logs
5. Ajuste conforme necessário

---

## 📖 Referência Completa

### Movimentos - 20 Exemplos Prontos

| Move | Efeito | Script |
|------|--------|--------|
| heart_swap | Troca HP | `swap_stats(attacker, defender, 'hp', battle)` |
| mean_look | Impede fuga/troca | `prevent_action(battle, 'flee')` |
| drain_punch | Drena 50% | `heal_creature(attacker, int(damage*0.5), battle)` |
| growl | Reduz Attack 25% | `apply_stat_change(defender, 'attack', 0.75, battle)` |
| swords_dance | Aumenta Attack 50% | `apply_stat_change(attacker, 'attack', 1.5, battle)` |

### Habilidades - 30 Exemplos Prontos

| Ability | Trigger | Efeito |
|---------|---------|--------|
| intimidate | on_enter | Reduz Attack oponente |
| flash_fire | on_receive_damage | Absorve Fire, aumenta Special Attack |
| blaze | on_deal_damage | Fire moves +50% com HP < 33% |
| static | on_receive_damage | 30% paralisar em contato físico |
| speed_boost | on_turn_end | Speed +25% por turno |

### Itens - 27 Exemplos Prontos

| Item | Tipo | Efeito |
|------|------|--------|
| potion | healing | +20 HP |
| max_potion | healing | HP máximo |
| revive | revive | Revive com 50% HP |
| x_attack | stat_boost | +50% Attack temporário |
| rare_candy | level_up | +1 nível |

---

## 🎉 Conclusão

O Sistema de Scripting oferece **flexibilidade total** para criar:

✅ Movimentos customizados sem limite
✅ Habilidades únicas e complexas
✅ Itens especiais e poderosos
✅ Mecânicas completamente novas

**Tudo via JSON, sem modificar código!**

---

**Versão**: 1.0.0
**Data**: 2025-10-18
**Autor**: ASCII Monster Trainer Team

🎮 **Divirta-se criando efeitos incríveis!** ✨
