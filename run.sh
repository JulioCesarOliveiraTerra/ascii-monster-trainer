#!/bin/bash
# Script para executar o jogo

cd "$(dirname "$0")"

# Ativa o ambiente virtual
source venv/bin/activate

# Executa o jogo
python src/main.py

# Desativa o ambiente virtual
deactivate
