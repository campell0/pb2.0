"""
Configuração centralizada de caminhos de arquivos do projeto.
Todos os arquivos de dados devem estar na pasta 'data/'.
Usa caminhos absolutos baseados na localização deste arquivo,
garantindo que funcione independente de onde o script é executado.
"""
import os

# Obtém o diretório deste arquivo (config/)
_CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))

# Diretório base do projeto (tp5/app) - sobe um nível de config/ para app/
BASE_DIR = os.path.dirname(_CONFIG_DIR)

# Pasta de dados - caminho absoluto
DATA_DIR = os.path.join(BASE_DIR, "data")

# Caminhos absolutos dos arquivos de dados
DB_PATH = os.path.abspath(os.path.join(DATA_DIR, "mercado.db"))
CSV_PRODUTOS_PATH = os.path.abspath(os.path.join(DATA_DIR, "produtos.csv"))
JSON_CLIENTES_PATH = os.path.abspath(os.path.join(DATA_DIR, "clientes.json"))

# Garante que a pasta data existe
os.makedirs(DATA_DIR, exist_ok=True)

# Debug: descomente a linha abaixo para verificar qual caminho está sendo usado
# print(f"DEBUG - DB_PATH: {DB_PATH}")
# print(f"DEBUG - CSV_PATH: {CSV_PRODUTOS_PATH}")

