"""Contrato do cliente Python com o OpenAPI da API (o mesmo de https://sendnf.com/openapi.json, gerado de
apps/site/src/content/api-reference.ts; o teste apps/api/src/__tests__/openapi-routes.test.ts garante que ele lista
exatamente as rotas da API). Espelha packages/sdk/src/contract.test.ts.

1. Rotas: cada método do cliente chama o método HTTP e o caminho de uma operação (pelo operationId), só com query e
   headers declarados nela; manda o corpo de exemplo do pedido e devolve a resposta de exemplo.
2. Cobertura: todo método público do cliente está na tabela abaixo; toda operação pública (sem security de sessão)
   está no cliente ou em FORA_DO_SDK, com o motivo. Rota nova na API reprova aqui até alguém decidir.
3. Tipos: o exemplo de cada resposta JSON valida no modelo pydantic do retorno do método, e as chaves do exemplo são
   exatamente os campos declarados do modelo, recursivamente nos modelos aninhados (campo obrigatório ausente no exemplo
   ou chave do exemplo sem campo no modelo reprova). O mesmo para o modelo de entrada com o corpo de exemplo do pedido.
"""

import json
import re
import typing
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Type

import httpx
import pytest
from pydantic import BaseModel

from sendnf import SendNF
from sendnf._client import _Namespace

ID = "0192f1c5-0a11-7e42-8b6d-1c9e4f2a7b30"


@dataclass
class Entry:
    sdk: str
    """Caminho do método no cliente (nfse.create, me)."""
    op: str
    """operationId no OpenAPI."""
    call: Callable[[SendNF, Any], Any]
    raw_response: bool = False
    """O retorno não é o JSON (PDF, XML, CSV, vazio) ou é outro recorte da mesma rota: o tipo da resposta não é conferido."""
    fake_response: Optional[Dict[str, Any]] = None
    """Resposta da rota falsa no lugar do exemplo do OpenAPI (só quando o OpenAPI não tem exemplo deste recorte)."""


# O OpenAPI só tem o exemplo de GET /v1/usage sem group_by (usage.current). Para usage.by_company (group_by=company),
# um relatório escrito à mão a partir do tipo UsageReport do SDK TypeScript, com dados fictícios.
USAGE_REPORT = {
    "object": "usage_report",
    "group_by": "company",
    "plan": {"key": "start", "name": "Start"},
    "period": {"from": "2026-10-01T03:00:00.000Z", "to": "2026-11-01T03:00:00.000Z"},
    "documents": {"used": 37, "included": 200, "overage": 0},
    "companies": {"used": 1, "active": 1, "limit": 3},
    "estimated_amount": 0,
    "data": [
        {
            "company_id": "0192f1b0-6c2e-7d10-9a4e-5b8c3d2e1f00",
            "external_id": "lojista-8812",
            "cnpj": "11222333000181",
            "name": "Exemplo",
            "deleted": False,
            "active": True,
            "authorized": 37,
            "documents": {
                "total": 37,
                "by_kind": {"nfse": 37, "nfce": 0},
                "by_status": {"authorized": 37},
                "by_environment": {"production": 37, "homologation": 0},
            },
            "estimated_amount": 0,
        }
    ],
}

