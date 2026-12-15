import base64
import hashlib
import hmac
import time

import pytest

from sendnf import verify_webhook

KEY = b"chave-de-teste-do-webhook-32-byt"
SECRET = "whsec_" + base64.b64encode(KEY).decode()
BODY = '{"type":"document.authorized","data":{"reference":"pedido-1042","nome":"Maria Silva"}}'


def sign(msg_id: str, timestamp: str, body: str, key: bytes = KEY) -> str:
    mac = hmac.new(key, f"{msg_id}.{timestamp}.{body}".encode(), hashlib.sha256).digest()
    return "v1," + base64.b64encode(mac).decode()


def test_assinatura_certa() -> None:
    ts = str(int(time.time()))
    assert verify_webhook(SECRET, "msg_1", ts, sign("msg_1", ts, BODY), BODY)
    # corpo em bytes (request.get_data() do Flask, await request.body() do FastAPI)
    assert verify_webhook(secret=SECRET, id="msg_1", timestamp=ts, signature=sign("msg_1", ts, BODY), body=BODY.encode())


def test_corpo_com_acento_em_utf8() -> None:
    ts = str(int(time.time()))
    body = '{"nome":"João Ação"}'
    assert verify_webhook(SECRET, "msg_1", ts, sign("msg_1", ts, body), body.encode("utf-8"))


def test_varias_assinaturas_separadas_por_espaco() -> None:
    ts = str(int(time.time()))
    other = sign("msg_1", ts, BODY, key=b"outra-chave")
    assert verify_webhook(SECRET, "msg_1", ts, f"{other} {sign('msg_1', ts, BODY)}", BODY)
    assert not verify_webhook(SECRET, "msg_1", ts, other, BODY)


def test_recusa_corpo_id_ou_segredo_diferente() -> None:
    ts = str(int(time.time()))
    signature = sign("msg_1", ts, BODY)
    assert not verify_webhook(SECRET, "msg_1", ts, signature, BODY + " ")
    assert not verify_webhook(SECRET, "msg_2", ts, signature, BODY)
    assert not verify_webhook("whsec_" + base64.b64encode(b"outra").decode(), "msg_1", ts, signature, BODY)
    assert not verify_webhook(SECRET, "msg_1", ts, "v1,", BODY)
    assert not verify_webhook(SECRET, "msg_1", ts, "", BODY)


def test_segredo_sem_prefixo_tambem_vale() -> None:
    ts = str(int(time.time()))
    assert verify_webhook(base64.b64encode(KEY).decode(), "msg_1", ts, sign("msg_1", ts, BODY), BODY)


def test_tolerancia_de_tempo() -> None:
    now = 1_800_000_000.0
    old = str(int(now) - 301)
    assert not verify_webhook(SECRET, "msg_1", old, sign("msg_1", old, BODY), BODY, now=now)
    assert verify_webhook(SECRET, "msg_1", old, sign("msg_1", old, BODY), BODY, tolerance_seconds=600, now=now)
    future = str(int(now) + 301)
    assert not verify_webhook(SECRET, "msg_1", future, sign("msg_1", future, BODY), BODY, now=now)
    edge = str(int(now) - 300)
    assert verify_webhook(SECRET, "msg_1", edge, sign("msg_1", edge, BODY), BODY, now=now)


def test_timestamp_invalido() -> None:
    for ts in ["", "abc", "nan"]:
        assert not verify_webhook(SECRET, "msg_1", ts, sign("msg_1", ts, BODY), BODY)


def test_segredo_invalido_da_erro() -> None:
    ts = str(int(time.time()))
    with pytest.raises(ValueError, match="Segredo de webhook inválido"):
        verify_webhook("whsec_não-é-base64!", "msg_1", ts, sign("msg_1", ts, BODY), BODY)
