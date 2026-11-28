"""
Análise competitiva: compara a loja do cliente com concorrentes em alta.
"""

from typing import Optional


class AnalisadorCompetitivo:

    def comparar(self, dados_loja: dict, dados_concorrentes: list[dict]) -> str:
        if not dados_concorrentes:
            return "Dados de concorrentes não disponíveis para análise comparativa."

        nome = dados_loja.get("nome_loja", "Loja analisada")
        linhas = [f"### Análise Competitiva — {nome}\n"]

        # Comparar preços
        preco_cliente = dados_loja.get("preco_medio")
        if preco_cliente:
            precos_conc  = [c.get("preco_medio") for c in dados_concorrentes if c.get("preco_medio")]
            if precos_conc:
                preco_medio_conc = sum(precos_conc) / len(precos_conc)
                diff = ((preco_cliente - preco_medio_conc) / preco_medio_conc) * 100
                if diff > 15:
                    linhas.append(f"🔴 Preço {diff:.0f}% acima da média dos concorrentes (R${preco_medio_conc:.2f})")
                elif diff > 5:
                    linhas.append(f"🟡 Preço {diff:.0f}% acima da média dos concorrentes")
                elif diff < -5:
                    linhas.append(f"🟢 Preço {abs(diff):.0f}% abaixo da média — vantagem competitiva")
                else:
                    linhas.append(f"🟢 Preço alinhado com o mercado (±{abs(diff):.0f}%)")

        # Top concorrentes por vendas
        conc_ordenados = sorted(
            dados_concorrentes,
            key=lambda c: c.get("vendas_30d", 0),
            reverse=True
        )[:3]

        if conc_ordenados:
            linhas.append("\n**Top concorrentes em vendas:**")
            for c in conc_ordenados:
                linhas.append(
                    f"- {c.get('nome', '?')} — "
                    f"{c.get('vendas_30d', '?')} vendas/30d, "
                    f"R${c.get('preco_medio', '?')}"
                )

        return "\n".join(linhas)
