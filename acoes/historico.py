"""
Histórico de ações executadas pelo MERCURIO.
Persiste em JSON com append; nunca sobrescreve entradas antigas.
"""

import json
from datetime import datetime
from pathlib import Path


class HistoricoAcoes:

    def __init__(self, pasta: str = "dados/historico"):
        self.pasta = Path(pasta)
        self.pasta.mkdir(parents=True, exist_ok=True)
        self.arquivo = self.pasta / "acoes.json"

    def registrar(self, acao: dict, resultado: dict, aprovado_por: str = "auto"):
        registro = {
            "timestamp":    datetime.now().isoformat(),
            "id":           acao.get("id", "?"),
            "titulo":       acao.get("titulo", "?"),
            "tipo":         acao.get("tipo", "?"),
            "risco":        acao.get("risco", "?"),
            "emoji":        acao.get("emoji", "?"),
            "produto":      acao.get("produto", "?"),
            "produto_id":   acao.get("produto_id"),
            "aprovado_por": aprovado_por,
            "sucesso":      resultado.get("sucesso", False),
            "mensagem":     resultado.get("mensagem", ""),
            "simulado":     resultado.get("simulado", False),
        }
        historico = self._carregar()
        historico.append(registro)
        self._salvar(historico)

    def ultimos(self, n: int = 20) -> list[dict]:
        return self._carregar()[-n:]

    def tudo(self) -> list[dict]:
        return self._carregar()

    def _carregar(self) -> list[dict]:
        if not self.arquivo.exists():
            return []
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def _salvar(self, historico: list[dict]):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(historico, f, ensure_ascii=False, indent=2)
