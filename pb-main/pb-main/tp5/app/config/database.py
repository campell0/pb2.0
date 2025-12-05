from sqlalchemy.orm import declarative_base

# Base declarativa para os modelos
# O engine e as sessões são criados em services_caixa/banco.py
# para evitar múltiplas conexões e manter o arquivo fechado quando não em uso
Base = declarative_base()