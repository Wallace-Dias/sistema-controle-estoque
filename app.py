
import os
from decimal import Decimal, InvalidOperation

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from models import db, Produto, Movimentacao

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "chave-temporaria-desenvolvimento"
)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL",
    "sqlite:///estoque.db"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Configurações de segurança dos cookies de sessão
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("SESSION_COOKIE_SECURE", "False").lower() == "true"
)

db.init_app(app)

with app.app_context():
    db.create_all()


# Adiciona cabeçalhos básicos de segurança às respostas
@app.after_request
def adicionar_cabecalhos_seguranca(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.route("/")
def inicio():
    return redirect(url_for("produtos"))


@app.route("/produtos", methods=["GET", "POST"])
def produtos():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        categoria = request.form.get("categoria", "").strip()

        try:
            preco = Decimal(request.form.get("preco", ""))
            quantidade = int(request.form.get("quantidade", ""))
            estoque_minimo = int(request.form.get("estoque_minimo", ""))

            if not nome or not categoria:
                raise ValueError()

            if not preco.is_finite() or preco < 0:
                raise ValueError()

            if quantidade < 0 or estoque_minimo < 0:
                raise ValueError()

            novo_produto = Produto(
                nome=nome,
                categoria=categoria,
                preco=preco,
                quantidade_atual=quantidade,
                estoque_minimo=estoque_minimo
            )

            db.session.add(novo_produto)
            db.session.commit()

            flash("Produto cadastrado com sucesso!", "success")
            return redirect(url_for("produtos"))

        except (ValueError, InvalidOperation):
            db.session.rollback()
            flash("Verifique os dados informados.", "error")

    lista_produtos = Produto.query.filter_by(ativo=True).all()

    return render_template(
        "index.html",
        produtos=lista_produtos
    )


@app.route("/movimentacoes", methods=["GET", "POST"])
def movimentacoes():
    if request.method == "POST":
        try:
            id_produto = int(request.form.get("id_produto", ""))
            quantidade = int(request.form.get("quantidade", ""))
            tipo = request.form.get("tipo", "").strip().lower()

            if quantidade <= 0:
                raise ValueError()

            if tipo not in ("entrada", "saida"):
                raise ValueError()

            produto = db.session.get(Produto, id_produto)

            if produto is None or not produto.ativo:
                raise ValueError()

            if tipo == "saida" and quantidade > produto.quantidade_atual:
                raise ValueError()

            if tipo == "entrada":
                produto.quantidade_atual += quantidade
            else:
                produto.quantidade_atual -= quantidade

            nova_movimentacao = Movimentacao(
                id_produto=id_produto,
                tipo=tipo,
                quantidade=quantidade
            )

            db.session.add(nova_movimentacao)
            db.session.commit()

            flash("Movimentação registrada com sucesso!", "success")
            return redirect(url_for("movimentacoes"))

        except (ValueError, TypeError):
            db.session.rollback()
            flash(
                "Dados inválidos ou quantidade insuficiente em estoque.",
                "error"
            )

    lista_produtos = Produto.query.filter_by(ativo=True).all()

    historico = (
        Movimentacao.query
        .order_by(Movimentacao.data_movimentacao.desc())
        .all()
    )

    return render_template(
        "movimentacoes.html",
        produtos=lista_produtos,
        movimentacoes=historico
    )


@app.route("/alertas")
def alertas():
    produtos_com_estoque_baixo = Produto.query.filter(
        Produto.ativo.is_(True),
        Produto.quantidade_atual <= Produto.estoque_minimo
    ).order_by(Produto.nome).all()

    return render_template(
        "alertas.html",
        produtos=produtos_com_estoque_baixo
    )


if __name__ == "__main__":
    app.run(
        debug=os.environ.get("FLASK_DEBUG", "False").lower() == "true"
    )
