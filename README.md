# Bookstore

Use Python 3.12 e Poetry. Instale com `poetry install --no-root`. Execute `poetry run python manage.py migrate` e `poetry run python manage.py runserver`. Teste com `poetry run python manage.py test`. Para desenvolvimento local, defina DJANGO_SECRET_KEY para manter as sessões entre reinícios.

O catálogo é público para leitura. A administração do catálogo exige uma conta de administrador. Para criar um token local de teste, execute `poetry run python manage.py drf_create_token <usuario>` e inclua o cabeçalho `Authorization: Token <token>` nas chamadas a `/api/orders/`. Use HTTPS fora do ambiente local.


## Docker e integração contínua

Use Docker com Compose v2. Execute `docker compose up -d --build bookstore`. O serviço fica disponível em http://127.0.0.1:8000/api/. Para confirmar a comunicação entre containers na rede do Compose, execute `docker compose run --rm --no-deps smoke`. Os testes rodam com `docker compose exec -T bookstore python manage.py test`. O workflow repete essas etapas em um ambiente isolado. Este Compose se destina ao exercício local, com servidor de desenvolvimento e SQLite dentro do container.

Para abrir a barra de depuração localmente, instale as dependências de desenvolvimento com `poetry install --no-root` e defina `DJANGO_DEBUG_TOOLBAR=1` com `DJANGO_DEBUG=1`. A barra fica desativada por padrão.
