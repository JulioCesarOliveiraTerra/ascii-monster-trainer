# ASCII Monster Trainer

Um jogo roguelike com gráficos estilo Dwarf Fortress e gameplay inspirado em Pokémon.

## 🌟 Características

- **Gráficos ASCII/tile-based** com arte de criaturas em batalha
- **Sistema de captura de criaturas** estilo Pokémon
- **Batalhas por turnos** com visualização de arte ASCII
- **Sistema de evolução e stats**
- **Exploração de mundo procedural**
- **🎨 TOTALMENTE CUSTOMIZÁVEL VIA JSON** - Crie suas próprias criaturas, movimentos e mapas!

## Instalação

```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt
```

## Como Jogar

```bash
python src/main.py
```

## Controles

- Setas/WASD: Movimento
- E: Interagir
- I: Inventário
- ESC: Menu

## 🎨 Customização e Modding

Este jogo é **totalmente customizável**! Todos os dados estão em arquivos JSON:

- **`data/creatures.json`** - Adicione criaturas com arte ASCII
- **`data/moves.json`** - Crie novos ataques
- **`data/tiles.json`** - Modifique terrenos
- **`data/maps.json`** - Desenhe mapas customizados
- **`data/npcs.json`** - Adicione treinadores

📖 **Veja o guia completo**: [MODDING.md](MODDING.md)

### Exemplo Rápido

Adicione uma nova criatura editando `data/creatures.json`:

```json
{
  "meumon": {
    "name": "MeuMon",
    "symbol": "m",
    "color": [255, 100, 255],
    "element_type": "Psychic",
    "base_stats": {
      "hp": 35,
      "attack": 14,
      "defense": 12,
      "speed": 16,
      "special_attack": 18,
      "special_defense": 14
    },
    "ascii_art": [
      "  ◆◆◆  ",
      " (O.O) ",
      "  ~~~  ",
      " /| |\\ "
    ],
    "default_moves": ["tackle", "confusion"]
  }
}
```

## Desenvolvimento

Estrutura do projeto:
- `data/`: **Dados do jogo em JSON (CUSTOMIZE AQUI!)**
- `src/entities/`: Sistema de criaturas e jogador
- `src/combat/`: Sistema de batalha
- `src/world/`: Geração e renderização de mapas
- `src/ui/`: Interface e menus
- `src/data/`: Sistema de carregamento de JSON
