"""Tipos da API do SendNF (pydantic v2).

Escritos à mão a partir do SDK TypeScript (packages/sdk) e conferidos contra os exemplos do OpenAPI da API
(tests/test_contract.py). Valores em dinheiro sempre em centavos.

- Respostas: modelos com ``extra="allow"``. Campo novo da API não quebra a leitura: fica acessível como atributo
  e em ``model_extra``. Campos que só existem em alguns casos têm padrão ``None``.
- Entradas: aceite o modelo ou um ``dict`` com as mesmas chaves. Só os campos informados vão no corpo (um ``None``
  informado vira ``null``, que apaga o campo onde a API permite, como ``external_id``).
"""

from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "Number",
    "Mode",
    "DocumentStatus",
    "DocumentKind",
    "PaymentMethod",
    "SubstitutionReasonCode",
    "WebhookEventType",
    "GoLiveState",
    # entradas
    "Address",
    "Taker",
    "Intermediary",
    "Line",
    "PropertyAddress",
    "PropertyUnit",
    "NfseProperty",
    "NfseMovableGood",
    "NfsePartnerShare",
    "NfseConstruction",
    "NfseEvent",
    "CondominiumChargeDetail",
    "CondominiumCharge",
    "CondominiumDiscount",
    "CondominiumProperty",
    "NfseCondominium",
    "NfseRetentions",
    "NfseExport",
    "NfseInput",
    "Payment",
    "NfceCustomer",
    "NfceItem",
    "NfceInput",
    "NfeItem",
    "NfeRecipientAddress",
    "NfeRecipient",
    "NfeCarrier",
    "NfeVolumes",
    "NfePlate",
    "NfeTransport",
    "NfeInput",
    "NfeCorrectionInput",
    "NfeAbiAddress",
    "NfeAbiParty",
    "NfeAbiBuyer",
    "NfeAbiRate",
    "NfeAbiModality",
    "NfeAbiProperty",
    "NfeAbiInstrument",
    "NfeAbiTax",
    "NfeAbiPayment",
    "NfeAbiInput",
    "CancelInput",
    "SubstitutionDraft",
    "SubstitutionInput",
    "CompanyAddressInput",
    "CompanySecretsInput",
    "CompanyFederalRates",
    "CompanyIbsCbs",
    "CompanyUpdateInput",
    "CompanyCreateInput",
    "CertificateInput",
    "ImportInvoiceInput",
    "OnboardingLinkInput",
    "WebhookInput",
    "BrandingInput",
    # respostas
    "Me",
    "GuideLink",
    "Guide",
    "Problem",
    "AssessmentRoute",
    "Totals",
    "ValueOrigin",
    "Assessment",
    "DocumentTaker",
    "DocumentItem",
    "NfeDetails",
    "DocumentService",
    "RejectionCode",
    "RejectionAction",
    "Rejection",
    "Cancellation",
    "LastError",
    "DocumentUrls",
    "FieldNotSent",
    "FiscalDocument",
    "DocumentList",
    "DocumentEvent",
    "DocumentEvents",
    "CancelResult",
    "SubstitutionReason",
    "Substitution",
    "SubstituteResult",
    "RetryResult",
    "NfeCorrection",
    "CompanyAddress",
    "CnpjPrefill",
    "CnpjRoute",
    "CnpjLookup",
    "CompanySecrets",
    "ReadinessNfse",
    "ReadinessNfce",
    "OfficeCertificate",
    "OfficeCertificateNotice",
    "GovernmentTestTransmission",
    "ChecklistItem",
    "Readiness",
    "Company",
    "CompanyList",
    "CompanyTaker",
    "CompanyTakers",
    "TakerService",
    "SaveTakersInput",
    "SaveTakersResult",
    "SavedTakerError",
    "SavedTakerInput",
    "SavedTakerItem",
    "ImportInvoiceResult",
    "CertificateInfo",
    "OnboardingLink",
    "GoLivePlan",
    "GoLiveProduction",
    "GovernmentRefusal",
    "GoLiveCompany",
    "GoLiveSummary",
    "WebhookEndpoint",
    "WebhookEndpointList",
    "CreatedWebhook",
    "WebhookDelivery",
    "WebhookDeliveryList",
    "RedeliverResult",
    "WebhookTestResult",
    "DnsRecord",
    "SendingDomain",
    "Branding",
    "UsagePlan",
    "UsagePeriodRange",
    "UsageDocuments",
    "UsageCompanies",
    "UsageSummary",
    "UsageCounts",
    "UsageReportRow",
    "UsageReport",
    "ServiceCodeNbs",
    "ServiceCode",
    "ServiceCodeSearch",
]

Mode = Literal["test", "live"]
DocumentStatus = Literal[
    "pending", "processing", "authorized", "rejected", "contingency", "blocked", "failed", "cancel_requested", "cancelled"
]
DocumentKind = Literal["nfse", "nfce", "nfe", "nfeabi"]
PaymentMethod = Literal["cash", "pix", "credit_card", "debit_card", "voucher", "other"]
SubstitutionReasonCode = Literal["01", "02", "03", "04", "05", "99"]
WebhookEventType = Literal[
    "document.created",
    "document.authorized",
    "document.rejected",
    "document.blocked",
    "document.failed",
    "document.contingency",
    "document.cancelled",
    "document.cancel_denied",
    "document.interrupted",
    "certificate.expiring",
    "certificate.expired",
]
Number = Union[int, float]
"""Número da API: inteiro continua inteiro (2 não vira 2.0 no corpo)."""

GoLiveState = Literal["live", "ready", "platform_disabled", "plan_limit", "needs_test", "needs_setup"]


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


# --------------------------------------------------------------------------------------------------------------------
# Entradas
# --------------------------------------------------------------------------------------------------------------------


class Address(_Model):
    street: Optional[str] = None
    number: Optional[str] = None
    complement: Optional[str] = None
    neighborhood: Optional[str] = None
    zip: Optional[str] = None
    """CEP, 8 dígitos (no Brasil é obrigatório quando há endereço); no exterior, o código postal."""
    city: Optional[str] = None
    uf: Optional[str] = None
    ibge_city_code: Optional[str] = None
    country: Optional[str] = None
    """País do cliente (ISO alfa-2, ex.: US, PT). Vazio = Brasil."""
    state: Optional[str] = None
    """Estado, província ou região, só no exterior."""