# O corpo de exemplo do OpenAPI entra como `b` (nas rotas que têm corpo).
ENTRIES: List[Entry] = [
    Entry("me", "me", lambda s, b: s.me()),
    Entry("nfse.preview", "preview-nfse", lambda s, b: s.nfse.preview(b)),
    Entry("nfse.create", "issue-nfse", lambda s, b: s.nfse.create(b, idempotency_key="pedido-1042", wait=25)),
    Entry("nfce.preview", "preview-nfce", lambda s, b: s.nfce.preview(b)),
    Entry("nfce.create", "issue-nfce", lambda s, b: s.nfce.create(b, idempotency_key="venda-77", wait=25)),
    Entry("nfe.preview", "preview-nfe", lambda s, b: s.nfe.preview(b)),
    Entry("nfe.create", "issue-nfe", lambda s, b: s.nfe.create(b, idempotency_key="pedido-5501", wait=25)),
    Entry("nfe.correct", "correct-nfe", lambda s, b: s.nfe.correct(ID, b)),
    Entry(
        "documents.list",
        "list-documents",
        lambda s, b: s.documents.list(
            company_id=ID,
            company_external_id="lojista-8812",
            status="authorized",
            kind="nfse",
            reference="pedido-1042",
            created_from="2026-10-01",
            created_to="2026-11-01",
            limit=20,
            offset=0,
        ),
    ),
    Entry("documents.get", "get-document", lambda s, b: s.documents.get(ID)),
    Entry("documents.events", "document-events", lambda s, b: s.documents.events(ID)),
    Entry("documents.cancel", "document-cancel", lambda s, b: s.documents.cancel(ID, b)),
    Entry("documents.substitution", "document-substitution", lambda s, b: s.documents.substitution(ID)),
    Entry(
        "documents.substitute",
        "document-substitute",
        lambda s, b: s.documents.substitute(ID, b, idempotency_key="troca-1042", wait=25),
    ),
    Entry("documents.retry", "document-retry", lambda s, b: s.documents.retry(ID)),
    Entry("documents.pdf", "document-pdf", lambda s, b: s.documents.pdf(ID), raw_response=True),
    Entry("documents.xml", "document-xml", lambda s, b: s.documents.xml(ID), raw_response=True),
    Entry("documents.cancellation_xml", "cancellation-xml", lambda s, b: s.documents.cancellation_xml(ID), raw_response=True),
    Entry("companies.lookup", "lookup-cnpj", lambda s, b: s.companies.lookup("11222333000181")),
    Entry("companies.create", "create-company", lambda s, b: s.companies.create(b)),
    Entry("companies.list", "list-companies", lambda s, b: s.companies.list(external_id="lojista-8812", include="readiness")),
    Entry("companies.get", "get-company", lambda s, b: s.companies.get(ID)),
    Entry("companies.get_by_external_id", "company-by-external-id", lambda s, b: s.companies.get_by_external_id("lojista-8812")),
    Entry("companies.update", "update-company", lambda s, b: s.companies.update(ID, b)),
    Entry("companies.upload_certificate", "upload-certificate", lambda s, b: s.companies.upload_certificate(ID, b)),
    Entry("companies.readiness", "company-readiness", lambda s, b: s.companies.readiness(ID)),
    Entry("companies.takers", "company-takers", lambda s, b: s.companies.takers(ID, q="maria", limit=10)),
    Entry("companies.save_takers", "save-company-takers", lambda s, b: s.companies.save_takers(ID, b)),
    Entry("companies.delete_taker", "delete-company-taker", lambda s, b: s.companies.delete_taker(ID, "52998224725")),
    Entry("companies.import_invoice", "import-invoice", lambda s, b: s.companies.import_invoice(b)),
    Entry("companies.import_invoice", "import-invoice-company", lambda s, b: s.companies.import_invoice(b, ID)),
    Entry("companies.create_onboarding_link", "create-onboarding-link", lambda s, b: s.companies.create_onboarding_link(ID, b)),
    Entry("go_live.status", "go-live-status", lambda s, b: s.go_live.status()),
    Entry("webhooks.list", "list-webhooks", lambda s, b: s.webhooks.list()),
    Entry("webhooks.create", "create-webhook", lambda s, b: s.webhooks.create(b)),
    Entry("webhooks.remove", "delete-webhook", lambda s, b: s.webhooks.remove(ID), raw_response=True),
    Entry("webhooks.deliveries", "webhook-deliveries", lambda s, b: s.webhooks.deliveries(ID)),
    Entry("webhooks.redeliver", "redeliver-webhook", lambda s, b: s.webhooks.redeliver(ID)),
    Entry("webhooks.test", "test-webhook", lambda s, b: s.webhooks.test()),
    Entry("branding.get", "get-branding", lambda s, b: s.branding.get()),
    Entry("branding.update", "update-branding", lambda s, b: s.branding.update(b)),
    Entry("branding.setup_domain", "setup-domain", lambda s, b: s.branding.setup_domain(b["domain"])),
    Entry("branding.verify_domain", "verify-domain", lambda s, b: s.branding.verify_domain()),
    Entry("branding.remove_domain", "remove-domain", lambda s, b: s.branding.remove_domain()),
    Entry("usage.current", "usage", lambda s, b: s.usage.current()),
    # O exemplo da rota /v1/usage é o do mês corrente (usage.current); o relatório por empresa não tem exemplo próprio.
    Entry(
        "usage.by_company",
        "usage",
        lambda s, b: s.usage.by_company(from_="2026-10", to="2026-11"),
        raw_response=True,
        fake_response=USAGE_REPORT,
    ),
    Entry("usage.csv", "usage-csv", lambda s, b: s.usage.csv(from_="2026-10", to="2026-11"), raw_response=True),
    Entry("service_codes.search", "service-codes-search", lambda s, b: s.service_codes.search("consultoria", limit=10)),
]

