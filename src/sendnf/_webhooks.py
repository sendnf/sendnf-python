import base64
import binascii
import hashlib
import hmac
import time
from typing import Optional, Union


def verify_webhook(
    secret: str,
    id: str,
    timestamp: str,
    signature: str,
    body: Union[str, bytes],
    tolerance_seconds: float = 300,
    *,
    now: Optional[float] = None,
) -> bool:
    """Confere a assinatura de uma entrega de webhook (padrão Standard Webhooks).

    Passe os headers ``webhook-id``, ``webhook-timestamp`` e ``webhook-signature`` e o **corpo cru** da requisição
    (antes de qualquer ``json.loads``). Devolve ``False`` se nenhuma assinatura confere ou se a entrega tem mais de
    ``tolerance_seconds`` (padrão: 5 minutos) de diferença do relógio local.

    A assinatura é ``v1,<base64>`` do HMAC-SHA256 de ``"{id}.{timestamp}.{body}"`` com o segredo (base64 depois do
    prefixo ``whsec_``); o header pode trazer várias, separadas por espaço.
    """
    try:
        sent_at = float(timestamp)
    except (TypeError, ValueError):
        return False
    current = time.time() if now is None else now
    age = abs(current - sent_at)
    if age != age or age > tolerance_seconds:  # age != age: NaN
        return False
    encoded = secret[len("whsec_") :] if secret.startswith("whsec_") else secret
    try:
        key = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("Segredo de webhook inválido: use o valor whsec_... devolvido por webhooks.create.") from error
    payload = body.encode("utf-8") if isinstance(body, str) else bytes(body)
    mac = hmac.new(key, f"{id}.{timestamp}.".encode("utf-8") + payload, hashlib.sha256).digest()
    expected = ("v1," + base64.b64encode(mac).decode("ascii")).encode("ascii")
    found = False
    for candidate in signature.split(" "):
        if hmac.compare_digest(candidate.encode("utf-8"), expected):
            found = True
    return found
