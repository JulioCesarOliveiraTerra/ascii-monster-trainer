# Guia Rápido - ASCII Monster Trainer

## Instalação e Execução

### 1. Instalar Dependências
```bash
cd ~/repos/ascii-monster-trainer
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Executar o Jogo
```bash
# Opção 1: Usando o script
./run.sh

# Opção 2: Diretamente
source venv/bin/activate
python src/main.py
```

## Controles

### No Menu
- **↑/↓**: Navegar opções
- **Enter**: Selecionar

### Durante Exploração
- **Setas/WASD**: Mover personagem
- **I**: Abrir menu da equipe
- **ESC**: Pausar

### Em Batalha
- **←/→**: Escolher ação
- **↑/↓**: Escolher movimento/criatura
- **Enter**: Confirmar
- **ESC**: Voltar

## Mecânicas Básicas

### Exploração
- Ande pelo mapa usando as setas ou WASD
- **Grama alta (,)**: Alta chance de encontrar criaturas
- **Centro de Cura (H)**: Cura todas suas criaturas
- **Grama normal (.)**: Baixa chance de encontrar criaturas
- Árvores e pedras bloqueiam passagem

### Batalhas
1. **Fight**: Escolha um movimento para atacar
2. **Catch**: Tente capturar a criatura (usa uma Pokeball)
3. **Party**: (não implementado - use no menu pause)
4. **Flee**: Tente fugir da batalha

### Captura
- Criaturas com HP baixo são mais fáceis de capturar
- Criaturas de nível baixo são mais fáceis de capturar
- Você começa com 5 Pokeballs

### Tipos Elementais

#### Tipos Disponíveis:
- **Fire** (Fogo): Forte contra Grass, fraco contra Water
- **Water** (Água): Forte contra Fire, fraco contra Grass
- **Grass** (Grama): Forte contra Water, fraco contra Fire
- **Electric** (Elétrico): Forte contra Water
- **Rock** (Pedra): Forte contra Fire
- **Psychic** (Psíquico): Forte contra Dark
- **Dark** (Trevas): Fraco contra Psychic
- **Normal**: Neutro contra todos

## Criaturas Disponíveis

### Tipo Elétrico
- **Sparkrat** → Evolui para **Voltmouse** (Nv. 16)
  - Símbolo: `r` → `R`
  - Cor: Amarelo elétrico
  - Ataque especial forte

### Tipo Fogo
- **Flamepup** → Evolui para **Blazehound** (Nv. 18)
  - Símbolo: `d` → `D`
  - Cor: Laranja/Vermelho
  - Ataque físico forte

### Tipo Água
- **Aquatick** → Evolui para **Tideaura** (Nv. 16)
  - Símbolo: `t` → `T`
  - Cor: Azul
  - Defesa especial forte

### Tipo Grama
- **Leafwig** → Evolui para **Vinestrider** (Nv. 17)
  - Símbolo: `w` → `W`
  - Cor: Verde
  - Defesa balanceada

### Tipo Pedra
- **Stonebug** → Evolui para **Boulderback** (Nv. 20)
  - Símbolo: `b` → `B`
  - Cor: Cinza
  - Defesa física muito alta

## Dicas de Jogo

### Para Iniciantes
1. **Capture criaturas de tipos diferentes** para ter vantagem contra oponentes
2. **Use o Centro de Cura** frequentemente - é grátis!
3. **Fuja de batalhas difíceis** - não há vergonha nisso
4. **Economize Pokeballs** para criaturas raras ou de alto nível

### Estratégia de Batalha
1. **Efetividade de tipo** é crucial - causa 2x de dano
2. **Criaturas mais rápidas** atacam primeiro
3. **Ataques físicos** usam Attack vs Defense
4. **Ataques especiais** usam Special Attack vs Special Defense

### Leveling
- Criaturas ganham EXP ao vencer batalhas
- Ao subir de nível, todos os stats aumentam
- Evolução acontece automaticamente ao atingir o nível necessário
- Criaturas evoluídas são significativamente mais fortes

### Captura
- **HP baixo** = melhor chance de captura
- **Nível baixo** = melhor chance de captura
- Fórmula aproximada: `chance = (HP perdido * 0.5 + 0.3) / (1 + nivel * 0.1)`

## Troubleshooting

### Jogo não inicia
```bash
# Verifique se o ambiente virtual está ativo
source venv/bin/activate

# Reinstale dependências
pip install -r requirements.txt --force-reinstall
```

### Erro de módulo não encontrado
```bash
# Execute do diretório raiz do projeto
cd ~/repos/ascii-monster-trainer
python src/main.py
```

### Tela muito pequena/grande
Edite `src/main.py` e ajuste:
```python
screen_width = 80  # Ajuste este valor
screen_height = 50  # Ajuste este valor
```

## Atalhos Úteis para Desenvolvimento

### Adicionar criaturas ao começar
Edite `src/engine.py`, método `new_game()`:
```python
# Adicione mais criaturas iniciais
for species_name in ["flamepup", "aquatick"]:
    species = get_species(species_name)
    if species:
        creature = species.create_instance(level=5)
        self.player.add_to_party(creature)
```

### Itens infinitos (para testar)
Edite `src/engine.py`, método `new_game()`:
```python
self.player.pokeballs = 99
self.player.potions = 99
```

### Encontros garantidos (para testar batalhas)
Edite `src/world/tiles.py`, aumente `encounter_rate`:
```python
TALL_GRASS = Tile(
    # ...
    encounter_rate=1.0  # 100% de chance
)
```

## Roadmap

### Implementado ✅
- Sistema de movimento e exploração
- Sistema de batalha por turnos
- Captura de criaturas
- Sistema de tipos e efetividade
- Evolução automática
- 10 espécies de criaturas (5 linhas evolutivas)
- Múltiplos movimentos por tipo
- Sistema de experiência e níveis
- Centro de cura
- Inventário básico

### Próximas Features 🚧
- Sistema de salvamento
- NPCs treinadores
- Múltiplos mapas/áreas
- Mais criaturas (objetivo: 30+)
- Sistema de status (paralisia, queimadura, etc.)
- Itens seguráveis (held items)
- Lojas
- Quests

## Recursos

- **Código**: `~/repos/ascii-monster-trainer/`
- **Docs de Desenvolvimento**: `DEVELOPMENT.md`
- **tcod Documentation**: https://python-tcod.readthedocs.io/

## Créditos

Jogo criado usando:
- **Python 3**
- **tcod (python-tcod)** - Biblioteca para roguelikes
- **Inspiração**: Dwarf Fortress (gráficos) + Pokémon (gameplay)

Divirta-se! 🎮