# Métodos do cliente sem operação no OpenAPI público, com o motivo.
SDK_SEM_OPENAPI: Dict[str, str] = {
    "nfeabi.preview": "NF-e ABI desligada por padrão (só contas liberadas); fica fora da referência pública até haver nota autorizada (docs/nfe-abi.md)",
    "nfeabi.create": "idem nfeabi.preview",
    "request": "chamada genérica para qualquer rota da API (escape para o que o cliente ainda não embrulha)",
    "close": "fecha as conexões HTTP do cliente; não chama a API",
}

# Métodos com corpo de pedido que não recebem um modelo de entrada.
SEM_MODELO_DE_ENTRADA: Dict[str, str] = {
    "branding.setup_domain": "recebe só o domínio (str) e monta {\"domain\": ...}",
}

# Operações públicas (chave ou sem login) que o cliente não embrulha, com o motivo (a mesma lista do SDK TypeScript).
# Use sendnf.request(...) para elas.
FORA_DO_SDK: Dict[str, str] = {
    "create-companies-batch": "cadastro em lote: raro em integração; request()",
    "delete-certificate": "remoção do A1: ação de painel; request()",
    "list-proxy-certificates": "certificado de procurador (escritório contábil): request()",
    "upload-proxy-certificate": "idem",
    "link-proxy-certificate": "idem",
    "unlink-proxy-certificate": "idem",
    "renew-proxy-certificate": "idem",
    "delete-proxy-certificate": "idem",
    "list-service-settings": "configuração de serviço por empresa: request()",
    "save-service-setting": "idem",
    "delete-service-setting": "idem",
    "list-fiscal-situations": "perfil fiscal por situação: a empresa confirma uma vez, quando a NF-e para com 422 fiscal_situation_unconfirmed (painel ou request())",
    "confirm-fiscal-situation": "idem",
    "get-ibs-cbs-codes": "NBS e cClassTrib sugeridas pelo Anexo VIII: a empresa confirma uma vez por código de serviço (painel ou request())",
    "list-ibs-cbs-confirmations": "idem",
    "confirm-ibs-cbs-code": "idem",
    "read-invoice": "leitura de XML avulso: request()",
    "lookup-cep": "consulta auxiliar do painel: request()",
    "lookup-taker": "idem",
    "lookup-cities": "idem",
    "lookup-city": "idem",
    "document-file-pdf": "link assinado, abre sem chave (urls.pdf_public da nota)",
    "document-file-xml": "link assinado, abre sem chave (urls.xml_public da nota)",
    "create-export": "exportação de XML/PDF em lote: request()",
    "revoke-export-links": "idem",
    "export-accesses": "idem",
    "list-exports": "idem",
    "get-export": "idem",
    "download-export": "idem",
    "export-file": "link assinado da exportação, abre sem chave",
    "batch-template": "emissão por planilha (CSV/XLSX), feita no painel: request()",
    "batch-preview": "idem",
    "create-batch": "idem",
    "list-batches": "idem",
    "get-batch": "idem",
    "get-batch-rows": "idem",
    "release-batch": "idem",
    "get-batch-return": "idem",
    "document-archive": "tirar nota recusada da lista: ação de painel; request()",
    "document-interrupt": "idem",
    "document-draft": "rascunho para reemitir no painel: request()",
    "list-approvals": "aprovação humana: o aprovador decide no painel ou pelo link; request()",
    "get-approval": "idem",
    "approval-preview-pdf": "idem",
    "approve-approval": "idem",
    "reject-approval": "idem",
    "list-approvers": "idem",
    "get-company-approval": "idem",
    "replace-branding": "branding.update (PATCH) cobre; PUT troca tudo: request()",
    "create-share-link": "link para o contador: request()",
    "list-share-links": "idem",
    "revoke-share-link": "idem",
    "share-link-accesses": "idem",
    "service-code": "consulta auxiliar (service_codes.search acha o código): request()",
    "nbs": "idem",
    "guides": "guias do que fazer quando falta um dado: vêm junto do problema (problem.guide)",
    "guide": "idem",
    "plans": "planos: consulta do site, não de integração",
    "city-coverage": "cobertura por cidade: consulta do site; request()",
    "validate-dps": "validador público do XML da DPS: request()",
    "create-recurring-invoice": "nota agendada: request()",
    "list-recurring-invoices": "idem",
    "get-recurring-invoice": "idem",
    "pause-recurring-invoice": "idem",
    "resume-recurring-invoice": "idem",
    "cancel-recurring-invoice": "idem",
}

