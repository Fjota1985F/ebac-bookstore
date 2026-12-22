import hashlib
import hmac
import json
import logging
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from django.conf import settings
from django.http import Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parent.parent
SHA = re.compile(r'[0-9a-f]{40}')
REPOSITORY = 'Fjota1985F/ebac-bookstore'
BRANCH = 'DeployPA'
LIVE_HOST = 'fjota.pythonanywhere.com'


@require_GET
def health(request):
    return JsonResponse({'service': 'Bookstore', 'revision': settings.BOOKSTORE_REVISION})


def _run(*args):
    return subprocess.check_output(args, cwd=ROOT, timeout=55, text=True).strip()


@csrf_exempt
@require_POST
def deploy(request):
    secret = os.getenv('BOOKSTORE_DEPLOY_KEY')
    token = os.getenv('API_TOKEN')
    if not secret or not token:
        raise Http404
    if len(request.body) > 4096:
        return JsonResponse({'error': 'payload'}, status=400)
    expected = 'sha256=' + hmac.new(
        secret.encode(), request.body, hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(request.headers.get('X-Hub-Signature-256', ''), expected):
        return JsonResponse({'error': 'assinatura inválida'}, status=403)
    try:
        event = json.loads(request.body)
    except (UnicodeError, ValueError):
        return JsonResponse({'error': 'payload'}, status=400)
    if not isinstance(event, dict):
        return JsonResponse({'error': 'payload'}, status=400)
    revision = event.get('sha')
    if (event.get('repository') != REPOSITORY or event.get('ref') != f'refs/heads/{BRANCH}'
            or not isinstance(revision, str) or not SHA.fullmatch(revision)):
        return JsonResponse({'error': 'origem inválida'}, status=400)

    from fcntl import LOCK_EX, LOCK_NB, flock

    with (ROOT.parent / 'deploy.lock').open('a') as lock:
        try:
            flock(lock, LOCK_EX | LOCK_NB)
        except BlockingIOError:
            return JsonResponse({'error': 'deploy em andamento'}, status=409)
        try:
            _run('git', 'fetch', 'origin', BRANCH)
            if _run('git', 'rev-parse', 'FETCH_HEAD') != revision:
                return JsonResponse({'error': 'revisão superada'}, status=409)
            _run('git', 'merge', '--ff-only', revision)
            python = str(Path(os.environ['BOOKSTORE_VENV']) / 'bin/python')
            _run(python, 'manage.py', 'migrate', '--noinput')
            _run(python, 'manage.py', 'collectstatic', '--noinput')
            reload_request = urllib.request.Request(
                f'https://www.pythonanywhere.com/api/v0/user/fjota/webapps/{LIVE_HOST}/reload/',
                headers={'Authorization': f'Token {token}'},
                method='POST',
            )
            with urllib.request.urlopen(reload_request, timeout=15) as response:
                if response.status != 200:
                    raise RuntimeError(f'Reload retornou HTTP {response.status}')
        except Exception:
            logger.exception('Falha ao atualizar a Bookstore')
            return JsonResponse({'error': 'deploy falhou'}, status=503)
    return JsonResponse({'revision': revision})