class Taker(_Model):
    """Tomador da NFS-e (o cliente)."""

    name: str
    document: Optional[str] = None
    """CPF ou CNPJ, só números ou formatado. Cliente no exterior usa ``nif``."""
    nif: Optional[str] = None
    no_nif_reason: Optional[Literal["1", "2"]] = None
    """Cliente no exterior sem NIF: 1 = dispensado do NIF, 2 = o país não exige."""
    email: Optional[str] = None
    """Se informado, o SendNF envia o PDF e o XML para este e-mail."""
    cc_emails: Optional[List[str]] = None
    """Outros e-mails do cliente que também recebem o PDF e o XML (até 10). Só ``email`` vai escrito na nota; sem ``email``, o primeiro desta lista toma o lugar dele."""
    phone: Optional[str] = None
    municipal_registration: Optional[str] = None
    """Inscrição municipal do tomador (só no Brasil, com CPF/CNPJ): de 1 a 15 letras ou números."""
    government_entity: Optional[Literal["federal", "state", "district", "municipal", "none"]] = None
    """O cliente é órgão público? O ente ou ``none`` (não é). Só com CNPJ no Brasil."""
    government_in_person_waiver: Optional[bool] = None
    """Compra presencial e com dispensa de licitação? Só com ``government_entity``."""
    government_operation_type: Optional[Literal["supply_then_payment", "payment_then_supply", "concurrent"]] = None
    """Quando o órgão público paga: depois do serviço, antes ou na hora. Só com ``government_entity``."""
    address: Optional[Address] = None


class Intermediary(_Model):
    """Intermediário do serviço: quem intermediou a prestação (grupo interm da NFS-e Nacional). Nunca a própria empresa nem o tomador."""

    name: str
    document: Optional[str] = None
    """CPF ou CNPJ (obrigatório no Brasil). Intermediário no exterior usa ``nif``."""
    nif: Optional[str] = None
    no_nif_reason: Optional[Literal["1", "2"]] = None
    """Intermediário no exterior sem NIF: 1 = dispensado do NIF, 2 = o país não exige."""
    municipal_registration: Optional[str] = None
    """Inscrição municipal (só no Brasil): de 1 a 15 letras ou números."""
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Address] = None


class Line(_Model):
    """Item da nota. Valores em centavos (R$ 50,00 = 5000)."""

    description: str
    unit_amount: int
    quantity: Optional[Number] = None
    discount: Optional[int] = None


class PropertyAddress(_Model):
    zip: str
    street: str
    number: str
    complement: Optional[str] = None
    neighborhood: Optional[str] = None


class PropertyUnit(_Model):
    fiscal_registration: Optional[str] = None
    cib: Optional[str] = None
    address: Optional[PropertyAddress] = None


class CoOwnership(_Model):
    """Locação com mais de um dono: a parte de quem emite."""

    percent: float
    """Parte de quem emite, em % (até 2 casas)."""
    total_amount: int
    """Valor total do aluguel, de todos os donos, em centavos."""


class NfseProperty(_Model):
    """Imóvel: locação (99.03.xx) ou serviço com o local da operação no imóvel."""

    ibge_city_code: str
    units: List[PropertyUnit]
    co_ownership: Optional[CoOwnership] = None


class NfsePartnerShare(_Model):
    """Salão-parceiro (Lei 12.592/2012): a cota de um profissional-parceiro, só em 060101 e 060201."""

    cnpj: str
    """CNPJ do profissional-parceiro."""
    name: str
    amount: int
    """Cota do profissional, em centavos."""
    document_number: str
    """Documento da parceria (ex.: Contrato de parceria 12/2026)."""
    document_date: str
    """Data do documento, AAAA-MM-DD, até a competência da nota."""


class NfseMovableGood(_Model):
    """Bem móvel alugado: locação de bens móveis (99.04.01), de 1 a 1.000 por nota."""

    ncm: str
    """NCM do bem, 8 dígitos (ex.: 86090000 contêiner)."""
    description: str
    """Descrição do bem (até 150 caracteres)."""
    quantity: int
    """Quantidade desse bem (1 a 999)."""


class NfseConstruction(_Model):
    """Obra: códigos de construção civil. Informe só um entre work_code, cib e address."""

    fiscal_registration: Optional[str] = None
    work_code: Optional[str] = None
    cib: Optional[str] = None
    address: Optional[PropertyAddress] = None


class NfseEvent(_Model):
    """Evento ou atividade: códigos do item 12."""

    name: str
    start_date: str
    end_date: str
    id: Optional[str] = None
    address: Optional[PropertyAddress] = None


class CondominiumChargeDetail(_Model):
    type: str
    amount: int
    description: Optional[str] = None


class CondominiumCharge(_Model):
    type: Literal["01", "02", "03", "04", "05", "99"]
    amount: int
    description: Optional[str] = None
    details: Optional[List[CondominiumChargeDetail]] = None


class CondominiumDiscount(_Model):
    type: Literal["unconditional", "conditional"]
    amount: int
    description: str


class CondominiumProperty(_Model):
    ibge_city_code: str
    units: Optional[List[PropertyUnit]] = None


class NfseCondominium(_Model):
    """NFS-e condominial (99.05.01): cobranças do condomínio, no lugar de items."""

    due_date: str
    property: CondominiumProperty
    charges: List[CondominiumCharge]
    discounts: Optional[List[CondominiumDiscount]] = None


class NfseRetentions(_Model):
    """Retenções na fonte feitas pelo tomador, como a empresa e o contador dela definiram. Só com tomador CNPJ.

    Alíquotas em centésimos de % (150 = 1,5%).
    """

    iss: Optional[bool] = None
    irrf: Optional[int] = None
    pis: Optional[int] = None
    cofins: Optional[int] = None
    csll: Optional[int] = None
    inss: Optional[int] = None


class NfseExport(_Model):
    """Só com cliente no exterior."""

    mode: Optional[Literal["1", "2", "3", "4"]] = None
    currency: Optional[str] = None
    foreign_amount: Optional[int] = None
    result_abroad: Optional[bool] = None


