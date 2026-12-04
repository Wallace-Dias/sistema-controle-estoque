
import os
from decimal import Decimal, InvalidOperation

from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Produto

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "chave-temporaria-desenvolvimento"
)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL",
    "sqlite:///estoque.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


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
                raise ValueError("Preencha o nome e a categoria.")

            if not preco.is_finite() or preco < 0:
                raise ValueError("O preço deve ser válido e não negativo.")

            if quantidade < 0 or estoque_minimo < 0:
                raise ValueError("As quantidades não podem ser negativas.")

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
            flash("Verifique os dados informados.", "error")

    lista_produtos = Produto.query.filter_by(ativo=True).all()

    return render_template(
        "index.html",
        produtos=lista_produtos
    )


if __name__ == "__main__":
    app.run(debug=True)
