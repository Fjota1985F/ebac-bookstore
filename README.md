# Bookstore

Use Python 3.12 e Poetry. Instale com `poetry install --no-root`. Execute `poetry run python manage.py migrate` e `poetry run python manage.py runserver`. Teste com `poetry run python manage.py test`. Para desenvolvimento local, defina DJANGO_SECRET_KEY para manter as sessões entre reinícios.

Para abrir a barra de depuração localmente, instale as dependências de desenvolvimento com `poetry install --no-root` e defina `DJANGO_DEBUG_TOOLBAR=1` com `DJANGO_DEBUG=1`. A barra fica desativada por padrão.