class _NfseFields(_Model):
    """Campos da NFS-e sem company_id (o rascunho da substituição e a substituta não o têm)."""

    reference: Optional[str] = None
    """Seu identificador (pedido, venda): aparece nos webhooks e permite buscar a nota."""
    metadata: Optional[Dict[str, str]] = None
    resent_from: Optional[str] = None
    """Reenvio de uma nota recusada: o id dela."""
    simulation: Optional[Literal["allow", "never"]] = None
    """Só no modo Teste: "never" devolve a falha do ambiente de teste do governo em vez de simular a nota."""
    taker: Optional[Taker] = None
    intermediary: Optional[Intermediary] = None
    order_number: Optional[str] = None
    """Número do pedido do cliente (até 60): sai na nota (xPed no Sistema Nacional; "Pedido: X" onde o leiaute não tem o campo)."""
    order_items: Optional[List[str]] = None
    """Itens do pedido (até 99, cada um até 60), só com order_number: gItemPed/xItemPed."""
    document_reference: Optional[str] = None
    """Documento de referência (até 255): contrato, chave ou número de outra nota que subsidia esta (docRef)."""
    additional_info: Optional[str] = None
    """Informações complementares da NFS-e (até 2.000 caracteres)."""
    items: Optional[List[Line]] = None
    condominium: Optional[NfseCondominium] = None
    property: Optional[NfseProperty] = None
    movable_goods: Optional[List[NfseMovableGood]] = None
    partner_shares: Optional[List[NfsePartnerShare]] = None
    """Bens alugados: obrigatório na locação de bens móveis (99.04.01, E0963), proibido nos outros códigos."""
    construction: Optional[NfseConstruction] = None
    event: Optional[NfseEvent] = None
    service_code: Optional[str] = None
    """Código de tributação nacional (cTribNac, 6 dígitos). Sem ele, o padrão da empresa."""
    nbs_code: Optional[str] = None
    class_trib_code: Optional[str] = None
    """cClassTrib do IBS/CBS, definido pela empresa e pelo contador. Sem ele, o padrão da empresa."""
    operation_code: Optional[str] = None
    personal_use: Optional[bool] = None
    iss_rate: Optional[int] = None
    """Alíquota do ISS em centésimos de % (200 = 2%)."""
    service_city_code: Optional[str] = None
    cnae: Optional[str] = None
    """CNAE da atividade desta nota (7 dígitos), quando é uma atividade secundária; sem ele, o do cadastro."""
    competence_date: Optional[str] = None
    """AAAA-MM-DD; padrão: hoje."""
    retentions: Optional[NfseRetentions] = None
    export: Optional[NfseExport] = None


class NfseInput(_NfseFields):
    company_id: str


class Payment(_Model):
    method: PaymentMethod
    amount: int


class NfceCustomer(_Model):
    document: str
    name: str
    email: Optional[str] = None
    cc_emails: Optional[List[str]] = None


class NfceItem(Line):
    ncm: str
    code: Optional[str] = None
    unit: Optional[str] = None
    cfop: Optional[str] = None
    csosn: Optional[str] = None
    origin: Optional[int] = None
    cest: Optional[str] = None
    gtin: Optional[str] = None
    class_trib_code: Optional[str] = None
    icms_cst: Optional[str] = None
    icms_rate: Optional[Number] = None
    icms_base_reduction: Optional[Number] = None
    pis_cst: Optional[str] = None
    pis_rate: Optional[Number] = None
    cofins_cst: Optional[str] = None
    cofins_rate: Optional[Number] = None


class NfceInput(_Model):
    company_id: str
    items: List[NfceItem]
    reference: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None
    resent_from: Optional[str] = None
    customer: Optional[NfceCustomer] = None
    payments: Optional[List[Payment]] = None


class NfeItem(Line):
    """Item da NF-e 55. CST, alíquotas e CFOP são os que a empresa e o contador dela definiram; o SendNF aplica e confere."""

    ncm: str
    code: Optional[str] = None
    unit: Optional[str] = None
    cfop: Optional[str] = None
    csosn: Optional[str] = None
    origin: Optional[int] = None
    cest: Optional[str] = None
    gtin: Optional[str] = None
    class_trib_code: Optional[str] = None
    chassis: Optional[str] = None
    renavam: Optional[str] = None
    crv: Optional[str] = None
    icms_cst: Optional[str] = None
    icms_rate: Optional[Number] = None
    icms_base_reduction: Optional[Number] = None
    icms_credit_rate: Optional[Number] = None
    pis_cst: Optional[str] = None
    pis_rate: Optional[Number] = None
    cofins_cst: Optional[str] = None
    cofins_rate: Optional[Number] = None
    pis_cofins_base: Optional[int] = None
    icms_dest_rate: Optional[Number] = None
    fcp_dest_rate: Optional[Number] = None


class NfeRecipientAddress(_Model):
    zip: str
    street: Optional[str] = None
    number: Optional[str] = None
    complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    uf: Optional[str] = None
    ibge_city_code: Optional[str] = None


class NfeRecipient(_Model):
    document: str
    name: str
    address: NfeRecipientAddress
    email: Optional[str] = None
    cc_emails: Optional[List[str]] = None
    """Outros e-mails do destinatário que também recebem o DANFE e o XML (até 10). Só ``email`` vai escrito na nota."""
    state_registration: Optional[str] = None
    state_registration_exempt: Optional[bool] = None
    government_entity: Optional[Literal["federal", "state", "district", "municipal", "none"]] = None
    """O destinatário é órgão público? O ente ou ``none`` (não é). Só com CNPJ."""
    government_in_person_waiver: Optional[bool] = None
    """Compra presencial e com dispensa de licitação? Só com ``government_entity``."""
    government_operation_type: Optional[Literal["supply_then_payment", "supply_already_paid"]] = None
    """Quando o órgão público paga: depois da entrega ou já pagou antes dela. Só com ``government_entity``."""
    government_previous_keys: Optional[List[str]] = None
    """Chaves (44 dígitos) das NF-e do pagamento. Obrigatórias em ``supply_already_paid`` e só nele."""


class NfeCarrier(_Model):
    document: str
    name: str
    state_registration: Optional[str] = None
    uf: Optional[str] = None


class NfeVolumes(_Model):
    quantity: int
    species: Optional[str] = None
    net_weight_kg: Optional[Number] = None
    gross_weight_kg: Optional[Number] = None


class NfePlate(_Model):
    plate: str
    uf: str


class NfeTransport(_Model):
    mode: Optional[Literal[0, 1, 2, 3, 4, 9]] = None
    carrier: Optional[NfeCarrier] = None
    volumes: Optional[NfeVolumes] = None
    plate: Optional[NfePlate] = None


