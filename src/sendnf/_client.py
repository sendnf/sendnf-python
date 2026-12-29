import json
from typing import Any, Dict, Mapping, Optional, Type, TypeVar, Union
from urllib.parse import quote

import httpx
from pydantic import BaseModel

from ._errors import SendNFError
from ._version import __version__
from .models import (
    Assessment,
    Branding,
    BrandingInput,
    CancelInput,
    CancelResult,
    CertificateInfo,
    CertificateInput,
    CnpjLookup,
    Company,
    CompanyCreateInput,
    CompanyList,
    CompanyTakers,
    SaveTakersInput,
    SaveTakersResult,
    CompanyUpdateInput,
    CreatedWebhook,
    DocumentEvents,
    DocumentKind,
    DocumentList,
    FiscalDocument,
    GoLiveSummary,
    ImportInvoiceInput,
    ImportInvoiceResult,
    Me,
    NfceInput,
    NfeAbiInput,
    NfeCorrection,
    NfeCorrectionInput,
    NfeInput,
    NfseInput,
    OnboardingLink,
    OnboardingLinkInput,
    Readiness,
    RedeliverResult,
    RetryResult,
    ServiceCodeSearch,
    SubstituteResult,
    Substitution,
    SubstitutionInput,
    UsageReport,
    UsageSummary,
    WebhookDeliveryList,
    WebhookEndpointList,
    WebhookInput,
    WebhookTestResult,
)

__all__ = ["SendNF", "DEFAULT_BASE_URL", "DEFAULT_TIMEOUT"]

DEFAULT_BASE_URL = "https://api.sendnf.com"
DEFAULT_TIMEOUT = 40.0

M = TypeVar("M", bound=BaseModel)
Body = Union[BaseModel, Mapping[str, Any]]
QueryValue = Union[str, int, float, bool, None]
Wait = Union[bool, int, None]


