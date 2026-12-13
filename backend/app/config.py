"""Configuração lida de variáveis de ambiente. Nenhum segredo fica no código."""
import os
from dataclasses import dataclass


def _bool(nome: str, padrao: bool) -> bool:
    v = os.getenv(nome)
    if v is None:
        return padrao
    return v.strip().lower() in {"1", "true", "sim", "yes", "on"}


@dataclass
class Config:
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    transparencia_api_key: str = os.getenv("TRANSPARENCIA_API_KEY", "")
    # Permite simular falhas (parcial, erro de API, erro do modelo) para a demonstração.
    demo_falhas: bool = _bool("DEMO_FALHAS", True)
    http_timeout_s: float = float(os.getenv("HTTP_TIMEOUT_S", "8"))
    # Limites de uso (números de demonstração, não decisão de negócio).
    cota_consultas_mes: int = int(os.getenv("COTA_CONSULTAS_MES", "50"))
    max_linhas_planilha: int = int(os.getenv("MAX_LINHAS_PLANILHA", "200"))
    max_atualizacoes_dia: int = int(os.getenv("MAX_ATUALIZACOES_DIA", "3"))
    max_chamadas_llm_sessao: int = int(os.getenv("MAX_CHAMADAS_LLM_SESSAO", "80"))
    max_iteracoes_agente: int = int(os.getenv("MAX_ITERACOES_AGENTE", "6"))
    max_valor_venda: float = float(os.getenv("MAX_VALOR_VENDA", "100000"))
    max_sessoes: int = int(os.getenv("MAX_SESSOES", "500"))

    @property
    def llm_ativo(self) -> bool:
        return bool(self.gemini_api_key)


config = Config()