class NfeInput(_Model):
    """NF-e modelo 55: venda (ou entrada, devolução) para empresa ou pessoa."""

    company_id: str
    recipient: NfeRecipient
    items: List[NfeItem]
    reference: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None
    resent_from: Optional[str] = None
    series: Optional[str] = None
    direction: Optional[Literal["outbound", "inbound"]] = None
    purpose: Optional[Literal["normal", "return"]] = None
    references: Optional[List[str]] = None
    """Chaves de acesso das notas referenciadas (obrigatório na devolução)."""
    presence_indicator: Optional[Literal[1, 2, 3, 5, 9]] = None
    nature_of_operation: Optional[str] = None
    freight: Optional[int] = None
    insurance: Optional[int] = None
    other_expenses: Optional[int] = None
    transport: Optional[NfeTransport] = None
    payments: Optional[List[Payment]] = None
    additional_info: Optional[str] = None


class NfeCorrectionInput(_Model):
    """Carta de correção da NF-e (15 a 1000 caracteres)."""

    text: str


class NfeAbiAddress(_Model):
    """Endereço do imóvel ou de uma parte na NF-e ABI."""

    street: str
    ibge_city_code: str
    city: str
    uf: str
    number: Optional[str] = None
    complement: Optional[str] = None
    district: Optional[str] = None
    zip: Optional[str] = None


class NfeAbiParty(_Model):
    """Transmitente (quem vende) ou adquirente (quem compra) na NF-e ABI."""

    document: str
    name: str
    share_percent: Optional[Number] = None
    """Participação em % (0 a 100): em todos ou em nenhum; a soma dá a parte do imóvel vendida (padrão 100)."""
    address: Optional[NfeAbiAddress] = None
    ibs_cbs_contributor: Optional[Literal["0", "1", "2"]] = None


class NfeAbiBuyer(NfeAbiParty):
    email: Optional[str] = None
    """Com e-mail, o DANFE-ABI (PDF) e o XML autorizado seguem para o adquirente."""


class NfeAbiRate(_Model):
    """Alíquota em % (0,1% = 0.1) e valor do tributo em centavos (se informados, têm de bater com a conta da nota)."""

    rate: Number
    amount: int


class NfeAbiModality(_Model):
    operation: str
    nature: str
    detail: Optional[str] = None


class NfeAbiProperty(_Model):
    type: Literal["1", "2"]
    species: str
    framing: str
    address: NfeAbiAddress
    cib: Optional[str] = None
    iptu_number: Optional[str] = None
    incra_number: Optional[str] = None
    rip_number: Optional[str] = None
    total_area: Optional[Number] = None
    area_unit: Optional[Literal["m2", "ha"]] = None
    registry_office: Optional[str] = None
    registration: Optional[str] = None


class NfeAbiSoldProperty(NfeAbiProperty):
    transferred_percent: Optional[Number] = None
    """Quanto do imóvel está sendo vendido, em %. Padrão 100."""
    from_development: Optional[bool] = None
    """Vem de incorporação, loteamento ou desmembramento? Obrigatório na modalidade 01; com True, informe development."""


class NfeAbiPlannedInstallment(_Model):
    type: Literal[
        "Sinal", "Entrada", "Mensal", "Bimestral", "Trimestral", "Quadrimestral",
        "Semestral", "Anual", "Isolada", "Chaves/entrega", "Saldo residual", "Associativo",
    ]
    count: int
    description: Optional[str] = None


class NfeAbiDevelopment(_Model):
    """Venda de incorporação ou loteamento: a nota sai sem imposto (820 e 820005) e o IBS e a CBS vão em cada parcela paga."""

    kind: Literal["incorporation", "subdivision"]
    special_regime: bool
    """Optou pelo regime especial de alíquota fixa? Com True a nota para."""
    cnpj: Optional[str] = None
    cno: Optional[str] = None
    """Na incorporação, o CNO ou o CIB da obra é obrigatório."""
    cib: Optional[str] = None
    installments: Optional[List[NfeAbiPlannedInstallment]] = None
    """Parcelas previstas: obrigatório na incorporação, não vai no loteamento."""


class NfeAbiAdjustmentReducer(_Model):
    """Redutor de ajuste do imóvel (LC 214/2025, art. 257), em centavos já corrigidos; initial=0 diz que não há."""

    initial: Optional[int] = None
    itbi: Optional[int] = None
    laudemio: Optional[int] = None
    contributions: Optional[int] = None


class NfeAbiExchange(_Model):
    """Torna da permuta de imóveis (naturezas 13 e 14)."""

    amount: int
    properties: List[NfeAbiProperty]


class NfeAbiBroker(_Model):
    document: str
    name: str
    amount: int


class NfeAbiInstrument(_Model):
    type: str
    date: str
    other: Optional[str] = None


class NfeAbiTax(_Model):
    """Classificação do IBS/CBS (venda de imóvel: 200 e 200046). Base e valores são opcionais e têm de bater."""

    cst: str
    class_trib: str
    base: Optional[int] = None
    ibs_uf: Optional[NfeAbiRate] = None
    ibs_mun: Optional[NfeAbiRate] = None
    cbs: Optional[NfeAbiRate] = None


class NfeAbiPayment(_Model):
    method: str
    amount: int
    description: Optional[str] = None


class NfeAbiInput(_Model):
    """NF-e ABI (modelo 77, alienação de bens imóveis). Só para contas liberadas; as demais recebem 404."""

    company_id: str
    modality: NfeAbiModality
    sellers: List[NfeAbiParty]
    buyers: List[NfeAbiBuyer]
    property: NfeAbiSoldProperty
    total: int
    """Valor total da operação em centavos."""
    instrument: NfeAbiInstrument
    tax: NfeAbiTax
    development: Optional[NfeAbiDevelopment] = None
    issuer_role: Optional[Literal["seller", "buyer", "auctioneer"]] = None
    adjustment_reducer: Optional[NfeAbiAdjustmentReducer] = None
    social_reducer: Optional[int] = None
    exchange: Optional[NfeAbiExchange] = None
    brokers: Optional[List[NfeAbiBroker]] = None
    reference: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None
    series: Optional[str] = None
    payments: Optional[List[NfeAbiPayment]] = None
    additional_info: Optional[str] = None


class CancelInput(_Model):
    reason: str
    reason_code: Optional[Literal[1, 2, 9]] = None
    fiscal_analysis: Optional[bool] = None
    """NFS-e Nacional fora do prazo da prefeitura: pede análise fiscal à prefeitura."""


