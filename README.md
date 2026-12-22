# Bookstore

Use Python 3.12 e Poetry. Instale com `poetry install --no-root`. Execute `poetry run python manage.py migrate` e `poetry run python manage.py runserver`. Teste com `poetry run python manage.py test`. Para desenvolvimento local, defina DJANGO_SECRET_KEY para manter as sessões entre reinícios.

O catálogo é público para leitura. A administração do catálogo exige uma conta de administrador. Para criar um token local de teste, execute `poetry run python manage.py drf_create_token <usuario>` e inclua o cabeçalho `Authorization: Token <token>` nas chamadas a `/api/orders/`. Use HTTPS fora do ambiente local.

Para abrir a barra de depuração localmente, instale as dependências de desenvolvimento com `poetry install --no-root` e defina `DJANGO_DEBUG_TOOLBAR=1` com `DJANGO_DEBUG=1`. A barra fica desativada por padrão.

## Entrega contínua

A branch `DeployPA` executa os testes e solicita o deploy no PythonAnywhere com uma assinatura HMAC. A aplicação aceita somente revisões da branch e do repositório configurados, aplica migrações e verifica a revisão publicada em `/healthz/`. O token da conta PythonAnywhere é fornecido no ambiente do provedor. O GitHub Actions guarda somente a chave de assinatura específica da Bookstore.

Aplicação publicada em [fjota.pythonanywhere.com](https://fjota.pythonanywhere.com/api/). A rota [de verificação](https://fjota.pythonanywhere.com/healthz/) informa a revisão que está em execução.
