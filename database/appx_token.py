import os

_raw_tokens = os.getenv("APPX_TOKENS", "")
APPX = {token.strip() for token in _raw_tokens.split(",") if token.strip()}