class SubstitutionDraft(_NfseFields):
    """Corpo da NFS-e sem company_id, preenchido a partir da original."""


class SubstitutionInput(_NfseFields):
    """Mesmo corpo de nfse.create sem company_id (vem da original), mais o motivo."""

    reason: str
    reason_code: Optional[SubstitutionReasonCode] = None


class CompanyAddressInput(_Model):
    street: str
    number: str
    neighborhood: str
    city: str
    zip: str
    complement: Optional[str] = None


class CompanySecretsInput(_Model):
    municipal_ws_password: Optional[str] = None
    municipal_ws_access_key: Optional[str] = None
    municipal_ws_auth_key: Optional[str] = None
    csc: Optional[Dict[str, Any]] = None
    """CSC da NFC-e: {"id": 1, "value": "..."}."""


class CompanyFederalRates(_Model):
    pis_rate: Optional[int] = None
    cofins_rate: Optional[int] = None


class CompanyIbsCbs(_Model):
    class_trib_code: Optional[str] = None
    operation_code: Optional[str] = None
    personal_use: Optional[bool] = None


class CompanyUpdateInput(_Model):
    """Campos da empresa. Os que a empresa e o contador dela definem (regime, códigos, alíquotas) vêm daqui."""

    legal_name: Optional[str] = None
    trade_name: Optional[str] = None
    tax_regime: Optional[Literal["mei", "simples", "normal", "presumido", "real"]] = None
    uf: Optional[str] = None
    ibge_city_code: Optional[str] = None
    address: Optional[CompanyAddressInput] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    cnae: Optional[str] = None
    municipal_registration: Optional[str] = None
    state_registration: Optional[str] = None
    default_service_code: Optional[str] = None
    default_nbs_code: Optional[str] = None
    federal_rates: Optional[CompanyFederalRates] = None
    ibs_cbs: Optional[CompanyIbsCbs] = None
    municipal_service_code: Optional[str] = None
    default_iss_rate: Optional[int] = None
    iss_special_regime: Optional[str] = None
    """Regime especial do ISS: "0" nenhum, "6" sociedade de profissionais (ISS fixo); os outros códigos são os do Sistema Nacional."""
    simples_rate: Optional[int] = None
    nfse_series: Optional[str] = None
    nfce_series: Optional[str] = None
    send_to_taker: Optional[bool] = None
    ibs_cbs_regular_regime: Optional[bool] = None  # só Simples: optou pelo IBS/CBS no regime regular (LC 214, art. 41, §3º)
    whatsapp_to_taker: Optional[bool] = None
    whatsapp_to_taker_message: Optional[str] = None  # texto da mensagem ao tomador; {tomador} {empresa} {valor} {numero} {link_pdf} {link_xml}
    whatsapp_to_company: Optional[bool] = None  # cópia da nota ao WhatsApp da própria empresa (PDF e XML)
    whatsapp_company_phone: Optional[str] = None  # WhatsApp que recebe a cópia; sem ele a cópia não sai
    whatsapp_company_message: Optional[str] = None  # texto da cópia à empresa, mesmas variáveis
    emits_nfce: Optional[bool] = None
    municipal_ws_user: Optional[str] = None
    municipal_authority_cnpj: Optional[str] = None
    external_id: Optional[str] = None
    """Id da empresa no seu sistema (único na conta, até 100 caracteres); None apaga."""
    metadata: Optional[Dict[str, Any]] = None
    """JSON livre e pequeno (até 4 KB e 50 chaves); None apaga."""
    secrets: Optional[CompanySecretsInput] = None


class CompanyCreateInput(CompanyUpdateInput):
    """Só o CNPJ é obrigatório: razão social, endereço, regime e CNAE vêm da Receita."""

    cnpj: str


class CertificateInput(_Model):
    pfx_base64: str
    password: str


class ImportInvoiceInput(_Model):
    """XML de uma nota já emitida pela empresa: em texto (xml) ou em base64 (xml_base64)."""

    xml: Optional[str] = None
    xml_base64: Optional[str] = None


class OnboardingLinkInput(_Model):
    expires_in: Optional[int] = None
    """Segundos (24 h por padrão, 7 dias no máximo)."""
    return_url: Optional[str] = None


class WebhookInput(_Model):
    url: str
    events: Optional[List[Union[WebhookEventType, Literal["*"]]]] = None


class BrandingInput(_Model):
    enabled: Optional[bool] = None
    brand_name: Optional[str] = None
    logo_url: Optional[str] = None
    logo_base64: Optional[str] = None
    """PNG ou JPEG em base64, até 150 KB; None remove o logo enviado."""
    primary_color: Optional[str] = None
    support_email: Optional[str] = None
    reply_to: Optional[str] = None
    powered_by: Optional[bool] = None
    allowed_origins: Optional[List[str]] = None
    """Origens que podem embutir a página de cadastro em iframe (ex.: https://app.suaempresa.com.br)."""


# --------------------------------------------------------------------------------------------------------------------
# Respostas (campos de enumeração ficam como str: valor novo na API não quebra a leitura)
# --------------------------------------------------------------------------------------------------------------------


class Me(_Model):
    account_id: str
    mode: str
    role: str
    company_id: Optional[str] = None


class GuideLink(_Model):
    label: str
    url: str


class Guide(_Model):
    """Passo a passo de como conseguir um dado que falta (certificado, inscrição municipal, CSC...)."""

    key: str
    title: str
    summary: str
    steps: List[str]
    who_has: Optional[str] = None
    links: Optional[List[GuideLink]] = None


class Problem(_Model):
    code: str
    message: str
    field: Optional[str] = None
    blocking: bool
    guide: Optional[Guide] = None


class AssessmentRoute(_Model):
    system: str
    """nacional ou municipal."""
    provider: Optional[str] = None
    reason: str


class Totals(_Model):
    gross: int
    discount: int
    total: int


class ValueOrigin(_Model):
    """De onde veio um valor da conferência."""

    source: str
    """informado (no pedido), configuracao (configuração salva da empresa), lei (fórmula da lei) ou sugestao (escolha do motor)."""
    basis: Optional[str] = None
    """Base legal, quando a origem é a lei (ex.: LC 116/2003, art. 3º, caput)."""
    reference: Optional[str] = None
    """A conta (lei), a configuração usada ou a fonte da sugestão."""
    date: Optional[str] = None
    """Data da fonte da sugestão (AAAA-MM-DD)."""


