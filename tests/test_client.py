import json
from typing import Any, Callable, Dict, List

import httpx
import pytest

from sendnf import Line, NfseInput, SendNF, SendNFError, Taker
from sendnf.models import CompanyUpdateInput, FiscalDocument

ID = "0192f1c5-0a11-7e42-8b6d-1c9e4f2a7b30"

DOCUMENT: Dict[str, Any] = {
    "id": ID,
    "object": "nfse",
    "mode": "test",
    "company_id": "0192f1b0-6c2e-7d10-9a4e-5b8c3d2e1f00",
    "status": "authorized",
    "reference": "pedido-1042",
    "metadata": {},
    "series": "1",
    "number": 1042,
    "nfse_number": "1042",
    "access_key": None,
    "protocol": None,
    "verification_code": None,
    "route": "nacional",
    "simulation": False,
    "simulation_notice": None,
    "simulation_policy": "allow",
    "failure_code": None,
    "contingency": False,
    "total": 50000,
    "currency": "BRL",
    "taker": {"document": "52998224725", "name": "Maria Silva", "email": "maria@exemplo.com"},
    "items": [{"description": "Consultoria", "quantity": 1, "amount": 50000, "discount": 0}],
    "service": None,
    "competence_date": "2026-10-20",
    "blocked_reason": None,
    "cancel_denied_reason": None,
    "rejections": [],
    "rejection": None,
    "cancellation_reason": None,
    "cancellation": {
        "allowed": True,
        "deadline": None,
        "blocked_reason": None,
        "notice": "…",
        "substitution_allowed": True,
        "substitution_blocked_reason": None,
    },
    "substitutes_id": None,
    "substituted_by_id": None,
    "resent_from_id": None,
    "substitution_reason": None,
    "attempts": 1,
    "max_attempts": 5,
    "next_attempt_at": None,
    "last_error": None,
    "urls": {
        "pdf": f"https://api.sendnf.com/v1/documents/{ID}/pdf",
        "xml": None,
        "cancellation_xml": None,
        "public_query": None,
        "pdf_public": f"https://api.sendnf.com/v1/document-files/{ID}/pdf?exp=1&sig=x",
    },
    "authorized_at": "2026-10-20T14:32:05.000Z",
    "cancelled_at": None,
    "created_at": "2026-10-20T14:32:01.000Z",
    "updated_at": "2026-10-20T14:32:05.000Z",
}


