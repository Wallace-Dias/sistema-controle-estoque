# Sistema de Controle de Estoque

## Descrição

O Sistema de Controle de Estoque é uma aplicação web em Flask destinada a pequenos comércios. O sistema permite cadastrar produtos, acompanhar quantidades, registrar entradas e saídas e identificar itens que atingiram o estoque mínimo.

## Funcionalidades

- Cadastro e consulta de produtos;
- Registro de entradas e saídas de estoque;
- Atualização automática da quantidade disponível;
- Histórico de movimentações;
- Alerta de produtos com estoque igual ou inferior ao mínimo;
- Modo de alto contraste para acessibilidade;
- Rota simples de verificação de disponibilidade da aplicação.

## Tecnologias utilizadas

- Python 3.12;
- Flask 3.1;
- Flask-SQLAlchemy 3.1;
- SQLite para execução local;
- HTML, CSS e JavaScript;
- Bootstrap 5.3;
- pytest e pytest-cov;
- Gunicorn;
- GitHub Actions para integração contínua.

## Requisitos

- Python 3.12 ou versão compatível;
- pip;
- Ambiente virtual recomendado;
- Terminal PowerShell, prompt de comando ou bash.

## Instalação

No diretório do projeto, crie e ative um ambiente virtual:

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Variáveis de ambiente

### SECRET_KEY

Define a chave usada pelo Flask para assinar os dados de sessão. Não utilize uma chave fixa ou previsível no código-fonte. Gere uma chave segura no ambiente em que a aplicação for executada.

Exemplo para gerar uma chave:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Windows PowerShell:

```powershell
$env:SECRET_KEY="sua-chave-aleatoria-segura"
```

Linux/macOS:

```bash
export SECRET_KEY="sua-chave-aleatoria-segura"
```

### DATABASE_URL

Opcional. Quando não informada, a aplicação usa localmente o SQLite em `sqlite:///estoque.db`, dentro da pasta `instance` configurada pelo Flask.

Exemplo de SQLite personalizado:

```powershell
$env:DATABASE_URL="sqlite:///estoque.db"
```

Para bancos externos, configure uma URL válida suportada pelo SQLAlchemy. A configuração SQLite permanece sendo o padrão local.

### SESSION_COOKIE_SECURE

Opcional. Use `True` quando a aplicação estiver publicada exclusivamente por HTTPS:

```powershell
$env:SESSION_COOKIE_SECURE="True"
```

Em HTTP local, mantenha o valor padrão `False`.

## Executar localmente

Com o ambiente virtual ativo:

```bash
python app.py
```

A aplicação estará disponível em `http://127.0.0.1:5000`.

## Executar com Gunicorn

A aplicação pode ser iniciada no formato usado por servidores WSGI:

```bash
gunicorn app:app
```

Para definir endereço e porta:

```bash
gunicorn --bind 0.0.0.0:8000 app:app
```

Gunicorn é destinado principalmente a ambientes Linux. Em Windows local, prefira `python app.py` ou use o ambiente da plataforma de hospedagem.

## Testes

Execute todos os testes com:

```bash
python -m pytest -v
```

Para verificar a cobertura:

```bash
python -m pytest --cov=app --cov=models --cov-report=term-missing -v
```

## Verificação de disponibilidade

A rota `/health` retorna HTTP 200 e uma resposta JSON simples quando a aplicação está ativa:

```text
GET /health
```

Exemplo de resposta:

```json
{"service":"Sistema de Controle de Estoque","status":"ok"}
```

A rota não expõe dados internos, credenciais ou registros do banco.

## Persistência dos dados

Por padrão, o projeto usa SQLite. Em plataformas com armazenamento temporário ou de sistema de arquivos descartável, os dados do banco podem ser perdidos após reinicializações, novas implantações ou substituição da instância. Para persistência em produção, será necessário configurar armazenamento persistente ou um banco de dados externo compatível com o SQLAlchemy.

## Integração contínua

O workflow em `.github/workflows/testes.yml` utiliza Python 3.12, instala as dependências e executa os testes automatizados em cada push ou pull request direcionado à branch `main`.