def _jsonable(value: Any) -> Any:
    """Modelos viram dict só com os campos informados (um None informado vira null); dicts e listas, por dentro."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", by_alias=True, exclude_unset=True)
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return value


def _seg(value: str) -> str:
    """Um segmento do caminho, como o encodeURIComponent do SDK TypeScript."""
    return quote(str(value), safe="-_.!~*'()")


def _query_value(value: Union[str, int, float, bool]) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _wait(wait: Wait) -> Optional[Union[bool, int]]:
    # wait=True: até ~25 s; wait=10: 10 s; None ou False: responde na hora (status pending).
    return None if wait is None or wait is False else wait


class _Namespace:
    def __init__(self, client: "SendNF") -> None:
        self._client = client


class _Nfse(_Namespace):
    def preview(self, input: Union[NfseInput, Mapping[str, Any]]) -> Assessment:
        """Monta, assina e valida a NFS-e no layout oficial sem transmitir."""
        return self._client._call(Assessment, "POST", "/v1/nfse/preview", input)

    def create(
        self, input: Union[NfseInput, Mapping[str, Any]], *, idempotency_key: Optional[str] = None, wait: Wait = None
    ) -> FiscalDocument:
        """Emite a NFS-e. ``wait`` (segundos, ou True para ~25 s) espera o resultado; ``idempotency_key`` evita nota dupla."""
        return self._client._call(
            FiscalDocument, "POST", "/v1/nfse", input, query={"wait": _wait(wait)}, idempotency_key=idempotency_key
        )


class _Nfce(_Namespace):
    def preview(self, input: Union[NfceInput, Mapping[str, Any]]) -> Assessment:
        return self._client._call(Assessment, "POST", "/v1/nfce/preview", input)

    def create(
        self, input: Union[NfceInput, Mapping[str, Any]], *, idempotency_key: Optional[str] = None, wait: Wait = None
    ) -> FiscalDocument:
        return self._client._call(
            FiscalDocument, "POST", "/v1/nfce", input, query={"wait": _wait(wait)}, idempotency_key=idempotency_key
        )


class _Nfe(_Namespace):
    """NF-e modelo 55 (venda de mercadoria para empresa ou pessoa, entrada, devolução)."""

    def preview(self, input: Union[NfeInput, Mapping[str, Any]]) -> Assessment:
        return self._client._call(Assessment, "POST", "/v1/nfe/preview", input)

    def create(
        self, input: Union[NfeInput, Mapping[str, Any]], *, idempotency_key: Optional[str] = None, wait: Wait = None
    ) -> FiscalDocument:
        return self._client._call(
            FiscalDocument, "POST", "/v1/nfe", input, query={"wait": _wait(wait)}, idempotency_key=idempotency_key
        )

    def correct(self, id: str, input: Union[NfeCorrectionInput, Mapping[str, Any]]) -> NfeCorrection:
        """Carta de correção (CC-e) de uma NF-e autorizada. Não vale para valor, destinatário, data nem quantidade."""
        return self._client._call(NfeCorrection, "POST", f"/v1/documents/{_seg(id)}/correction", input)


class _NfeAbi(_Namespace):
    """NF-e ABI (modelo 77): venda de imóvel. Só contas liberadas (as demais recebem 404)."""

    def preview(self, input: Union[NfeAbiInput, Mapping[str, Any]]) -> Assessment:
        return self._client._call(Assessment, "POST", "/v1/nfeabi/preview", input)

    def create(
        self, input: Union[NfeAbiInput, Mapping[str, Any]], *, idempotency_key: Optional[str] = None, wait: Wait = None
    ) -> FiscalDocument:
        return self._client._call(
            FiscalDocument, "POST", "/v1/nfeabi", input, query={"wait": _wait(wait)}, idempotency_key=idempotency_key
        )


class _Documents(_Namespace):
    def get(self, id: str) -> FiscalDocument:
        return self._client._call(FiscalDocument, "GET", f"/v1/documents/{_seg(id)}")

    def events(self, id: str) -> DocumentEvents:
        """Linha do tempo da nota (criada, enviada, autorizada, recusada, cancelada...)."""
        return self._client._call(DocumentEvents, "GET", f"/v1/documents/{_seg(id)}/events")

    def cancel(self, id: str, input: Union[CancelInput, Mapping[str, Any]]) -> CancelResult:
        return self._client._call(CancelResult, "POST", f"/v1/documents/{_seg(id)}/cancel", input)

    def substitution(self, id: str) -> Substitution:
        """Se a NFS-e pode ser corrigida por substituição, e o corpo preenchido a partir da original."""
        return self._client._call(Substitution, "GET", f"/v1/documents/{_seg(id)}/substitution")

    def substitute(
        self,
        id: str,
        input: Union[SubstitutionInput, Mapping[str, Any]],
        *,
        idempotency_key: Optional[str] = None,
        wait: Wait = None,
    ) -> SubstituteResult:
        """Emite a substituta; a original é cancelada por substituição quando a nova é autorizada."""
        return self._client._call(
            SubstituteResult,
            "POST",
            f"/v1/documents/{_seg(id)}/substitute",
            input,
            query={"wait": _wait(wait)},
            idempotency_key=idempotency_key,
        )

    def retry(self, id: str) -> RetryResult:
        """Transmite agora uma nota pending, blocked ou failed e espera até ~25 s; nota já resolvida volta como está."""
        return self._client._call(RetryResult, "POST", f"/v1/documents/{_seg(id)}/retry")

    def pdf(self, id: str) -> bytes:
        """PDF da nota (pede a chave). Para entregar a uma pessoa, use ``urls.pdf_public``."""
        return self._client._binary(f"/v1/documents/{_seg(id)}/pdf")

    def xml(self, id: str) -> str:
        return self._client._binary(f"/v1/documents/{_seg(id)}/xml").decode("utf-8")

    def cancellation_xml(self, id: str) -> str:
        return self._client._binary(f"/v1/documents/{_seg(id)}/cancellation.xml").decode("utf-8")

    def list(
        self,
        *,
        company_id: Optional[str] = None,
        company_external_id: Optional[str] = None,
        status: Optional[str] = None,
        kind: Optional[DocumentKind] = None,
        reference: Optional[str] = None,
        created_from: Optional[str] = None,
        created_to: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> DocumentList:
        """Notas, mais recentes primeiro. Datas AAAA-MM-DD; ``status`` também aceita ``pending_approval``."""
        query: Dict[str, QueryValue] = {
            "company_id": company_id,
            "company_external_id": company_external_id,
            "status": status,
            "kind": kind,
            "reference": reference,
            "created_from": created_from,
            "created_to": created_to,
            "limit": limit,
            "offset": offset,
        }
        return self._client._call(DocumentList, "GET", "/v1/documents", query=query)


class _Companies(_Namespace):
    def lookup(self, cnpj: str) -> CnpjLookup:
        """Dados públicos do CNPJ na Receita e o sistema de NFS-e da cidade, antes de cadastrar."""
        return self._client._call(CnpjLookup, "GET", f"/v1/lookup/cnpj/{_seg(cnpj)}")

    def create(self, input: Union[CompanyCreateInput, Mapping[str, Any]]) -> Company:
        return self._client._call(Company, "POST", "/v1/companies", input)

    def get(self, id: str) -> Company:
        return self._client._call(Company, "GET", f"/v1/companies/{_seg(id)}")

    def get_by_external_id(self, external_id: str) -> Company:
        """A empresa pelo id dela no seu sistema (external_id)."""
        return self._client._call(Company, "GET", f"/v1/companies/by-external-id/{_seg(external_id)}")

    def update(self, id: str, input: Union[CompanyUpdateInput, Mapping[str, Any]]) -> Company:
        return self._client._call(Company, "PATCH", f"/v1/companies/{_seg(id)}", input)

    def upload_certificate(self, id: str, input: Union[CertificateInput, Mapping[str, Any]]) -> CertificateInfo:
        """Certificado A1: o .pfx em base64 e a senha."""
        return self._client._call(CertificateInfo, "PUT", f"/v1/companies/{_seg(id)}/certificate", input)

    def readiness(self, id: str) -> Readiness:
        """O que ainda falta para emitir NFS-e e NFC-e, com guias."""
        return self._client._call(Readiness, "GET", f"/v1/companies/{_seg(id)}/readiness")

    def takers(self, id: str, *, q: Optional[str] = None, limit: Optional[int] = None) -> CompanyTakers:
        """Clientes (tomadores) das notas da empresa, mais recentes primeiro: pelo começo do CPF/CNPJ ou parte do nome."""
        return self._client._call(CompanyTakers, "GET", f"/v1/companies/{_seg(id)}/takers", query={"q": q, "limit": limit})

    def save_takers(self, id: str, input: Union[SaveTakersInput, Mapping[str, Any]]) -> SaveTakersResult:
        """Cadastra clientes antes da primeira nota (até 50): só o CNPJ basta; CPF precisa do nome."""
        return self._client._call(SaveTakersResult, "POST", f"/v1/companies/{_seg(id)}/takers", input)

    def delete_taker(self, id: str, document: str) -> None:
        """Tira o cliente do cadastro. As notas já emitidas não mudam."""
        self._client.request("DELETE", f"/v1/companies/{_seg(id)}/takers/{_seg(document)}")

    def import_invoice(
        self, input: Union[str, ImportInvoiceInput, Mapping[str, Any]], company_id: Optional[str] = None
    ) -> ImportInvoiceResult:
        """Cria (sem ``company_id``) ou completa (com ``company_id``) uma empresa a partir do XML de uma nota já emitida.

        ``input``: o XML em texto, ou ``{"xml": ...}`` / ``{"xml_base64": ...}``.
        """
        body: Body = {"xml": input} if isinstance(input, str) else input
        path = f"/v1/companies/{_seg(company_id)}/import-invoice" if company_id else "/v1/companies/import-invoice"
        return self._client._call(ImportInvoiceResult, "POST", path, body)

    def create_onboarding_link(
        self, id: str, input: Optional[Union[OnboardingLinkInput, Mapping[str, Any]]] = None
    ) -> OnboardingLink:
        """Link curto (24 h por padrão, até 7 dias) da página onde o lojista completa o cadastro."""
        return self._client._call(OnboardingLink, "POST", f"/v1/companies/{_seg(id)}/onboarding-links", input or {})

    def list(self, *, external_id: Optional[str] = None, include: Optional[str] = None) -> CompanyList:
        """Empresas da conta (com chave restrita, só a dela). ``include="readiness"`` traz o checklist de cada uma."""
        return self._client._call(
            CompanyList, "GET", "/v1/companies", query={"external_id": external_id, "include": include}
        )


class _GoLive(_Namespace):
    def status(self) -> GoLiveSummary:
        """Por empresa: se a nota de teste passou, o que falta e se as notas reais já estão ligadas (no painel)."""
        return self._client._call(GoLiveSummary, "GET", "/v1/go-live")


class _Webhooks(_Namespace):
    """Endpoints de webhook do modo da chave (só chaves da conta toda)."""

    def create(self, input: Union[WebhookInput, Mapping[str, Any]]) -> CreatedWebhook:
        """O segredo de assinatura só volta aqui."""
        return self._client._call(CreatedWebhook, "POST", "/v1/webhooks", input)

    def remove(self, id: str) -> None:
        self._client.request("DELETE", f"/v1/webhooks/{_seg(id)}")

    def deliveries(self, id: str) -> WebhookDeliveryList:
        return self._client._call(WebhookDeliveryList, "GET", f"/v1/webhooks/{_seg(id)}/deliveries")

    def redeliver(self, delivery_id: str) -> RedeliverResult:
        return self._client._call(RedeliverResult, "POST", f"/v1/webhooks/deliveries/{_seg(delivery_id)}/redeliver")

    def test(self) -> WebhookTestResult:
        """Envia um document.authorized de teste a cada endpoint do modo."""
        return self._client._call(WebhookTestResult, "POST", "/v1/webhooks/test")

    def list(self) -> WebhookEndpointList:
        return self._client._call(WebhookEndpointList, "GET", "/v1/webhooks")


class _Branding(_Namespace):
    """Whitelabel: marca, domínio de envio e origens que podem embutir a página de cadastro."""

    def get(self) -> Branding:
        return self._client._call(Branding, "GET", "/v1/branding")

    def update(self, input: Union[BrandingInput, Mapping[str, Any]]) -> Branding:
        return self._client._call(Branding, "PATCH", "/v1/branding", input)

    def setup_domain(self, domain: str) -> Branding:
        """Cadastra o domínio de envio e devolve os registros DNS para publicar."""
        return self._client._call(Branding, "POST", "/v1/branding/domain", {"domain": domain})

    def verify_domain(self) -> Branding:
        return self._client._call(Branding, "POST", "/v1/branding/domain/verify")

    def remove_domain(self) -> Branding:
        return self._client._call(Branding, "DELETE", "/v1/branding/domain")


class _Usage(_Namespace):
    def current(self) -> UsageSummary:
        """Uso do plano no mês corrente (da empresa da chave, se a chave for restrita)."""
        return self._client._call(UsageSummary, "GET", "/v1/usage")

    def by_company(self, *, from_: Optional[str] = None, to: Optional[str] = None) -> UsageReport:
        """Por empresa: notas por tipo, situação e ambiente, CNPJ ativo e a parte de cada empresa na estimativa.

        ``from_``/``to``: AAAA-MM-DD ou AAAA-MM (horário de Brasília; ``to`` exclusivo). Sem eles, o mês corrente.
        """
        query = {"group_by": "company", "from": from_, "to": to}
        return self._client._call(UsageReport, "GET", "/v1/usage", query=query)

    def csv(self, *, from_: Optional[str] = None, to: Optional[str] = None) -> str:
        """O mesmo relatório por empresa, em CSV."""
        return self._client._binary("/v1/usage.csv", query={"from": from_ or None, "to": to or None}).decode("utf-8")


class _ServiceCodes(_Namespace):
    def search(self, q: str, *, limit: Optional[int] = None) -> ServiceCodeSearch:
        """Códigos de serviço (cTribNac) e NBS por descrição."""
        return self._client._call(ServiceCodeSearch, "GET", "/v1/service-codes", query={"q": q, "limit": limit})


class SendNF:
    """Cliente da API do SendNF.

    >>> import os
    >>> from sendnf import SendNF
    >>> sendnf = SendNF(os.environ["SENDNF_API_KEY"])  # doctest: +SKIP

    - ``api_key``: começa com ``nt_test_`` (homologação) ou ``nt_live_`` (produção); outra coisa é erro na hora.
    - ``base_url``: padrão ``https://api.sendnf.com``.
    - ``timeout``: segundos por requisição (padrão 40).
    - ``http_client``: um ``httpx.Client`` próprio (proxy, testes). Quem o passa é quem o fecha.

    Use como context manager (``with SendNF(...) as sendnf:``) ou chame ``close()`` para fechar as conexões.
    """

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        if not isinstance(api_key, str) or not api_key.startswith(("nt_test_", "nt_live_")):
            raise ValueError("Chave de API do SendNF inválida (começa com nt_test_ ou nt_live_).")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._owns_http = http_client is None
        self._http = http_client if http_client is not None else httpx.Client()

        self.nfse = _Nfse(self)
        self.nfce = _Nfce(self)
        self.nfe = _Nfe(self)
        self.nfeabi = _NfeAbi(self)
        self.documents = _Documents(self)
        self.companies = _Companies(self)
        self.go_live = _GoLive(self)
        self.webhooks = _Webhooks(self)
        self.branding = _Branding(self)
        self.usage = _Usage(self)
        self.service_codes = _ServiceCodes(self)

    @property
    def mode(self) -> str:
        """``"live"`` (chave nt_live_) ou ``"test"`` (chave nt_test_)."""
        return "live" if self._api_key.startswith("nt_live_") else "test"

    @property
    def base_url(self) -> str:
        return self._base_url

    def me(self) -> Me:
        """Conta, modo da chave e, para chave restrita a uma empresa, o company_id dela."""
        return self._call(Me, "GET", "/v1/me")

    def request(
        self,
        method: str,
        path: str,
        body: Optional[Any] = None,
        query: Optional[Mapping[str, QueryValue]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Any:
        """Chamada a qualquer rota da API (as que o cliente ainda não embrulha: exportações, lotes, notas agendadas...).

        Devolve o JSON da resposta (``None`` em 204). Erros viram ``SendNFError`` como nos demais métodos.

        >>> sendnf.request("GET", "/v1/recurring-invoices")  # doctest: +SKIP
        """
        headers = self._headers({"Accept": "application/json"})
        content: Optional[bytes] = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            content = json.dumps(_jsonable(body), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        response = self._http.request(
            method.upper(),
            self._base_url + path,
            params=self._params(query),
            headers=headers,
            content=content,
            timeout=self._timeout,
        )
        if response.status_code == 204:
            return None
        text = response.text
        if response.is_error:
            raise self._error(response)
        if not text:
            return None
        try:
            return json.loads(text)
        except ValueError as error:
            raise SendNFError(response.status_code, "invalid_response", "A API respondeu algo que não é JSON.", None) from error

    def close(self) -> None:
        """Fecha as conexões (só as do cliente HTTP criado aqui)."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> "SendNF":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def __repr__(self) -> str:
        return f"SendNF(mode={self.mode!r}, base_url={self._base_url!r})"

    # ----------------------------------------------------------------------------------------------------------------

    def _call(
        self,
        model: Type[M],
        method: str,
        path: str,
        body: Optional[Any] = None,
        *,
        query: Optional[Mapping[str, QueryValue]] = None,
        idempotency_key: Optional[str] = None,
    ) -> M:
        return model.model_validate(self.request(method, path, body, query=query, idempotency_key=idempotency_key))

    def _binary(self, path: str, query: Optional[Mapping[str, QueryValue]] = None) -> bytes:
        response = self._http.request(
            "GET", self._base_url + path, params=self._params(query), headers=self._headers({}), timeout=self._timeout
        )
        if response.is_error:
            raise self._error(response)
        return response.content

    def _headers(self, extra: Dict[str, str]) -> Dict[str, str]:
        headers = {"Authorization": f"Bearer {self._api_key}", "User-Agent": f"sendnf-python/{__version__}"}
        headers.update(extra)
        return headers

    @staticmethod
    def _params(query: Optional[Mapping[str, QueryValue]]) -> httpx.QueryParams:
        return httpx.QueryParams([(key, _query_value(value)) for key, value in (query or {}).items() if value is not None])

    @staticmethod
    def _error(response: httpx.Response) -> SendNFError:
        error: Any = None
        try:
            payload = response.json()
            error = payload.get("error") if isinstance(payload, dict) else None
        except ValueError:
            pass
        if not isinstance(error, dict):
            error = {}
        code = error.get("code")
        message = error.get("message")
        field = error.get("field")
        return SendNFError(
            response.status_code,
            code if isinstance(code, str) else "http_error",
            message if isinstance(message, str) else f"HTTP {response.status_code}",
            field if isinstance(field, str) else None,
        )