class Assessment(_Model):
    """Conferência antes do envio (preview) e a que acompanha a nota emitida."""

    ok: bool
    route: Optional[AssessmentRoute] = None
    """NFS-e: Sistema Nacional ou sistema da prefeitura. NFC-e e NF-e: None (vão à SEFAZ)."""
    validated: Optional[str] = None
    """Até onde a nota foi validada: schema, municipal ou local."""
    problems: List[Problem]
    warnings: List[Problem]
    totals: Totals
    taxes: Dict[str, Any]
    """Valores dos tributos com os dados que a empresa informou (centavos), conferidos pela lei e pelas tabelas oficiais."""
    origins: Dict[str, ValueOrigin] = Field(default_factory=dict)
    """Origem de cada valor; chave = caminho do campo nesta resposta (totals.total, taxes.iss_rate_bp...). Só metadado."""
    xml: Optional[str] = None


class DocumentTaker(_Model):
    document: Optional[str] = None
    name: str
    email: Optional[str] = None
    cc_emails: Optional[List[str]] = None
    """Outros e-mails que receberam o PDF e o XML, quando houver."""
    phone: Optional[str] = None
    """Telefone do cliente da nota, quando informado na emissão."""


class DocumentItem(_Model):
    description: str
    quantity: Number
    amount: int
    discount: int
    code: Optional[str] = None
    ncm: Optional[str] = None
    cfop: Optional[str] = None
    csosn: Optional[str] = None


class NfeDetails(_Model):
    nature_of_operation: str
    recipient: Dict[str, Any]
    freight: int
    insurance: int
    other_expenses: int
    transport: Optional[Dict[str, Any]] = None
    additional_info: Optional[str] = None


class DocumentService(_Model):
    service_code: Optional[str] = None
    nbs_code: Optional[str] = None
    class_trib_code: Optional[str] = None
    iss_rate: Optional[int] = None
    service_city_code: Optional[str] = None
    iss_withheld: Optional[bool] = None


class RejectionCode(_Model):
    code: str
    message: str


class RejectionAction(_Model):
    label: str
    href: Optional[str] = None


class Rejection(_Model):
    """Nota recusada: de quem é o problema (fix_data, ours, authority), em palavras simples, e o que fazer."""

    category: str
    title: str
    explanation: str
    action: Optional[RejectionAction] = None
    auto_resend: bool
    details: List[RejectionCode]


class Cancellation(_Model):
    """Se a nota pode ser cancelada agora (NFC-e: 30 minutos depois da autorização) e o que saber antes."""

    allowed: bool
    deadline: Optional[str] = None
    blocked_reason: Optional[str] = None
    notice: str
    substitution_allowed: bool
    substitution_blocked_reason: Optional[str] = None
    analysis_pending_since: Optional[str] = None
    analysis_denied_at: Optional[str] = None
    analysis_denied_message: Optional[str] = None


class LastError(_Model):
    message: str
    at: Optional[str] = None


class DocumentUrls(_Model):
    """``pdf`` e ``xml`` pedem a chave de API. ``pdf_public`` e ``xml_public`` são links assinados que abrem no
    navegador sem login (valem até ``public_expires_at``): são os que se entregam a uma pessoa."""

    pdf: Optional[str] = None
    xml: Optional[str] = None
    cancellation_xml: Optional[str] = None
    public_query: Optional[str] = None
    pdf_public: Optional[str] = None
    xml_public: Optional[str] = None
    public_expires_at: Optional[str] = None


class FieldNotSent(_Model):
    """Campo preenchido que não foi para a nota naquela forma de emissão."""

    field: str
    """O campo do pedido (taker.phone, iss_rate...)."""
    label: str
    """O campo em palavras simples (telefone do cliente)."""
    reason: str
    """Por que não foi, em linguagem simples."""


class FiscalDocument(_Model):
    id: str
    object: str
    """nfse, nfce, nfe ou nfeabi."""
    mode: str
    company_id: str
    status: str
    """pending, processing, authorized, rejected, contingency, blocked, failed, cancel_requested ou cancelled."""
    reference: Optional[str] = None
    metadata: Dict[str, str]
    series: Optional[str] = None
    number: Optional[int] = None
    nfse_number: Optional[str] = None
    access_key: Optional[str] = None
    protocol: Optional[str] = None
    verification_code: Optional[str] = None
    route: Optional[str] = None
    awaiting_government: Optional[bool] = None
    """Nota condominial validada, aguardando o governo liberar: sem número e sem PDF."""
    simulation: bool
    """Modo Teste: nota SIMULADA porque o ambiente de teste do governo não atende a empresa ou a cidade."""
    simulation_notice: Optional[str] = None
    simulation_policy: str
    failure_code: Optional[str] = None
    contingency: bool
    total: int
    """Centavos."""
    currency: str
    taker: Optional[DocumentTaker] = None
    items: List[DocumentItem]
    nfe: Optional[NfeDetails] = None
    """Só NF-e 55."""
    service: Optional[DocumentService] = None
    """Só NFS-e."""
    competence_date: str
    blocked_reason: Optional[str] = None
    cancel_denied_reason: Optional[str] = None
    rejections: List[RejectionCode]
    rejection: Optional[Rejection] = None
    cancellation_reason: Optional[str] = None
    cancellation: Cancellation
    substitutes_id: Optional[str] = None
    substituted_by_id: Optional[str] = None
    resent_from_id: Optional[str] = None
    substitution_reason: Optional[str] = None
    attempts: int
    max_attempts: int
    next_attempt_at: Optional[str] = None
    last_error: Optional[LastError] = None
    """Por que a última tentativa não chegou ao órgão (não respondeu, ou o gateway caiu)."""
    urls: DocumentUrls
    fields_not_sent: Optional[List[FieldNotSent]] = None
    """Só no detalhe da nota (e no cancelamento): o que foi preenchido e não foi para a nota; vazio quando saiu completa."""
    delivered_at: Optional[str] = None
    authorized_at: Optional[str] = None
    cancelled_at: Optional[str] = None
    archived_at: Optional[str] = None
    created_at: str
    updated_at: str
    assessment: Optional[Assessment] = None


class DocumentList(_Model):
    data: List[FiscalDocument]
    total: int
    limit: int
    offset: int


