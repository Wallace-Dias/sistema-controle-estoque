import os

# Utiliza um banco temporário em memória durante os testes.
os.environ["DATABASE_URL"] = "sqlite://"

from app import app, db, Produto, Movimentacao


def preparar_ambiente():
    app.config.update(
        TESTING=True,
        SECRET_KEY="chave-de-teste"
    )

    with app.app_context():
        db.drop_all()
        db.create_all()


def limpar_ambiente():
    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_pagina_de_produtos():
    preparar_ambiente()

    cliente = app.test_client()
    resposta = cliente.get("/produtos")

    assert resposta.status_code == 200

    limpar_ambiente()


def test_cadastro_de_produto():
    preparar_ambiente()

    cliente = app.test_client()

    resposta = cliente.post(
        "/produtos",
        data={
            "nome": "Arroz",
            "categoria": "Alimentos",
            "preco": "25.90",
            "quantidade": "20",
            "estoque_minimo": "5"
        }
    )

    assert resposta.status_code == 302

    with app.app_context():
        produto = Produto.query.filter_by(nome="Arroz").first()

        assert produto is not None
        assert produto.quantidade_atual == 20

    limpar_ambiente()


def test_rejeita_cadastro_com_quantidade_negativa():
    preparar_ambiente()

    cliente = app.test_client()

    resposta = cliente.post(
        "/produtos",
        data={
            "nome": "Feijão",
            "categoria": "Alimentos",
            "preco": "8.50",
            "quantidade": "-3",
            "estoque_minimo": "2"
        }
    )

    assert resposta.status_code == 200

    with app.app_context():
        produto = Produto.query.filter_by(nome="Feijão").first()

        assert produto is None

    limpar_ambiente()


def test_entrada_de_estoque():
    preparar_ambiente()

    with app.app_context():
        produto = Produto(
            nome="Açúcar",
            categoria="Alimentos",
            preco=5.50,
            quantidade_atual=10,
            estoque_minimo=3
        )

        db.session.add(produto)
        db.session.commit()
        id_produto = produto.id_produto

    cliente = app.test_client()

    resposta = cliente.post(
        "/movimentacoes",
        data={
            "id_produto": str(id_produto),
            "tipo": "entrada",
            "quantidade": "5"
        }
    )

    assert resposta.status_code == 302

    with app.app_context():
        produto = db.session.get(Produto, id_produto)

        assert produto.quantidade_atual == 15

        movimentacao = Movimentacao.query.filter_by(
            id_produto=id_produto
        ).first()

        assert movimentacao is not None
        assert movimentacao.tipo == "entrada"

    limpar_ambiente()


def test_saida_de_estoque():
    preparar_ambiente()

    with app.app_context():
        produto = Produto(
            nome="Macarrão",
            categoria="Alimentos",
            preco=4.50,
            quantidade_atual=10,
            estoque_minimo=2
        )

        db.session.add(produto)
        db.session.commit()
        id_produto = produto.id_produto

    cliente = app.test_client()

    resposta = cliente.post(
        "/movimentacoes",
        data={
            "id_produto": str(id_produto),
            "tipo": "saida",
            "quantidade": "4"
        }
    )

    assert resposta.status_code == 302

    with app.app_context():
        produto = db.session.get(Produto, id_produto)

        assert produto.quantidade_atual == 6

    limpar_ambiente()


def test_rejeita_saida_maior_que_estoque():
    preparar_ambiente()

    with app.app_context():
        produto = Produto(
            nome="Leite",
            categoria="Laticínios",
            preco=6.00,
            quantidade_atual=3,
            estoque_minimo=1
        )

        db.session.add(produto)
        db.session.commit()
        id_produto = produto.id_produto

    cliente = app.test_client()

    resposta = cliente.post(
        "/movimentacoes",
        data={
            "id_produto": str(id_produto),
            "tipo": "saida",
            "quantidade": "10"
        }
    )

    assert resposta.status_code == 200

    with app.app_context():
        produto = db.session.get(Produto, id_produto)

        assert produto.quantidade_atual == 3

        movimentacao = Movimentacao.query.filter_by(
            id_produto=id_produto
        ).first()

        assert movimentacao is None

    limpar_ambiente()


def test_health_responde_sem_dados_sensiveis():
    preparar_ambiente()

    cliente = app.test_client()
    resposta = cliente.get("/health")

    assert resposta.status_code == 200
    assert resposta.get_json()["status"] == "ok"
    assert "DATABASE_URL" not in resposta.get_data(as_text=True)
    assert "SECRET_KEY" not in resposta.get_data(as_text=True)

    limpar_ambiente()


def test_cabecalhos_de_seguranca_e_alerta_de_estoque():
    preparar_ambiente()

    with app.app_context():
        db.session.add(Produto(
            nome="Café",
            categoria="Alimentos",
            preco=12.00,
            quantidade_atual=2,
            estoque_minimo=5
        ))
        db.session.commit()

    cliente = app.test_client()
    resposta = cliente.get("/alertas")

    assert resposta.status_code == 200
    assert b"Caf\xc3\xa9" in resposta.data
    assert resposta.headers["X-Content-Type-Options"] == "nosniff"
    assert resposta.headers["X-Frame-Options"] == "DENY"

    limpar_ambiente()
