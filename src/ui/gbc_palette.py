"""Paleta de cores estilo Game Boy Color."""

# Paleta inspirada no Game Boy Color
# Cores organizadas por "famílias" para facilitar uso

class GBCPalette:
    """Paleta de cores estilo Game Boy Color (RGB)."""

    # Escala de cinza (4 tons)
    BLACK = (15, 15, 15)
    DARK_GRAY = (85, 85, 85)
    LIGHT_GRAY = (170, 170, 170)
    WHITE = (255, 255, 255)

    # Vermelhos/Laranjas (Fire)
    DARK_RED = (136, 0, 0)
    RED = (255, 68, 68)
    BRIGHT_RED = (255, 119, 119)
    ORANGE = (255, 136, 68)
    LIGHT_ORANGE = (255, 187, 136)

    # Azuis (Water)
    DARK_BLUE = (0, 68, 136)
    BLUE = (68, 136, 255)
    LIGHT_BLUE = (136, 187, 255)
    CYAN = (68, 255, 255)
    LIGHT_CYAN = (187, 255, 255)

    # Verdes (Grass)
    DARK_GREEN = (0, 119, 34)
    GREEN = (68, 204, 68)
    LIGHT_GREEN = (136, 255, 136)
    LIME = (187, 255, 68)

    # Amarelos (Electric)
    DARK_YELLOW = (204, 136, 0)
    YELLOW = (255, 238, 68)
    LIGHT_YELLOW = (255, 255, 136)
    GOLD = (255, 204, 68)

    # Roxos/Rosas (Psychic)
    DARK_PURPLE = (119, 34, 136)
    PURPLE = (187, 68, 255)
    LIGHT_PURPLE = (221, 136, 255)
    PINK = (255, 136, 187)
    LIGHT_PINK = (255, 187, 221)

    # Marrons (Rock/Ground)
    DARK_BROWN = (102, 68, 34)
    BROWN = (170, 119, 68)
    LIGHT_BROWN = (221, 170, 119)
    TAN = (238, 221, 187)

    # Outros
    TRANSPARENT = None  # Para pixels sem cor (usa padrão)


# Mapeamento de códigos de cor para valores RGB
# Use estes códigos nos color_maps
COLOR_CODES = {
    # Cinza
    '0': GBCPalette.BLACK,
    '1': GBCPalette.DARK_GRAY,
    '2': GBCPalette.LIGHT_GRAY,
    '3': GBCPalette.WHITE,

    # Vermelhos
    'r': GBCPalette.DARK_RED,
    'R': GBCPalette.RED,
    'o': GBCPalette.ORANGE,
    'O': GBCPalette.LIGHT_ORANGE,

    # Azuis
    'b': GBCPalette.DARK_BLUE,
    'B': GBCPalette.BLUE,
    'c': GBCPalette.CYAN,
    'C': GBCPalette.LIGHT_CYAN,

    # Verdes
    'g': GBCPalette.DARK_GREEN,
    'G': GBCPalette.GREEN,
    'l': GBCPalette.LIME,
    'L': GBCPalette.LIGHT_GREEN,

    # Amarelos
    'y': GBCPalette.DARK_YELLOW,
    'Y': GBCPalette.YELLOW,
    'd': GBCPalette.GOLD,

    # Roxos
    'p': GBCPalette.DARK_PURPLE,
    'P': GBCPalette.PURPLE,
    'k': GBCPalette.PINK,
    'K': GBCPalette.LIGHT_PINK,

    # Marrons
    'n': GBCPalette.DARK_BROWN,
    'N': GBCPalette.BROWN,
    't': GBCPalette.TAN,

    # Especial
    '.': None,  # Transparente/Padrão
    ' ': None,  # Transparente/Padrão
}


def get_color_from_code(code: str, default_color: tuple = None) -> tuple:
    """
    Converte um código de cor para RGB.

    Args:
        code: Código de cor (ex: 'R' para vermelho)
        default_color: Cor padrão se código não existir

    Returns:
        Tupla RGB (r, g, b) ou default_color
    """
    color = COLOR_CODES.get(code)

    if color is None:
        return default_color if default_color else GBCPalette.WHITE

    return color


# Paletas pré-definidas por tipo elemental
ELEMENT_PALETTES = {
    "Fire": {
        "primary": GBCPalette.RED,
        "secondary": GBCPalette.ORANGE,
        "accent": GBCPalette.YELLOW,
        "dark": GBCPalette.DARK_RED,
    },
    "Water": {
        "primary": GBCPalette.BLUE,
        "secondary": GBCPalette.CYAN,
        "accent": GBCPalette.LIGHT_BLUE,
        "dark": GBCPalette.DARK_BLUE,
    },
    "Grass": {
        "primary": GBCPalette.GREEN,
        "secondary": GBCPalette.LIGHT_GREEN,
        "accent": GBCPalette.LIME,
        "dark": GBCPalette.DARK_GREEN,
    },
    "Electric": {
        "primary": GBCPalette.YELLOW,
        "secondary": GBCPalette.GOLD,
        "accent": GBCPalette.LIGHT_YELLOW,
        "dark": GBCPalette.DARK_YELLOW,
    },
    "Rock": {
        "primary": GBCPalette.BROWN,
        "secondary": GBCPalette.LIGHT_BROWN,
        "accent": GBCPalette.TAN,
        "dark": GBCPalette.DARK_BROWN,
    },
    "Psychic": {
        "primary": GBCPalette.PURPLE,
        "secondary": GBCPalette.PINK,
        "accent": GBCPalette.LIGHT_PURPLE,
        "dark": GBCPalette.DARK_PURPLE,
    },
    "Dark": {
        "primary": GBCPalette.DARK_GRAY,
        "secondary": GBCPalette.BLACK,
        "accent": GBCPalette.LIGHT_GRAY,
        "dark": GBCPalette.BLACK,
    },
    "Normal": {
        "primary": GBCPalette.LIGHT_GRAY,
        "secondary": GBCPalette.WHITE,
        "accent": GBCPalette.LIGHT_BROWN,
        "dark": GBCPalette.DARK_GRAY,
    },
}
