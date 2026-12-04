
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Produto(db.Model):
    __tablename__ = "produtos"

    id_produto = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    categoria = db.Column(db.String(80), nullable=False)
    preco = db.Column(db.Numeric(10, 2), nullable=False)
    quantidade_atual = db.Column(db.Integer, nullable=False, default=0)
    estoque_minimo = db.Column(db.Integer, nullable=False, default=0)
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    movimentacoes = db.relationship(
        "Movimentacao",
        backref="produto",
        lazy=True
    )


class Movimentacao(db.Model):
    __tablename__ = "movimentacoes"

    id_movimentacao = db.Column(db.Integer, primary_key=True)

    id_produto = db.Column(
        db.Integer,
        db.ForeignKey("produtos.id_produto"),
        nullable=False
    )

    tipo = db.Column(db.String(10), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)

    data_movimentacao = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
