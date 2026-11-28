"""
Fila de aprovação para ações de médio risco (🟡).
Persiste em JSON para sobreviver entre execuções.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path


class FilaAprovacao:

    def __init__(self, pasta: str = "dados/aprovacoes"):
        self.pasta = Path(pasta)
        self.pasta.mkdir(parents=True, exist_ok=True)
        self.arquivo = self.pasta / "pendentes.json"

    def enfileirar(self, acao: dict):
        if "id" not in acao or not acao["id"]:
            acao["id"] = str(uuid.uuid4())[:8]
        acao.setdefault("emoji", "🟡")
        acao["enfileirado_em"] = datetime.now().isoformat()

        pendentes = self._carregar()
        # Evitar duplicata pelo id
        if not any(p["id"] == acao["id"] for p in pendentes):
            pendentes.append(acao)
            self._salvar(pendentes)

    def listar_pendentes(self) -> list[dict]:
        return self._carregar()

    def rejeitar(self, acao_id: str):
        pendentes = [p for p in self._carregar() if p["id"] != acao_id]
        self._salvar(pendentes)

    def remover(self, acao_id: str):
        self.rejeitar(acao_id)

    def _carregar(self) -> list[dict]:
        if not self.arquivo.exists():
            return []
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def _salvar(self, pendentes: list[dict]):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(pendentes, f, ensure_ascii=False, indent=2)