_NO_BODY = object()
# Headers que o httpx põe sozinho ou que valem para toda rota.
_TRANSPORT_HEADERS = {"authorization", "accept", "content-type", "user-agent", "host", "accept-encoding", "connection", "content-length"}


@dataclass
class Operation:
    id: str
    method: str
    path: str
    params: Set[Tuple[str, str]]
    body: Any
    status: int
    content_type: Optional[str]
    example: Any
    panel: bool


def operations(openapi: Dict[str, Any]) -> Dict[str, Operation]:
    out: Dict[str, Operation] = {}
    for path, item in openapi["paths"].items():
        for method, op in item.items():
            if method not in ("get", "post", "put", "patch", "delete"):
                continue
            body = _NO_BODY
            if "requestBody" in op:
                body = op["requestBody"]["content"]["application/json"]["example"]
            code = next(code for code in op["responses"] if code != "default")
            content = op["responses"][code].get("content") or {}
            content_type = next(iter(content), None)
            out[op["operationId"]] = Operation(
                id=op["operationId"],
                method=method.upper(),
                path=path,
                params={(p["in"], p["name"].lower()) for p in op.get("parameters", [])},
                body=body,
                status=int(code),
                content_type=content_type,
                example=content[content_type].get("example") if content_type else None,
                panel=any("session" in requirement for requirement in op.get("security") or []),
            )
    return out


def path_regex(template: str) -> "re.Pattern[str]":
    return re.compile("^" + re.sub(r"\\\{\w+\\\}", "[^/]+", re.escape(template)) + "$")


def resolve(client: SendNF, name: str) -> Any:
    target: Any = client
    for part in name.split("."):
        target = getattr(target, part)
    return target


def client_methods(client: SendNF) -> List[str]:
    """Todos os métodos públicos: dos namespaces (nfse.create) e da classe (me)."""
    out: List[str] = []
    for attr in vars(client):
        value = getattr(client, attr)
        if isinstance(value, _Namespace):
            out += [f"{attr}.{name}" for name in dir(value) if not name.startswith("_") and callable(getattr(value, name))]
    for name, value in vars(SendNF).items():
        if not name.startswith("_") and callable(value) and not isinstance(value, (property, staticmethod)):
            out.append(name)
    return sorted(out)


