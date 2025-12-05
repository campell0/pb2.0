from typing import List
import csv
from sqlalchemy import select

from models import Produto
# Import do módulo de banco a partir do mesmo pacote services_caixa
from .banco import SessionLocal, engine
from config.paths import CSV_PRODUTOS_PATH as CSV_PATH

def carregar_produtos() -> List[Produto]:
    """Carrega produtos do banco (ORM) e retorna lista de objetos Produto."""
    with SessionLocal() as session:
        stmt = select(Produto).order_by(Produto.id)
        produtos = session.execute(stmt).scalars().all()
        return [p for p in produtos]

def salvar_produtos(produtos: List[Produto]) -> None:
    """
    Atualiza os registros no banco e reexporta o CSV (produtos.csv) com os
    estoques e preços atualizados — conforme exige o enunciado.
    """
    with SessionLocal() as session:
        for p in produtos:
            session.merge(p)
        session.commit()

        stmt = select(Produto).order_by(Produto.id)
        rows = session.execute(stmt).scalars().all()

        with open(CSV_PATH, "w", newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            for prod in rows:
                writer.writerow([prod.id, prod.nome, prod.qtd, float(prod.preco)])