class DocumentEvent(_Model):
    id: str
    type: str
    data: Dict[str, Any]
    created_at: str


class DocumentEvents(_Model):
    data: List[DocumentEvent]


class CancelResult(_Model):
    status: str
    """cancelled, denied ou analysis_requested."""
    reason: Optional[str] = None
    deadline_expired: Optional[bool] = None
    """NFS-e Nacional fora do prazo da prefeitura (E0822): cancele de novo com fiscal_analysis=True."""
    analysis_available: Optional[bool] = None
    document: FiscalDocument


class SubstitutionReason(_Model):
    code: str
    label: str


class Substitution(_Model):
    allowed: bool
    reason: Optional[str] = None
    system: str
    how_it_works: Optional[str] = None
    reasons: List[SubstitutionReason]
    draft: Optional[SubstitutionDraft] = None


class SubstituteResult(FiscalDocument):
    original: FiscalDocument


class RetryResult(_Model):
    queued: bool
    document: FiscalDocument


class NfeCorrection(_Model):
    status: str
    """registered ou denied."""
    sequence: Optional[int] = None
    reason: Optional[str] = None


class CompanyAddress(_Model):
    """Endereço fiscal. O estado vem em `state`; `uf` e `ibge_city_code` ficam na empresa."""

    street: Optional[str] = None
    number: Optional[str] = None
    complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    uf: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    ibge_city_code: Optional[str] = None


class CnpjPrefill(_Model):
    legal_name: Optional[str] = None
    trade_name: Optional[str] = None
    tax_regime: Optional[str] = None
    uf: Optional[str] = None
    ibge_city_code: Optional[str] = None
    address: Optional[CompanyAddress] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    cnae: Optional[str] = None


class CnpjRoute(AssessmentRoute):
    city: Optional[str] = None


class CnpjLookup(_Model):
    cnpj: str
    found: bool
    active: Optional[bool] = None
    supported: Optional[bool] = None
    unsupported_reason: Optional[str] = None
    regime_needs_confirmation: Optional[bool] = None
    prefill: Optional[CnpjPrefill] = None
    route: Optional[CnpjRoute] = None


class CompanySecrets(_Model):
    """Quais segredos estão guardados (nunca o valor)."""

    municipal_ws_password: bool
    municipal_ws_access_key: bool
    municipal_ws_auth_key: bool
    csc: Optional[Any] = None


class ReadinessNfse(_Model):
    ready: bool
    route: Optional[AssessmentRoute] = None
    missing: List[str]
    route_turn: Optional[Any] = None


class ReadinessNfce(_Model):
    ready: bool
    missing: List[str]


class GovernmentTestTransmission(_Model):
    status: str
    reason_code: Optional[str] = None
    reason: Optional[str] = None
    checked_at: Optional[str] = None


class ChecklistItem(_Model):
    key: str
    ok: bool
    required_for: str
    """nfse, nfce, both, transport ou optional."""
    message: str
    guide: Optional[Guide] = None


class OfficeCertificateNotice(_Model):
    reason: str
    message: str


class OfficeCertificate(_Model):
    """Se a nota comum sai pela procuração (certificado do escritório), precisa do A1 da empresa ou falta um dado."""

    status: str
    reason: str
    message: str
    linked: bool
    notices: List[OfficeCertificateNotice]


class Readiness(_Model):
    """O que ainda falta para emitir NFS-e e NFC-e, com guias."""

    nfse: ReadinessNfse
    nfce: ReadinessNfce
    government_test_transmission: Optional[GovernmentTestTransmission] = None
    certificate: Optional[Dict[str, Any]] = None
    checklist: List[ChecklistItem]
    office_certificate: Optional[OfficeCertificate] = None


class Company(_Model):
    id: str
    cnpj: str
    legal_name: str
    external_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    object: Optional[str] = None
    trade_name: Optional[str] = None
    tax_regime: Optional[str] = None
    uf: Optional[str] = None
    ibge_city_code: Optional[str] = None
    time_zone: Optional[str] = None
    address: Optional[CompanyAddress] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    cnae: Optional[str] = None
    municipal_registration: Optional[str] = None
    state_registration: Optional[str] = None
    default_service_code: Optional[str] = None
    default_nbs_code: Optional[str] = None
    municipal_service_code: Optional[str] = None
    default_iss_rate: Optional[int] = None
    iss_special_regime: Optional[str] = None
    """Regime especial do ISS: "0" nenhum, "6" sociedade de profissionais (ISS fixo); os outros códigos são os do Sistema Nacional."""
    nfse_series: Optional[str] = None
    nfce_series: Optional[str] = None
    send_to_taker: Optional[bool] = None
    ibs_cbs_regular_regime: Optional[bool] = None  # só Simples: optou pelo IBS/CBS no regime regular (LC 214, art. 41, §3º)
    whatsapp_to_taker: Optional[bool] = None
    whatsapp_to_taker_message: Optional[str] = None
    whatsapp_to_company: Optional[bool] = None
    whatsapp_company_phone: Optional[str] = None
    whatsapp_company_message: Optional[str] = None
    whatsapp_to_taker_available: Optional[bool] = None  # só leitura: o envio pelo WhatsApp está ligado no servidor
    emits_nfce: Optional[bool] = None
    municipal_ws_user: Optional[str] = None
    municipal_authority_cnpj: Optional[str] = None
    secrets: Optional[CompanySecrets] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    readiness: Optional[Readiness] = None
    """Em companies.get e, com include="readiness", em companies.list."""


class CompanyList(_Model):
    data: List[Company]


class TakerService(_Model):
    service_code: str
    iss_withheld: bool


class CompanyTaker(_Model):
    document: Optional[str] = None
    name: str
    email: Optional[str] = None
    emails: List[str] = Field(default_factory=list)
    """Todos os e-mails já usados com o cliente, o mais recente primeiro (até 20)."""
    cc_emails: List[str] = Field(default_factory=list)
    """As cópias da última nota para ele."""
    address: Optional[Dict[str, Optional[str]]] = None
    last_used_at: str
    notes: int
    saved: Optional[bool] = None
    """Está no cadastro de clientes da empresa."""
    iss_withheld: Optional[bool] = None
    """O cliente retém o ISS, conforme o cadastro; None = não definido."""
    services: List[TakerService] = Field(default_factory=list)
    """Por serviço, se o ISS foi retido na última NFS-e autorizada para ele (até 20)."""


