import pandas as pd
from sqlalchemy import create_engine, select, delete
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from models.produto import  Produto
from models.cliente import  Cliente
from models.compra import  Compra
from models.item import  Item
from config.database import Base
from config.paths import DB_PATH
import os

# Garante que o caminho é absoluto e normalizado para Windows
# SQLite precisa do caminho com barras normais no formato sqlite:///
if not os.path.isabs(DB_PATH):
    raise ValueError(f"DB_PATH deve ser absoluto, mas recebeu: {DB_PATH}")

# No Windows, SQLite funciona melhor com barras normais no URL
# Mas o caminho do arquivo pode ter barras invertidas
DB_PATH_ABSOLUTE = os.path.abspath(DB_PATH)
# Converte barras invertidas para barras normais para o URL do SQLite
DB_PATH_FOR_SQLITE = DB_PATH_ABSOLUTE.replace('\\', '/')

# Debug: mostra qual caminho está sendo usado (pode remover depois de confirmar)
print(f"[DEBUG] Caminho absoluto do banco: {DB_PATH_ABSOLUTE}")
print(f"[DEBUG] URL SQLite: sqlite:///{DB_PATH_FOR_SQLITE}")

DB_URL = f"sqlite:///{DB_PATH_FOR_SQLITE}"

engine = create_engine(DB_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False, future=True)

def criar_tabelas():
    """Cria todas as tabelas (Base.metadata.create_all)."""
    Base.metadata.create_all(engine)

def inserir_produtos_iniciais():
    """Insere produtos iniciais caso a tabela esteja vazia."""
    with SessionLocal() as session:
        stmt = select(Produto)
        produtos = session.execute(stmt).scalars().all()
        if not produtos:
            produtos_iniciais = [
                Produto(id=1, nome="Produto 1", qtd=1, preco=10.0),
                Produto(id=2, nome="Produto 2", qtd=2, preco=20.0),
                Produto(id=3, nome="Produto 3", qtd=3, preco=30.0),
                Produto(id=4, nome="Produto 4", qtd=4, preco=40.0),
                Produto(id=5, nome="Produto 5", qtd=5, preco=50.0),
            ]
            try:
                session.add_all(produtos_iniciais)
                session.commit()
            except SQLAlchemyError:
                session.rollback()
                raise

def inserir_clientes_from_json(json_path: str):
    """Lê JSON com pandas e insere na tabela cliente (se tabela vazia).
       Espera um JSON com campo 'nome' (uma lista de nomes)."""
    df = pd.read_json(json_path)
    if 'nome' not in df.columns:
        raise ValueError("JSON de clientes precisa ter campo 'nome'.")
    with SessionLocal() as session:
        existing = session.execute(select(Cliente)).scalars().first()
        if existing:
            return
        objs = [Cliente(nome=str(n)) for n in df['nome'].tolist()]
        session.add_all(objs)
        session.commit()

def get_cliente_by_id(cliente_id: int):
    with SessionLocal() as session:
        return session.get(Cliente, cliente_id)

def criar_cliente_nome_auto():
    """Cria cliente com nome automático 'Cliente #' - onde # = id atribuído."""
    with SessionLocal() as session:
        c = Cliente(nome="")  
        session.add(c)
        session.commit()
        c.nome = f"Cliente {c.id}"
        session.commit()
        session.refresh(c)
        return c

def importar_produtos_csv(csv_path: str):
    """Lê CSV com pandas e sincroniza tabela produtos (substitui/atualiza)."""
    df = pd.read_csv(csv_path, header=None, names=['id','nome','qtd','preco'])
    df['id'] = df['id'].astype(int)
    df['qtd'] = df['qtd'].astype(int)
    df['preco'] = df['preco'].astype(float)

    with SessionLocal() as session:
        session.execute(delete(Produto))
        session.commit()
        objs = [Produto(id=int(row.id), nome=str(row.nome), qtd=int(row.qtd), preco=float(row.preco))
                for row in df.itertuples()]
        session.add_all(objs)
        session.commit()

def listar_todos_produtos():
    with SessionLocal() as session:
        stmt = select(Produto).order_by(Produto.id)
        return session.execute(stmt).scalars().all()

def listar_todos_clientes():
    with SessionLocal() as session:
        stmt = select(Cliente).order_by(Cliente.id)
        return session.execute(stmt).scalars().all()

def salvar_compra(id_cliente: int, itens_agrupados: pd.DataFrame) -> Compra:
    """
    Salva uma compra no banco de dados com seus itens.
    
    Args:
        id_cliente: ID do cliente que realizou a compra
        itens_agrupados: DataFrame com colunas ['id', 'nome', 'qtd', 'unit', 'total']
    
    Returns:
        Objeto Compra salvo no banco
    """
    from datetime import datetime
    
    with SessionLocal() as session:
        compra = Compra(
            id_cliente=id_cliente,
            data_hora=datetime.now()
        )
        session.add(compra)
        session.flush()  
        
        for _, row in itens_agrupados.iterrows():
            item = Item(
                id_compra=compra.id,
                id_produto=int(row['id']),
                quantidade=int(row['qtd']),
                preco=float(row['unit'])  
            )
            session.add(item)
        
        session.commit()
        session.refresh(compra)
        return compra

if __name__ == "__main__":
    print("Criando tabelas e inserindo dados iniciais...")
    criar_tabelas()
    inserir_produtos_iniciais()
    print("Pronto! Banco criado com sucesso:", DB_PATH)