def models_in(tp: Any) -> List[Type[BaseModel]]:
    """Modelos pydantic dentro de uma anotação (Union[NfseInput, Mapping], Optional[...])."""
    if isinstance(tp, type) and issubclass(tp, BaseModel):
        return [tp]
    return [model for arg in typing.get_args(tp) for model in models_in(arg)]


def input_model(method: Any) -> Optional[Type[BaseModel]]:
    hints = typing.get_type_hints(method)
    hints.pop("return", None)
    for annotation in hints.values():
        found = models_in(annotation)
        if found:
            return found[0]
    return None


def return_model(method: Any) -> Optional[Type[BaseModel]]:
    tp = typing.get_type_hints(method).get("return")
    return tp if isinstance(tp, type) and issubclass(tp, BaseModel) else None


def divergences(tp: Any, value: Any, path: str) -> List[str]:
    """Chave do exemplo sem campo no modelo e campo obrigatório ausente no exemplo, recursivamente."""
    origin = typing.get_origin(tp)
    if origin is typing.Union:
        if value is None:
            return []
        args = [arg for arg in typing.get_args(tp) if arg is not type(None)]
        if isinstance(value, dict):
            found = [arg for arg in args if models_in(arg) and not typing.get_origin(arg)]
            return divergences(found[0], value, path) if found else []
        if isinstance(value, list):
            lists = [arg for arg in args if typing.get_origin(arg) is list]
            return divergences(lists[0], value, path) if lists else []
        return []
    if origin is list:
        (item,) = typing.get_args(tp)
        return [d for index, element in enumerate(value or []) for d in divergences(item, element, f"{path}[{index}]")]
    if isinstance(tp, type) and issubclass(tp, BaseModel) and isinstance(value, dict):
        fields = {(field.alias or name): field for name, field in tp.model_fields.items()}
        out = [f"{path}.{key}: chave do exemplo sem campo em {tp.__name__}" for key in value if key not in fields]
        out += [
            f"{path}.{key}: campo obrigatório de {tp.__name__} ausente no exemplo"
            for key, field in fields.items()
            if field.is_required() and key not in value
        ]
        for key, element in value.items():
            if key in fields:
                out += divergences(fields[key].annotation, element, f"{path}.{key}")
        return out
    return []


def fake_client(op: Operation, calls: List[httpx.Request], fake_response: Optional[Dict[str, Any]] = None) -> SendNF:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if fake_response is not None:
            return httpx.Response(op.status, json=fake_response)
        if op.content_type is None:
            return httpx.Response(204)
        if op.content_type == "application/json":
            return httpx.Response(op.status, json=op.example)
        return httpx.Response(op.status, content="conteúdo".encode("utf-8"), headers={"Content-Type": op.content_type})

    return SendNF(
        "nt_test_contrato",
        base_url="https://api.sendnf.test",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )


@pytest.fixture(scope="module")
def ops(openapi: Dict[str, Any]) -> Dict[str, Operation]:
    return operations(openapi)


def op_of(ops: Dict[str, Operation], op_id: str) -> Operation:
    if op_id not in ops:
        pytest.fail(f"operação {op_id} não existe no OpenAPI", pytrace=False)
    return ops[op_id]


