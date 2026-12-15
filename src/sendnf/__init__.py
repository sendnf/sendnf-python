"""Cliente Python da API do SendNF: emita NFS-e, NFC-e e NF-e pelo seu sistema.

Documentação: https://sendnf.com/desenvolvedores/
"""

from . import models
from ._client import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, SendNF
from ._errors import SendNFError
from ._version import __version__
from ._webhooks import verify_webhook
from .models import *  # noqa: F403

__all__ = [
    "SendNF",
    "SendNFError",
    "verify_webhook",
    "models",
    "DEFAULT_BASE_URL",
    "DEFAULT_TIMEOUT",
    "__version__",
]
__all__ += models.__all__
