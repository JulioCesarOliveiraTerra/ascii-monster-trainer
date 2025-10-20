"""Sistema de menus do jogo."""
from enum import Enum
from typing import Optional, Callable


class MenuResult(Enum):
    """Resultados possíveis de um menu."""
    SELECTED = "selected"
    CANCELLED = "cancelled"
    CONTINUE = "continue"


class Menu:
    """Classe base para menus."""

    def __init__(self, title: str, options: list[str]):
        self.title = title
        self.options = options
        self.selected_index = 0

    def move_selection(self, delta: int):
        """Move a seleção para cima ou para baixo."""
        self.selected_index = (self.selected_index + delta) % len(self.options)

    def get_selected_option(self) -> str:
        """Retorna a opção atualmente selecionada."""
        if 0 <= self.selected_index < len(self.options):
            return self.options[self.selected_index]
        return ""

    def get_selected_index(self) -> int:
        """Retorna o índice da opção selecionada."""
        return self.selected_index


class MainMenu(Menu):
    """Menu principal do jogo."""

    def __init__(self):
        options = [
            "New Game",
            "Continue",
            "Quit"
        ]
        super().__init__("ASCII MONSTER TRAINER", options)


class PauseMenu(Menu):
    """Menu de pausa."""

    def __init__(self):
        options = [
            "Resume",
            "Party",
            "Save",
            "Quit to Menu"
        ]
        super().__init__("PAUSE", options)


class BattleMenu(Menu):
    """Menu de opções de batalha."""

    def __init__(self):
        options = [
            "Fight",
            "Catch",
            "Party",
            "Flee"
        ]
        super().__init__("BATTLE", options)


class MovesMenu(Menu):
    """Menu para escolher movimentos em batalha."""

    def __init__(self, moves: list[str]):
        super().__init__("Choose Move", moves)


class PartyMenu(Menu):
    """Menu para ver e gerenciar a equipe."""

    def __init__(self, party_info: list[str]):
        options = party_info + ["Back"]
        super().__init__("Your Party", options)


class ConfirmDialog:
    """Diálogo de confirmação sim/não."""

    def __init__(self, message: str):
        self.message = message
        self.options = ["Yes", "No"]
        self.selected_index = 1  # Começa em "No" por segurança

    def move_selection(self, delta: int):
        """Move a seleção."""
        self.selected_index = (self.selected_index + delta) % len(self.options)

    def is_confirmed(self) -> bool:
        """Retorna True se "Yes" está selecionado."""
        return self.selected_index == 0

    def get_display_text(self) -> str:
        """Retorna o texto formatado do diálogo."""
        options_line = ""
        for i, option in enumerate(self.options):
            if i == self.selected_index:
                options_line += f"[{option}] "
            else:
                options_line += f" {option}  "

        return f"{self.message}\n\n{options_line}"


def create_info_box(title: str, content: list[str], width: int = 60) -> str:
    """
    Cria uma caixa de informações formatada em ASCII.

    Args:
        title: Título da caixa
        content: Linhas de conteúdo
        width: Largura da caixa

    Returns:
        String formatada com a caixa
    """
    # Bordas
    top = "╔" + "═" * (width - 2) + "╗"
    bottom = "╚" + "═" * (width - 2) + "╝"

    # Título centralizado
    title_padding = (width - len(title) - 2) // 2
    title_line = "║" + " " * title_padding + title + " " * (width - len(title) - title_padding - 2) + "║"

    separator = "╟" + "─" * (width - 2) + "╢"

    # Conteúdo
    content_lines = []
    for line in content:
        # Trunca se for muito longo
        if len(line) > width - 4:
            line = line[:width - 7] + "..."

        padding = width - len(line) - 4
        content_lines.append("║ " + line + " " * padding + " ║")

    # Monta a caixa
    box = [top, title_line, separator] + content_lines + [bottom]
    return "\n".join(box)
