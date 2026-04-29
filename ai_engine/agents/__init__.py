import os


def __init__(self):
    self.provider = os.getenv('LLM_PROVIDER', 'openai').lower()
    self.client = None
    self.model = None
    self._configurar_cliente()