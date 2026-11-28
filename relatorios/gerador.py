"""
Gerador de relatórios do MERCURIO.
Salva relatórios em Markdown com timestamp.
"""

from datetime import datetime
from pathlib import Path


class GeradorRelatorio:

    def __init__(self, pasta: str = "dados/relatorios"):
        self.pasta = Path(pasta)
        self.pasta.mkdir(parents=True, exist_ok=True)

    def salvar(self, nome_loja: str, conteudo: str) -> Path:
        slug  = nome_loja.lower().replace(" ", "-").replace("/", "-")[:30]
        stamp = datetime.now().strftime("%Y%m%d-%H%M")
        path  = self.pasta / f"{stamp}_{slug}.md"
        path.write_text(conteudo, encoding="utf-8")
        print(f"\n  📄 Relatório salvo em: {path}")
        return path

    def gerar_diagnostico(self, nome_loja: str, diagnostico: str, plano: list) -> str:
        linhas_plano = ""
        for a in plano:
            linhas_plano += f"- {a.get('emoji','?')} **{a.get('titulo','?')}** — {a.get('detalhe','')}\n"

        conteudo = f"""# Diagnóstico — {nome_loja}
*Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')} pelo MERCURIO DA SHOPEE*

---

{diagnostico}

---

## Plano de Ações Sugerido

{linhas_plano if linhas_plano else '_Nenhuma ação identificada._'}

---
*MERCURIO DA SHOPEE — TechnoSerg Engenharia*
"""
        self.salvar(nome_loja, conteudo)
        return conteudo
