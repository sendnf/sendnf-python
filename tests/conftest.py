import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict

import pytest

# packages/python/tests -> raiz do repositório
REPO_ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="session")
def openapi() -> Dict[str, Any]:
    """O OpenAPI da API, gerado de apps/site/src/content/api-reference.ts por `bun scripts/openapi-json.ts`.

    Com `SENDNF_OPENAPI` (caminho de um arquivo JSON), lê o arquivo: é o caso do espelho público sendnf/sendnf-python,
    que traz o openapi.json atual na raiz.
    """
    arquivo = os.environ.get("SENDNF_OPENAPI")
    if arquivo:
        caminho = Path(arquivo)
        if not caminho.is_file():
            pytest.fail(f"SENDNF_OPENAPI aponta para {caminho}, que não existe.", pytrace=False)
        lido: Dict[str, Any] = json.loads(caminho.read_text(encoding="utf-8"))
        return lido
    script = REPO_ROOT / "scripts" / "openapi-json.ts"
    if not script.exists():
        pytest.fail(
            f"{script} não existe: o teste de contrato roda dentro do repositório do SendNF (packages/python).",
            pytrace=False,
        )
    bun = shutil.which("bun")
    if bun is None:
        pytest.fail(
            "bun não encontrado no PATH: o teste de contrato gera o OpenAPI com `bun scripts/openapi-json.ts` na raiz "
            "do repositório. Instale o bun (https://bun.sh) e rode `bun install --frozen-lockfile` na raiz.",
            pytrace=False,
        )
    result = subprocess.run(
        [bun, "scripts/openapi-json.ts"], cwd=REPO_ROOT, capture_output=True, text=True, encoding="utf-8", timeout=120
    )
    if result.returncode != 0:
        pytest.fail(
            "`bun scripts/openapi-json.ts` falhou (rodou `bun install --frozen-lockfile` na raiz?):\n" + result.stderr,
            pytrace=False,
        )
    document: Dict[str, Any] = json.loads(result.stdout)
    return document
