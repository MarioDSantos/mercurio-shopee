"""
Analisador do posicionamento de ranking dos produtos.
"""


class AnalisadorRanking:

    def avaliar_produto(self, produto: dict) -> dict:
        """
        Retorna score de ranking estimado (0-100) e lista de melhorias.
        """
        score   = 100
        issues  = []

        titulo = produto.get("titulo", "")
        if len(titulo) < 60:
            score -= 15
            issues.append("Título curto (menos de 60 chars) — otimizar com mais keywords")
        elif len(titulo) < 100:
            score -= 5
            issues.append("Título pode ser mais longo (ideal 100-120 chars)")

        fotos = produto.get("num_fotos", 0)
        if fotos < 3:
            score -= 20
            issues.append(f"Poucas fotos ({fotos}) — adicionar até 9")
        elif fotos < 6:
            score -= 8
            issues.append(f"Adicionar mais fotos ({fotos}/9)")

        atributos_preenchidos = produto.get("pct_atributos_preenchidos", 100)
        if atributos_preenchidos < 50:
            score -= 20
            issues.append(f"Apenas {atributos_preenchidos}% dos atributos preenchidos")
        elif atributos_preenchidos < 80:
            score -= 10
            issues.append(f"{atributos_preenchidos}% dos atributos preenchidos — completar")

        avaliacao = produto.get("avaliacao", 5.0)
        if avaliacao < 4.0:
            score -= 20
            issues.append(f"Avaliação baixa ({avaliacao}) — responder avaliações negativas")
        elif avaliacao < 4.6:
            score -= 8
            issues.append(f"Avaliação abaixo do ideal ({avaliacao})")

        estoque = produto.get("estoque", 999)
        if estoque == 0:
            score -= 30
            issues.append("Estoque zerado — produto invisível no ranking")
        elif estoque < 5:
            score -= 10
            issues.append(f"Estoque crítico ({estoque} un) — reabastecer urgente")

        return {
            "produto": produto.get("nome", "?"),
            "score": max(0, score),
            "issues": issues,
            "prioridade": "alta" if score < 50 else "media" if score < 75 else "baixa",
        }
