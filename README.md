# sendnf

Cliente oficial em Python da API do [SendNF](https://sendnf.com) para emitir **nota fiscal eletrônica** pelo seu ERP,
PDV, plataforma ou sistema: **NFS-e** (Sistema Nacional e prefeituras), **NFC-e** e **NF-e** modelo 55. Cadastro da
empresa pelo CNPJ, pré-emissão (a nota é montada e validada no layout oficial sem transmitir), emissão, consulta, PDF e
XML, cancelamento, substituição, webhooks assinados e ambiente de teste.

- Documentação da API: https://sendnf.com/desenvolvedores/
- Referência rota por rota (OpenAPI): https://sendnf.com/desenvolvedores/api/ e https://sendnf.com/openapi.json
- SDK em TypeScript/JavaScript: [`@sendnf/sdk`](https://www.npmjs.com/package/@sendnf/sdk)

Python 3.9 ou mais novo. Usa [httpx](https://www.python-httpx.org/) e [pydantic](https://docs.pydantic.dev/) v2: as
respostas são modelos tipados (com `py.typed`), e um campo novo da API não quebra a leitura.

> **Quem define o imposto é a empresa e o contador dela.** Regime, código de serviço, alíquotas, CST/CSOSN e
> cClassTrib do IBS/CBS vêm do cadastro da empresa ou do pedido. O SendNF aplica esses dados, confere com a lei, as
> tabelas oficiais e a calculadora oficial da Receita, e barra a nota fora da regra com o motivo, antes de ir ao governo.

## Instalar

```bash
pip install sendnf
# ou: uv add sendnf · poetry add sendnf
```

## Autenticar com a chave de API

Crie a chave no painel (app.sendnf.com › Desenvolvedores) e guarde numa variável de ambiente, nunca no código. Ela vai
no header `Authorization: Bearer …` de cada chamada.

```python
import os
from sendnf import SendNF

sendnf = SendNF(os.environ["SENDNF_API_KEY"])

print(sendnf.mode)   # "test" ou "live", pelo prefixo da chave
me = sendnf.me()     # me.account_id, me.mode, me.role, me.company_id
```

| Parâmetro | Padrão | Para quê |
|---|---|---|
| `api_key` | obrigatório | Começa com `nt_test_` ou `nt_live_`; outra coisa dá `ValueError` na hora. |
| `base_url` | `https://api.sendnf.com` | Outro endereço da API. |
| `timeout` | `40` | Tempo máximo de cada requisição, em segundos. |
| `http_client` | um `httpx.Client` novo | Um cliente próprio (proxy, testes). Quem o passa é quem o fecha. |

O cliente mantém as conexões abertas: use `with SendNF(...) as sendnf:` ou chame `sendnf.close()` no fim.

Uma chave pode ser restrita a uma empresa no painel: ela só enxerga e emite por essa empresa.

## Ambiente de teste

| Chave | Ambiente | O que acontece |
|---|---|---|
| `nt_test_…` | Homologação | Notas sem valor fiscal, no ambiente de teste do governo. Use para desenvolver e para a nota de teste. |
| `nt_live_…` | Produção | Notas de verdade. Cada empresa só emite depois de ativada (veja [Passar para produção](#passar-para-produção)). |

Tudo o que a chave de teste cria (notas, webhooks, exportações) fica separado do que é de produção. Quando o ambiente de
teste do governo não atende a empresa ou a cidade, a NFS-e de teste termina **simulada** (`nota.simulation` é `True`,
`access_key` começa com `SIMULACAO-`); para receber a falha no lugar, envie `"simulation": "never"`.

Valores em dinheiro vão sempre em **centavos** (`"unit_amount": 50000` = R$ 500,00). Alíquota de ISS em centésimos de
ponto percentual (`"iss_rate": 200` = 2%). Os exemplos abaixo usam dados fictícios.

## Empresas

### Cadastrar pelo CNPJ

Só o CNPJ é obrigatório: razão social, endereço, regime e CNAE vêm da Receita, e o SendNF descobre o sistema de NFS-e
da cidade.

```python
empresa = sendnf.companies.create({
    "cnpj": "11.222.333/0001-81",
    "default_service_code": "010101",  # opcional
    "default_iss_rate": 200,           # opcional
    "external_id": "lojista-8812",     # id da empresa no seu sistema (único na conta, até 100 caracteres)
    "metadata": {"segmento": "servicos"},  # JSON livre, até 4 KB e 50 chaves
})
```

Antes de cadastrar, dá para consultar os dados públicos e os códigos de serviço sugeridos:

```python
dados = sendnf.companies.lookup("11222333000181")
codigos = sendnf.service_codes.search("consultoria")
```

Outras operações:

```python
sendnf.companies.list()                                  # .data: lista de Company
sendnf.companies.list(external_id="lojista-8812")        # filtro pelo seu id
sendnf.companies.get(empresa.id)
sendnf.companies.get_by_external_id("lojista-8812")
sendnf.companies.update(empresa.id, {"municipal_registration": "123456", "external_id": None})  # None apaga
```

Já emitia em outro sistema? Mande o XML de uma nota antiga para criar a empresa (ou completar uma existente) com
inscrições, códigos e numeração:

```python
criada = sendnf.companies.import_invoice(xml_da_nota_antiga)                # cria
completada = sendnf.companies.import_invoice(xml_da_nota_antiga, empresa.id)  # completa
print(completada.applied)  # campos aproveitados
```

### Certificado A1

O `.pfx` vai em base64. O SendNF confere CNPJ e validade e guarda cifrado.

```python
import base64
from pathlib import Path

cert = sendnf.companies.upload_certificate(empresa.id, {
    "pfx_base64": base64.b64encode(Path("certificado.pfx").read_bytes()).decode(),
    "password": os.environ["SENHA_PFX"],
})
print(cert.subject, cert.not_after)
```

### O que falta para emitir

```python
checklist = sendnf.companies.readiness(empresa.id)
for item in checklist.checklist:
    if not item.ok:
        print(item.message, item.guide.title if item.guide else "")
```

Cada item pendente vem com um guia de como conseguir o dado (certificado, inscrição municipal, CSC da NFC-e, senha da
prefeitura…).

## NFS-e

As entradas aceitam um `dict` ou o modelo pydantic correspondente (`NfseInput`, `NfceInput`, `NfeInput`…), que dá
autocompletar e confere os tipos antes de enviar.

### Pré-emissão

Mesmo corpo da emissão, mas nada é transmitido: a nota é montada, assinada e validada no layout oficial (XSD nacional ou
provedor da prefeitura). Cada problema vem com explicação e guia.

```python
previa = sendnf.nfse.preview({
    "company_id": empresa.id,
    "taker": {"document": "529.982.247-25", "name": "Maria Silva", "email": "maria@exemplo.com"},
    "items": [{"description": "Consultoria", "unit_amount": 50000}],
})

if not previa.ok:
    for p in previa.problems:
        print(p.code, p.message, p.guide.title if p.guide else "")
```

### Emissão (esperando o resultado)

`wait` faz a resposta esperar o resultado (em segundos, até ~25; `wait=True` espera o máximo). A `idempotency_key`
garante que a mesma nota não sai duas vezes se você repetir a chamada.

```python
from sendnf import NfseInput, Taker, Line

nota = sendnf.nfse.create(
    NfseInput(
        company_id=empresa.id,
        reference="pedido-1042",
        taker=Taker(document="529.982.247-25", name="Maria Silva", email="maria@exemplo.com"),
        items=[Line(description="Consultoria", unit_amount=50000)],
    ),
    idempotency_key="pedido-1042",
    wait=25,
)

print(nota.status, nota.nfse_number, nota.urls.pdf)
```

Sem `wait`, a nota volta `pending` na hora e o resultado chega por [webhook](#webhooks) ou por `documents.get`.

| `status` | Significado |
|---|---|
| `pending` | Na fila. Se o órgão não respondeu, `next_attempt_at` diz quando o SendNF tenta de novo e `last_error` diz por quê. |
| `processing` | Sendo transmitida. |
| `authorized` | Autorizada; PDF e XML disponíveis. |
| `rejected` | Recusada; `rejections` traz código e mensagem. Corrija e emita outra. |
| `blocked` | Falta um dado da empresa (`blocked_reason`). Volta sozinha quando o dado chega. |
| `failed` | O órgão não respondeu em nenhuma tentativa. Nada foi emitido; use `retry`. |
| `contingency` | NFC-e emitida em contingência; é transmitida depois. |
| `cancel_requested` / `cancelled` | Cancelamento em andamento / registrado. |

## NFC-e

```python
venda = {
    "company_id": empresa.id,
    "reference": "venda-77",
    "customer": {"document": "529.982.247-25", "name": "Maria Silva"},  # opcional
    "items": [{"code": "SKU-1", "description": "Camiseta", "quantity": 2, "unit_amount": 4990, "ncm": "61091000"}],
    "payments": [{"method": "pix", "amount": 9980}],
}

previa = sendnf.nfce.preview(venda)  # valida sem transmitir
cupom = sendnf.nfce.create(venda, idempotency_key="venda-77", wait=25)
```

A primeira NFC-e emitida liga a NFC-e da empresa; ela precisa de inscrição estadual e CSC (veja `companies.readiness`).

`payments[].method`: `cash`, `pix`, `credit_card`, `debit_card`, `voucher` ou `other`.

## NF-e (modelo 55)

Venda de mercadoria para empresa ou pessoa (dentro ou fora do estado), entrada e devolução. No Simples Nacional e no MEI
vai o CSOSN; no Lucro Presumido e Real, os CST e as alíquotas de ICMS, PIS e COFINS que a empresa e o contador definiram.

```python
pedido = {
    "company_id": empresa.id,
    "reference": "pedido-5501",
    "recipient": {
        "document": "11.222.333/0001-81",
        "name": "Comercial Exemplo Ltda",
        "email": "compras@exemplo.com",  # recebe o DANFE e o XML
        "state_registration": "123456789110",
        "address": {"zip": "01310-100", "number": "1000"},
    },
    "items": [{"description": "Camiseta", "quantity": 10, "unit_amount": 4990, "ncm": "61091000", "cfop": "5102", "csosn": "102"}],
    "freight": 3000,
    "payments": [{"method": "pix", "amount": 52900}],
}

previa = sendnf.nfe.preview(pedido)  # valida no XSD sem transmitir
nfe = sendnf.nfe.create(pedido, idempotency_key="pedido-5501", wait=25)

# Carta de correção (não vale para valor, destinatário, data nem quantidade)
sendnf.nfe.correct(nfe.id, {"text": "Corrigido o endereço de entrega: Rua das Flores, 100, Centro"})
```

## NF-e ABI (venda de imóvel)

Nota fiscal de alienação de bens imóveis (modelo 77), obrigatória a partir de 01/03/2027. Por enquanto só para contas
liberadas: as demais recebem 404. Os códigos (`modality`, `property.species`, `instrument.type`, `payments[].method`)
são os de 2 dígitos da Tabela de Códigos da NT 2026.001. A empresa que emite tem de estar entre os vendedores.
Você informa o preço, a classificação e os redutores do imóvel; a base e os valores do IBS/CBS seguem a fórmula do
autorizador, pelas alíquotas da data do instrumento, e voltam na prévia. Se você informar algum valor, ele precisa bater.

```python
venda_imovel = {
    "company_id": empresa.id,
    "reference": "contrato-114",
    "modality": {"operation": "01", "nature": "01", "detail": "02"},  # alienação, compra e venda, definitiva
    "sellers": [{"document": "11.222.333/0001-81", "name": "Construtora Exemplo", "ibs_cbs_contributor": "1"}],
    "buyers": [{"document": "529.982.247-25", "name": "Maria Silva", "email": "maria@exemplo.com"}],
    "property": {
        "type": "1", "species": "03", "framing": "02",
        "address": {"street": "Rua das Flores", "number": "100", "ibge_city_code": "3550308", "city": "São Paulo", "uf": "SP"},
        "from_development": False,  # não vem de incorporação nem de loteamento
    },
    "total": 50_000_000,  # R$ 500.000,00
    "instrument": {"type": "03", "date": "2027-03-02"},  # escritura pública
    "adjustment_reducer": {"initial": 20_000_000},  # redutor de ajuste do imóvel; {"initial": 0} = não há
    "tax": {"cst": "200", "class_trib": "200046"},  # venda de imóvel, redução de 50%
}

previa = sendnf.nfeabi.preview(venda_imovel)  # valida sem transmitir
nota = sendnf.nfeabi.create(venda_imovel, idempotency_key="contrato-114", wait=25)
```

## Consultar notas

```python
nota = sendnf.documents.get(id)
pagina = sendnf.documents.list(
    company_external_id="lojista-8812",
    status="authorized",
    kind="nfse",
    created_from="2026-10-01",
    created_to="2026-11-01",
    limit=50,
)
print(pagina.total, [n.id for n in pagina.data])
linha_do_tempo = sendnf.documents.events(id).data

pdf = sendnf.documents.pdf(id)  # bytes (pede a chave)
xml = sendnf.documents.xml(id)  # str

# Para entregar a uma pessoa: links assinados que abrem no navegador sem login (valem 7 dias)
print(nota.urls.pdf_public, nota.urls.xml_public)

# Nota pending, blocked (depois de corrigir o dado) ou failed: transmite agora e espera até ~25 s
r = sendnf.documents.retry(id)
print(r.queued, r.document.status)
```

## Cancelar

```python
r = sendnf.documents.cancel(id, {"reason": "Serviço não prestado, pedido cancelado pelo cliente"})
# r.status: "cancelled", "denied" ou "analysis_requested"

if r.deadline_expired:
    # NFS-e Nacional fora do prazo da prefeitura: peça análise fiscal
    sendnf.documents.cancel(id, {"reason": "Serviço não prestado, pedido cancelado pelo cliente", "fiscal_analysis": True})

xml_do_cancelamento = sendnf.documents.cancellation_xml(id)
```

NFC-e só pode ser cancelada em até 30 minutos depois da autorização. `nota.cancellation` diz se o cancelamento é
permitido agora e até quando.

## Substituir (corrigir uma NFS-e)

Para corrigir valor ou dados de uma NFS-e autorizada (inclusive "cancelar parcialmente"), emita a substituta: a original
é cancelada por substituição quando a nova é autorizada. Primeiro veja se é possível e pegue o rascunho preenchido:

```python
sub = sendnf.documents.substitution(id)

if sub.allowed and sub.draft:
    corpo = sub.draft.model_dump(exclude_unset=True)
    corpo.update(
        items=[{"description": "Consultoria (valor corrigido)", "unit_amount": 40000}],
        reason="Valor do serviço informado errado na nota original",
        reason_code="01",
    )
    nova = sendnf.documents.substitute(id, corpo, idempotency_key=f"subst-{id}", wait=25)
    print(nova.status, nova.original.status)
else:
    print(sub.reason)
```

`reason` precisa ter de 15 a 255 caracteres; os códigos válidos de `reason_code` vêm em `sub.reasons`.

> **São Paulo (capital) não aceita substituição pelo sistema da prefeitura.** Lá, `substitution()` volta
> `allowed=False`: cancele a nota e emita uma nova com os dados certos.

## Passar para produção

Com chave `nt_live_`, cada empresa só emite depois de ativada: checklist completo, uma nota de teste (homologação)
autorizada e a confirmação de um administrador no painel, em **Produção**. Sem isso, a emissão responde
`409 company_not_live`.

```python
golive = sendnf.go_live.status()
for c in golive.companies:
    print(c.cnpj, c.state, c.test_passed, c.production.missing)
# state: "live", "ready", "platform_disabled", "plan_limit", "needs_test" ou "needs_setup"
```

A ativação em si é feita no painel; o cliente só consulta o estado.

## Uso por empresa

Para plataformas que repassam a cobrança aos próprios clientes: notas por empresa, CNPJ ativo e a parte de cada empresa.

```python
mes = sendnf.usage.current()  # mês corrente

relatorio = sendnf.usage.by_company(from_="2026-10-01", to="2026-11-01")  # `to` exclusivo
for linha in relatorio.data:
    print(linha.external_id, linha.active, linha.authorized)

csv = sendnf.usage.csv(from_="2026-10", to="2026-11")  # str
```

## Webhooks

Os endpoints são do modo da chave (teste ou produção) e só chaves da conta toda os gerenciam.

```python
endpoint = sendnf.webhooks.create({
    "url": "https://app.exemplo.com/webhooks/sendnf",
    "events": ["document.authorized", "document.rejected", "document.cancelled"],  # ou ["*"]
})
print(endpoint.secret)  # whsec_...: só volta aqui, guarde

sendnf.webhooks.list()
sendnf.webhooks.deliveries(endpoint.id)
sendnf.webhooks.redeliver(delivery_id)
sendnf.webhooks.test()  # envia um document.authorized de teste
sendnf.webhooks.remove(endpoint.id)
```

Eventos: `document.created`, `document.authorized`, `document.rejected`, `document.blocked`, `document.failed`,
`document.contingency`, `document.cancelled`, `document.cancel_denied`, `document.interrupted`, `certificate.expiring`,
`certificate.expired`.

### Verificar a assinatura

Cada entrega traz os headers `webhook-id`, `webhook-timestamp` e `webhook-signature` (HMAC-SHA256 no padrão
[Standard Webhooks](https://www.standardwebhooks.com/)). Verifique com o **corpo cru**, antes de fazer `json.loads`.
Entregas com mais de 5 minutos são recusadas (`tolerance_seconds` muda isso).

Com Flask:

```python
import json
import os

from flask import Flask, request
from sendnf import verify_webhook

app = Flask(__name__)


@app.post("/webhooks/sendnf")
def webhook_sendnf():
    corpo = request.get_data()  # bytes, sem parse
    ok = verify_webhook(
        secret=os.environ["SENDNF_WEBHOOK_SECRET"],
        id=request.headers.get("webhook-id", ""),
        timestamp=request.headers.get("webhook-timestamp", ""),
        signature=request.headers.get("webhook-signature", ""),
        body=corpo,
    )
    if not ok:
        return "", 400

    evento = json.loads(corpo)
    if evento["type"] == "document.authorized":
        marcar_nota_emitida(evento["data"]["reference"], evento["data"]["urls"]["pdf"])
    elif evento["type"] == "document.rejected":
        avisar_rejeicao(evento["data"]["reference"], evento["data"]["rejections"])
    return "", 204
```

Com FastAPI, leia o corpo cru com `await request.body()`:

```python
from fastapi import FastAPI, Request, Response

app = FastAPI()


@app.post("/webhooks/sendnf")
async def webhook_sendnf(request: Request) -> Response:
    corpo = await request.body()
    if not verify_webhook(
        secret=os.environ["SENDNF_WEBHOOK_SECRET"],
        id=request.headers.get("webhook-id", ""),
        timestamp=request.headers.get("webhook-timestamp", ""),
        signature=request.headers.get("webhook-signature", ""),
        body=corpo,
    ):
        return Response(status_code=400)
    evento = json.loads(corpo)
    ...
    return Response(status_code=204)
```

O mesmo evento pode chegar mais de uma vez: use `webhook-id` para ignorar repetidos.

## Para plataformas

Para ERPs, PDVs e sistemas que oferecem nota fiscal aos próprios clientes: cada cliente é uma empresa com `external_id`,
e você pode restringir uma chave a uma empresa no painel.

### Whitelabel

```python
marca = sendnf.branding.update({
    "enabled": True,
    "brand_name": "Sua Plataforma",
    "primary_color": "#0f62fe",
    "support_email": "suporte@exemplo.com",
    "allowed_origins": ["https://app.exemplo.com"],  # quem pode embutir a página de cadastro em iframe
})

# Domínio de envio dos e-mails da nota
com_dns = sendnf.branding.setup_domain("notas.exemplo.com")
print(com_dns.sending_domain.records if com_dns.sending_domain else None)  # registros DNS para publicar
sendnf.branding.verify_domain()
```

Também: `branding.get()` e `branding.remove_domain()`. O logo pode ir por `logo_url` ou em `logo_base64` (PNG ou JPEG
até 150 KB).

### Link de cadastro do lojista

Gere um link curto (24 h por padrão, até 7 dias) da página onde o próprio lojista envia o certificado, preenche
inscrição e códigos e vê o que falta, com a sua marca:

```python
link = sendnf.companies.create_onboarding_link(empresa.id, {
    "return_url": "https://app.exemplo.com/lojistas/42/notas",  # para redirecionamento
    "expires_in": 86400,  # segundos
})
print(link.url, link.expires_at)
```

Gere o link no servidor, na hora em que o lojista abre a tela: a chave de API nunca vai para o navegador. Para ler os
avisos que a página manda por `postMessage` quando está num iframe, veja `onboardingEvent` no
[`@sendnf/sdk`](https://www.npmjs.com/package/@sendnf/sdk).

## Erros

Qualquer resposta de erro da API vira um `SendNFError` com `status` (HTTP), `code`, `message` (em português) e `field`
(o campo com problema, quando houver). Falha de rede e tempo esgotado chegam como as exceções do httpx
(`httpx.TimeoutException`, `httpx.ConnectError`).

```python
from sendnf import SendNFError

try:
    sendnf.nfse.create(nota, idempotency_key=pedido_id, wait=25)
except SendNFError as erro:
    if erro.code == "company_not_live":   # chave nt_live_ numa empresa ainda não ativada
        ...
    elif erro.code == "plan_limit":       # o plano não permite mais empresas ou acabaram as notas reais do mês
        ...
    elif erro.code == "invalid_request":  # corpo inválido; erro.field diz qual campo
        print(erro.field, erro.message)
    else:
        raise
```

| `code` | HTTP | Significado |
|---|---|---|
| `invalid_request` | 400 | Corpo ou parâmetro inválido; `field` diz qual. |
| `unauthorized` | 401 | Chave ausente, inválida ou revogada. |
| `forbidden` | 403 | A chave não pode fazer isso (ex.: chave restrita a uma empresa cadastrando empresas). |
| `not_found` | 404 | Não existe, é de outra conta, do outro modo ou de uma empresa que a chave não enxerga. |
| `conflict` | 409 | Conflito, como `external_id` já usado por outra empresa. |
| `company_not_live` | 409 | Chave `nt_live_` numa empresa ainda não ativada para emitir de verdade. |
| `company_not_ready` | 409 | Ativação sem checklist completo ou sem nota de teste autorizada. |
| `plan_limit` | 402 | O plano não permite mais empresas ou acabaram as notas reais do mês. |
| `fiscal_profile_invalid` | 422 | Dado fiscal inválido (CPF/CNPJ, retenção com tomador pessoa física, regime…). |
| `fiscal_certificate_invalid` | 422 | Certificado ilegível, de outro CNPJ ou vencido. |
| `fiscal_document_not_authorized` | 409 | A ação exige uma nota autorizada (cancelar, substituir). |
| `fiscal_authority_unavailable` | 503 | Receita, prefeitura ou SEFAZ fora do ar; a nota fica na fila e é reenviada. |
| `rate_limited` | 429 | Acima de 600 requisições por minuto por chave. |

Rejeição do órgão **não** é exceção: a nota volta com `status == "rejected"` e o motivo em `rejections`.

## Rotas que o cliente não embrulha

O cliente cobre o caminho de integração (empresas, emissão, consulta, cancelamento, webhooks, whitelabel). Para as demais
rotas da [referência](https://sendnf.com/desenvolvedores/api/) (exportações, lotes, notas agendadas, links para o
contador…), use `request`, com a mesma autenticação e os mesmos erros. Ele devolve o JSON como `dict`:

```python
agendadas = sendnf.request("GET", "/v1/recurring-invoices")
```

## Tipos

Os modelos ficam em `sendnf` (e em `sendnf.models`): `FiscalDocument`, `Assessment`, `Problem`, `Guide`, `Company`,
`CancelResult`, `Substitution`, `GoLiveSummary`, `UsageSummary`, `UsageReport`, `Branding`, `WebhookEndpoint`,
`WebhookDelivery`, `OnboardingLink` e as entradas `NfseInput`, `NfceInput`, `NfeInput`, `NfeAbiInput`, `Taker`, `Line`,
`SubstitutionInput`, `CompanyCreateInput`, `CompanyUpdateInput`, `BrandingInput`…

Campos que a API acrescentar depois aparecem em `modelo.model_extra` (e como atributo) sem atualizar o pacote. As rotas e
os modelos são conferidos a cada mudança contra o OpenAPI da API (`tests/test_contract.py`).

## Suporte

Dúvidas de integração: suporte@sendnf.com ou https://sendnf.com/contato/.

## Licença

MIT
