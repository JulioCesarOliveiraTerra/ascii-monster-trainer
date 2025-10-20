#!/usr/bin/env python3
"""
ASCII Monster Trainer
Um jogo roguelike com gráficos estilo Dwarf Fortress e gameplay de Pokémon.
"""
import sys
import time
import tcod

from engine import GameEngine


def main():
    """Função principal do jogo."""
    # Configurações da tela
    screen_width = 80
    screen_height = 50

    # Carrega tileset (usa o tileset padrão do tcod)
    tileset = tcod.tileset.load_tilesheet(
        tcod.tileset.FONT_CP437, 16, 16, tcod.tileset.CHARMAP_CP437
    )

    # Cria contexto da janela
    with tcod.context.new(
        columns=screen_width,
        rows=screen_height,
        tileset=tileset,
        title="ASCII Monster Trainer",
        vsync=True,
    ) as context:
        # Cria engine do jogo
        engine = GameEngine(screen_width, screen_height)

        # Loop principal
        last_time = time.time()

        while engine.running:
            # Calcula delta time
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time

            # Processa eventos
            for event in tcod.event.wait(timeout=0.016):  # ~60 FPS
                engine.handle_input(event)

            # Atualiza
            engine.update(dt)

            # Renderiza
            engine.render()
            engine.renderer.present(context)

    print("Obrigado por jogar ASCII Monster Trainer!")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Erro fatal: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