def client(handler: Callable[[httpx.Request], httpx.Response], calls: List[httpx.Request], **options: Any) -> SendNF:
    def record(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return handler(request)

    return SendNF("nt_test_abc", http_client=httpx.Client(transport=httpx.MockTransport(record)), **options)


def test_chave_invalida_da_erro_na_hora() -> None:
    for chave in ["", "sk_test_1", "nt_1", "nt_prod_1"]:
        with pytest.raises(ValueError, match="nt_test_ ou nt_live_"):
            SendNF(chave)


def test_modo_pelo_prefixo_da_chave() -> None:
    assert SendNF("nt_test_1").mode == "test"
    assert SendNF("nt_live_1").mode == "live"


def test_headers_e_corpo() -> None:
    calls: List[httpx.Request] = []
    sendnf = client(lambda r: httpx.Response(200, json={"account_id": "a", "mode": "test", "role": "admin", "company_id": None}), calls)
    me = sendnf.me()
    assert me.role == "admin"
    request = calls[0]
    assert str(request.url) == "https://api.sendnf.com/v1/me"
    assert request.headers["authorization"] == "Bearer nt_test_abc"
    assert request.headers["accept"] == "application/json"
    assert "content-type" not in request.headers
    assert "idempotency-key" not in request.headers
    assert request.headers["user-agent"].startswith("sendnf-python/")


def test_base_url_sem_barra_final() -> None:
    calls: List[httpx.Request] = []
    sendnf = client(lambda r: httpx.Response(204), calls, base_url="https://api.exemplo.com/")
    sendnf.webhooks.remove("wh 1/2")
    assert calls[0].method == "DELETE"
    assert calls[0].url.raw_path == b"/v1/webhooks/wh%201%2F2"
    assert calls[0].url.host == "api.exemplo.com"


def test_emissao_com_idempotencia_e_wait() -> None:
    calls: List[httpx.Request] = []
    sendnf = client(lambda r: httpx.Response(201, json=DOCUMENT), calls)
    nota = sendnf.nfse.create(
        NfseInput(
            company_id="c1",
            taker=Taker(document="529.982.247-25", name="Maria Silva"),
            items=[Line(description="Consultoria", unit_amount=50000, quantity=2)],
        ),
        idempotency_key="pedido-1042",
        wait=25,
    )
    assert isinstance(nota, FiscalDocument)
    assert nota.status == "authorized"
    assert nota.urls.pdf_public is not None and nota.urls.pdf_public.startswith("https://")
    request = calls[0]
    assert request.method == "POST"
    assert request.url.path == "/v1/nfse"
    assert request.url.params["wait"] == "25"
    assert request.headers["idempotency-key"] == "pedido-1042"
    assert request.headers["content-type"] == "application/json"
    # só os campos informados; inteiro continua inteiro
    assert json.loads(request.content) == {
        "company_id": "c1",
        "taker": {"document": "529.982.247-25", "name": "Maria Silva"},
        "items": [{"description": "Consultoria", "unit_amount": 50000, "quantity": 2}],
    }
    assert b'"quantity":2}' in request.content


def test_wait_true_e_sem_wait() -> None:
    calls: List[httpx.Request] = []
    sendnf = client(lambda r: httpx.Response(201, json=DOCUMENT), calls)
    sendnf.nfce.create({"company_id": "c1", "items": []}, wait=True)
    sendnf.nfce.create({"company_id": "c1", "items": []})
    sendnf.nfce.create({"company_id": "c1", "items": []}, wait=False)
    assert calls[0].url.params["wait"] == "true"
    assert "wait" not in calls[1].url.params
    assert "wait" not in calls[2].url.params
    assert "idempotency-key" not in calls[1].headers


def test_none_informado_vira_null_e_modelo_dentro_de_dict() -> None:
    calls: List[httpx.Request] = []
    company = {"id": "c1", "cnpj": "11222333000181", "legal_name": "Exemplo", "external_id": None, "metadata": None}
    sendnf = client(lambda r: httpx.Response(200, json=company), calls)
    sendnf.companies.update("c1", CompanyUpdateInput(external_id=None))
    assert json.loads(calls[0].content) == {"external_id": None}
    sendnf.companies.update("c1", {"secrets": {"municipal_ws_password": "senha"}, "metadata": None})
    assert json.loads(calls[1].content) == {"secrets": {"municipal_ws_password": "senha"}, "metadata": None}


def test_filtros_da_lista_sem_none() -> None:
    calls: List[httpx.Request] = []
    sendnf = client(lambda r: httpx.Response(200, json={"data": [DOCUMENT], "total": 1, "limit": 20, "offset": 0}), calls)
    page = sendnf.documents.list(status="authorized", limit=20)
    assert page.total == 1 and page.data[0].id == ID
    assert dict(calls[0].url.params) == {"status": "authorized", "limit": "20"}


def test_campo_novo_da_api_nao_quebra() -> None:
    calls: List[httpx.Request] = []
    novo = dict(DOCUMENT, campo_novo={"x": 1}, urls=dict(DOCUMENT["urls"], outro_link="https://exemplo.com"))
    sendnf = client(lambda r: httpx.Response(200, json=novo), calls)
    nota = sendnf.documents.get(ID)
    assert nota.model_extra == {"campo_novo": {"x": 1}}
    assert nota.urls.model_extra == {"outro_link": "https://exemplo.com"}


def test_erro_da_api_vira_sendnferror() -> None:
    calls: List[httpx.Request] = []
    body = {"error": {"code": "invalid_request", "message": "Confira o corpo da requisição.", "field": "items"}}
    sendnf = client(lambda r: httpx.Response(400, json=body), calls)
    with pytest.raises(SendNFError) as caught:
        sendnf.nfse.preview({"company_id": "c1"})
    erro = caught.value
    assert (erro.status, erro.code, erro.message, erro.field) == (400, "invalid_request", "Confira o corpo da requisição.", "items")
    assert str(erro) == "Confira o corpo da requisição."


def test_erro_sem_json() -> None:
    calls: List[httpx.Request] = []
    sendnf = client(lambda r: httpx.Response(502, text="<html>Bad gateway</html>"), calls)
    with pytest.raises(SendNFError) as caught:
        sendnf.documents.get(ID)
    assert (caught.value.status, caught.value.code, caught.value.message, caught.value.field) == (502, "http_error", "HTTP 502", None)


def test_binarios() -> None:
    calls: List[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/pdf"):
            return httpx.Response(200, content=b"%PDF-1.7\x00\xff", headers={"Content-Type": "application/pdf"})
        if request.url.path == "/v1/usage.csv":
            return httpx.Response(200, content="empresa_id;cnpj\nç;1".encode("utf-8"), headers={"Content-Type": "text/csv"})
        return httpx.Response(200, content="<NFSe>ação</NFSe>".encode("utf-8"), headers={"Content-Type": "application/xml"})

    sendnf = client(handler, calls)
    assert sendnf.documents.pdf(ID) == b"%PDF-1.7\x00\xff"
    assert sendnf.documents.xml(ID) == "<NFSe>ação</NFSe>"
    assert sendnf.documents.cancellation_xml(ID) == "<NFSe>ação</NFSe>"
    assert sendnf.usage.csv(from_="2026-10") == "empresa_id;cnpj\nç;1"
    assert calls[0].headers["authorization"] == "Bearer nt_test_abc"
    assert calls[2].url.path == f"/v1/documents/{ID}/cancellation.xml"
    assert dict(calls[3].url.params) == {"from": "2026-10"}


def test_binario_com_erro() -> None:
    calls: List[httpx.Request] = []
    body = {"error": {"code": "not_found", "message": "Nota não encontrada."}}
    sendnf = client(lambda r: httpx.Response(404, json=body), calls)
    with pytest.raises(SendNFError) as caught:
        sendnf.documents.pdf(ID)
    assert (caught.value.status, caught.value.code, caught.value.field) == (404, "not_found", None)


def test_request_generico() -> None:
    calls: List[httpx.Request] = []
    sendnf = client(lambda r: httpx.Response(200, json={"data": []}), calls)
    assert sendnf.request("get", "/v1/recurring-invoices", query={"limit": 5, "ativo": True, "x": None}) == {"data": []}
    assert calls[0].method == "GET"
    assert dict(calls[0].url.params) == {"limit": "5", "ativo": "true"}
    sendnf.request("POST", "/v1/exports", {"kind": "xml"}, idempotency_key="exp-1")
    assert json.loads(calls[1].content) == {"kind": "xml"}
    assert calls[1].headers["idempotency-key"] == "exp-1"


def test_timeout_padrao_e_proprio() -> None:
    seen: List[Any] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.extensions["timeout"])
        return httpx.Response(204)

    SendNF("nt_test_1", http_client=httpx.Client(transport=httpx.MockTransport(handler))).webhooks.remove("w")
    SendNF("nt_test_1", timeout=5, http_client=httpx.Client(transport=httpx.MockTransport(handler))).webhooks.remove("w")
    assert seen[0]["read"] == 40.0
    assert seen[1]["read"] == 5


def test_import_invoice_texto_e_empresa() -> None:
    calls: List[httpx.Request] = []
    company = {"id": "c1", "cnpj": "11222333000181", "legal_name": "Exemplo", "external_id": None, "metadata": None}
    sendnf = client(lambda r: httpx.Response(200, json={"created": False, "applied": [], "company": company}), calls)
    sendnf.companies.import_invoice("<NFSe/>", "c1")
    sendnf.companies.import_invoice({"xml_base64": "PE5GU2UvPg=="})
    assert calls[0].url.path == "/v1/companies/c1/import-invoice"
    assert json.loads(calls[0].content) == {"xml": "<NFSe/>"}
    assert calls[1].url.path == "/v1/companies/import-invoice"


def test_context_manager_fecha_so_o_proprio_cliente() -> None:
    proprio = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(204)))
    with SendNF("nt_test_1", http_client=proprio) as sendnf:
        sendnf.webhooks.remove("w")
    assert not proprio.is_closed
    with SendNF("nt_test_1") as interno:
        pass
    assert interno._http.is_closed


def test_empresa_com_o_endereco_e_o_checklist_que_a_api_devolve() -> None:
    """A 0.1.0 exigia `uf` e `ibge_city_code` no endereço e `required_for` em lista: listar empresas dava erro."""
    empresa = {
        "id": "c1",
        "cnpj": "11222333000181",
        "legal_name": "Exemplo Serviços Ltda",
        "address": {"zip": "13560000", "city": "São Carlos", "state": "SP", "number": "100", "street": "Rua das Flores", "complement": "", "neighborhood": "Centro"},
        "readiness": {
            "nfse": {"ready": True, "missing": []},
            "nfce": {"ready": False, "missing": ["csc"]},
            "checklist": [{"key": "certificate", "ok": True, "required_for": "both", "message": "Certificado A1", "guide": None}],
        },
    }
    sendnf = client(lambda r: httpx.Response(200, json={"data": [empresa]}), [])
    lida = sendnf.companies.list(include="readiness").data[0]
    assert lida.address is not None and lida.address.state == "SP" and lida.address.uf is None
    assert lida.readiness is not None and lida.readiness.checklist[0].required_for == "both"
