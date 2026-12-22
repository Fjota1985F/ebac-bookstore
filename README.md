# Bookstore

Use Python 3.12 e Poetry. Instale com `poetry install --no-root`. Execute `poetry run python manage.py migrate` e `poetry run python manage.py runserver`. Teste com `poetry run python manage.py test`. Para desenvolvimento local, defina DJANGO_SECRET_KEY para manter as sessões entre reinícios.

O catálogo é público para leitura. A administração do catálogo exige uma conta de administrador. Para criar um token local de teste, execute `poetry run python manage.py drf_create_token <usuario>` e inclua o cabeçalho `Authorization: Token <token>` nas chamadas a `/api/orders/`. Use HTTPS fora do ambiente local.