class CompanyTakers(_Model):
    data: List[CompanyTaker]


class SavedTakerInput(_Model):
    document: str
    name: Optional[str] = None
    email: Optional[str] = None
    cc_emails: Optional[List[str]] = None
    address: Optional[Dict[str, Any]] = None
    iss_withheld: Optional[bool] = None
    """O cliente retém o ISS? Só CNPJ; None limpa."""


class SaveTakersInput(_Model):
    takers: List[SavedTakerInput]


class SavedTakerError(_Model):
    code: str
    message: str
    field: Optional[str] = None


class SavedTakerItem(_Model):
    index: int
    document: Optional[str] = None
    status: str
    name: Optional[str] = None
    error: Optional[SavedTakerError] = None


class SaveTakersResult(_Model):
    saved: int
    failed: int
    results: List[SavedTakerItem]


class ImportInvoiceResult(_Model):
    created: bool
    applied: List[str]
    """Campos aproveitados do XML."""
    company: Company
    notes: Optional[List[Any]] = None
    next_number: Optional[int] = None
    invoice: Optional[Dict[str, Any]] = None


class CertificateInfo(_Model):
    subject: str
    cnpj: Optional[str] = None
    not_before: str
    not_after: str


class OnboardingLink(_Model):
    id: str
    object: str
    company_id: str
    url: str
    token: str
    expires_at: str
    return_url: Optional[str] = None


class GoLivePlan(_Model):
    key: str
    name: str
    allowed: bool
    used: int
    included: int
    paid: bool
    checkout_url: Optional[str] = None


class GoLiveProduction(_Model):
    ready: bool
    missing: List[str]
    """nfse_not_ready, no_test_note."""


class GovernmentRefusal(_Model):
    code: str
    message: str
    at: str
    title: str
    category: str


class GoLiveCompany(_Model):
    id: str
    name: str
    cnpj: str
    nfse_ready: bool
    government_proof: str
    """Resposta do governo às notas reais: provada (autorizou), recusada (com o motivo) ou sem_prova."""
    government_refusal: Optional[GovernmentRefusal] = None
    certificate_ok: bool
    certificate_tried: Optional[bool] = None
    via_proxy: bool
    """Certificado do procurador (escritório contábil): a nota de teste é dispensada."""
    message: Optional[str] = None
    test_passed: bool
    """Uma nota de teste (homologação) foi autorizada."""
    last_test_at: Optional[str] = None
    live_enabled_at: Optional[str] = None
    """Quando um administrador ligou as notas reais desta empresa no painel; None = chaves live respondem company_not_live."""
    live_enabled_by: Optional[str] = None
    production: GoLiveProduction
    state: str
    """live, ready, platform_disabled, plan_limit, needs_test ou needs_setup."""


class GoLiveSummary(_Model):
    platform_enabled: bool
    platform_message: Optional[str] = None
    plan: GoLivePlan
    companies: List[GoLiveCompany]


class WebhookEndpoint(_Model):
    id: str
    url: str
    mode: str
    events: List[str]
    enabled: bool
    created_at: str


class WebhookEndpointList(_Model):
    data: List[WebhookEndpoint]


class CreatedWebhook(_Model):
    id: str
    url: str
    mode: str
    events: List[str]
    secret: str
    """Segredo de assinatura: só volta aqui, guarde."""


class WebhookDelivery(_Model):
    id: str
    event_id: str
    type: str
    status: str
    attempts: int
    response_status: Optional[int] = None
    last_error: Optional[str] = None
    created_at: str
    delivered_at: Optional[str] = None


class WebhookDeliveryList(_Model):
    data: List[WebhookDelivery]


class RedeliverResult(_Model):
    queued: bool


class WebhookTestResult(_Model):
    queued: int


class DnsRecord(_Model):
    purpose: str
    type: str
    name: str
    value: str
    priority: Optional[int] = None
    ttl: Optional[str] = None
    status: Optional[str] = None


class SendingDomain(_Model):
    domain: str
    status: str
    """not_started, pending, verified, failed ou temporary_failure."""
    from_: str = Field(alias="from")
    records: List[DnsRecord]
    checked_at: Optional[str] = None
    verified_at: Optional[str] = None


class Branding(_Model):
    """Whitelabel da conta (GET/PATCH /v1/branding)."""

    object: str
    enabled: bool
    brand_name: Optional[str] = None
    logo_url: Optional[str] = None
    logo_uploaded: bool
    primary_color: str
    support_email: Optional[str] = None
    reply_to: Optional[str] = None
    powered_by: bool
    allowed_origins: List[str]
    sending_domain: Optional[SendingDomain] = None


class UsagePlan(_Model):
    key: str
    name: str


class UsagePeriodRange(_Model):
    from_: str = Field(alias="from")
    to: str


class UsageDocuments(_Model):
    used: int
    included: int
    overage: int
    nfce: Optional[Dict[str, Any]] = None


class UsageCompanies(_Model):
    used: int
    active: int
    limit: Optional[int] = None


class UsageSummary(_Model):
    """Uso do plano no mês corrente. Valores em centavos."""

    plan: UsagePlan
    period: UsagePeriodRange
    documents: UsageDocuments
    companies: UsageCompanies
    estimated_amount: int
    free_until: Optional[str] = None
    paid: bool
    trial_until: Optional[str] = None
    paid_companies: Optional[int] = None


class UsageCounts(_Model):
    total: int
    by_kind: Dict[str, int]
    by_status: Dict[str, int]
    by_environment: Dict[str, int]


class UsageReportRow(_Model):
    company_id: str
    external_id: Optional[str] = None
    cnpj: str
    name: str
    deleted: bool
    active: bool
    """CNPJ ativo: ao menos uma nota real autorizada no período."""
    authorized: int
    documents: UsageCounts
    estimated_amount: int


class UsageReport(_Model):
    """Uso por empresa (GET /v1/usage?group_by=company). Valores em centavos."""

    object: str
    group_by: str
    plan: UsagePlan
    period: UsagePeriodRange
    documents: UsageDocuments
    companies: UsageCompanies
    estimated_amount: int
    data: List[UsageReportRow]


class ServiceCodeNbs(_Model):
    code: str
    description: Optional[str] = None


class ServiceCode(_Model):
    code: str
    item: str
    description: str
    nbs: List[ServiceCodeNbs]
    score: Number


class ServiceCodeSearch(_Model):
    data: List[ServiceCode]
    source: str