def test_cobertura(ops: Dict[str, Operation]) -> None:
    methods = client_methods(SendNF("nt_test_x"))
    covered = {entry.sdk for entry in ENTRIES} | set(SDK_SEM_OPENAPI)
    assert [name for name in methods if name not in covered] == [], "método público sem linha no contrato"
    assert sorted(name for name in covered if name not in methods) == [], "linha do contrato sem método no cliente"

    in_sdk = {entry.op for entry in ENTRIES}
    public = [op.id for op in ops.values() if not op.panel]
    assert [op_id for op_id in public if op_id not in in_sdk and op_id not in FORA_DO_SDK] == [], (
        "operação pública sem decisão: embrulhe no cliente ou ponha em FORA_DO_SDK com o motivo"
    )
    stale = [op_id for op_id in FORA_DO_SDK if op_id not in ops or op_id in in_sdk or ops[op_id].panel]
    assert stale == [], "FORA_DO_SDK com operação que não existe, já está no cliente ou é do painel"
    assert [entry.sdk for entry in ENTRIES if op_of(ops, entry.op).panel] == [], "método do cliente numa rota de painel"


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: f"{entry.sdk}<->{entry.op}")
def test_rota(entry: Entry, ops: Dict[str, Operation]) -> None:
    op = op_of(ops, entry.op)
    bodies: List[Any] = [None if op.body is _NO_BODY else op.body]
    model = input_model(resolve(SendNF("nt_test_x"), entry.sdk))
    if op.body is not _NO_BODY and model is not None:
        bodies.append(model.model_validate(op.body))  # o mesmo corpo como modelo: tem de sair igual

    for body in bodies:
        calls: List[httpx.Request] = []
        result = entry.call(fake_client(op, calls, entry.fake_response), body)
        assert len(calls) == 1
        request = calls[0]
        assert (request.method, bool(path_regex(op.path).match(request.url.path))) == (op.method, True), request.url.path

        query = [key for key, _ in request.url.params.multi_items() if ("query", key.lower()) not in op.params]
        assert query == [], "query não declarada no OpenAPI"
        headers = [
            name
            for name in request.headers.keys()
            if name.lower() not in _TRANSPORT_HEADERS and ("header", name.lower()) not in op.params
        ]
        assert headers == [], "header não declarado no OpenAPI"

        if op.body is _NO_BODY:
            assert request.content == b"", "corpo numa rota sem corpo"
        else:
            assert json.loads(request.content) == op.body

        if entry.fake_response is not None:
            assert isinstance(result, BaseModel)
            assert result.model_dump(mode="json", by_alias=True, exclude_unset=True) == entry.fake_response
        elif op.content_type == "application/json" and not entry.raw_response:
            assert isinstance(result, BaseModel)
            assert result.model_dump(mode="json", by_alias=True, exclude_unset=True) == op.example


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: f"{entry.sdk}<->{entry.op}")
def test_tipos(entry: Entry, ops: Dict[str, Operation]) -> None:
    op = op_of(ops, entry.op)
    method = resolve(SendNF("nt_test_x"), entry.sdk)
    problems: List[str] = []

    if op.body is not _NO_BODY:
        model = input_model(method)
        if model is None:
            assert entry.sdk in SEM_MODELO_DE_ENTRADA, f"{entry.sdk} recebe corpo sem modelo de entrada"
        else:
            model.model_validate(op.body)
            problems += divergences(model, op.body, f"pedido({model.__name__})")

    if entry.fake_response is not None:
        model = return_model(method)
        assert model is not None
        problems += divergences(model, entry.fake_response, f"resposta_escrita_a_mao({model.__name__})")
    elif op.content_type == "application/json" and not entry.raw_response:
        model = return_model(method)
        assert model is not None, f"{entry.sdk} devolve JSON sem modelo pydantic"
        model.model_validate(op.example)
        problems += divergences(model, op.example, f"resposta({model.__name__})")

    assert problems == []


def test_a_conferencia_de_chaves_pega_divergencia() -> None:
    """A conferência dos tipos não pode passar em branco: chave a mais e campo obrigatório a menos, em qualquer nível."""
    from sendnf.models import FiscalDocument, NfseInput

    assert divergences(NfseInput, {"company_id": "x", "taker": {"name": "Maria Silva", "cpf": "1"}}, "p") == [
        "p.taker.cpf: chave do exemplo sem campo em Taker"
    ]
    assert divergences(NfseInput, {"items": [{"description": "a", "unit_amount": 1}, {"unit_amount": 2}]}, "p") == [
        "p.company_id: campo obrigatório de NfseInput ausente no exemplo",
        "p.items[1].description: campo obrigatório de Line ausente no exemplo",
    ]
    assert "r.urls: campo obrigatório de FiscalDocument ausente no exemplo" in divergences(FiscalDocument, {}, "r")
