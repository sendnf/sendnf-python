from typing import Optional


class SendNFError(Exception):
    """Resposta de erro da API: ``{"error": {"code", "message", "field"}}``.

    - ``status``: código HTTP.
    - ``code``: código do erro (``invalid_request``, ``company_not_live``, ``plan_limit``...).
    - ``message``: mensagem em português.
    - ``field``: o campo com problema, quando houver.

    Rejeição do órgão não é exceção: a nota volta com ``status == "rejected"`` e o motivo em ``rejections``.
    """

    def __init__(self, status: int, code: str, message: str, field: Optional[str] = None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.field = field

    def __repr__(self) -> str:
        return f"SendNFError(status={self.status!r}, code={self.code!r}, message={self.message!r}, field={self.field!r})"
