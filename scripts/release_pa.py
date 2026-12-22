import hashlib
import hmac
import json
import os
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

base = 'https://fjota.pythonanywhere.com'
revision = os.environ['GITHUB_SHA']
data = json.dumps({
    'repository': os.environ['GITHUB_REPOSITORY'],
    'ref': os.environ['GITHUB_REF'],
    'sha': revision,
}).encode()
secret = os.environ['BOOKSTORE_DEPLOY_KEY']
if not secret:
    raise SystemExit('Configure o segredo de entrega da Bookstore.')
signature = hmac.new(secret.encode(), data, hashlib.sha256).hexdigest()
request = Request(base + '/update_server/', data=data, headers={
    'Content-Type': 'application/json',
    'X-Hub-Signature-256': 'sha256=' + signature,
})
try:
    with urlopen(request, timeout=90) as response:
        if json.load(response)['revision'] != revision:
            raise SystemExit('Revisão inesperada.')
except URLError as error:
    raise SystemExit(f'A entrega não foi aceita: {error.reason}') from None

for _ in range(20):
    try:
        with urlopen(base + '/healthz/', timeout=5) as response:
            if json.load(response).get('revision') == revision:
                print('Revisão confirmada no PythonAnywhere:', revision)
                break
    except (URLError, ValueError):
        pass
    time.sleep(3)
else:
    raise SystemExit('A revisão ainda não está ativa no endpoint de saúde.')
