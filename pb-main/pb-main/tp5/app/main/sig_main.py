import os
import sys

# Garante que o diretório 'app' (que contém 'services_caixa', 'ui', etc.)
# esteja no sys.path mesmo quando este arquivo é executado diretamente.
BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # .../tp5/app
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ui.menus_sig import menu_principal_sig
from services_caixa.banco import criar_tabelas

def main():

    criar_tabelas()
    
    print("=" * 50)
    print("SIG - Sistema de Informações Gerenciais")
    print("=" * 50)
    menu_principal_sig()

if __name__ == "__main__":
    main()