"""
Inteligência competitiva: monitorar rivais, identificar gaps e replicar vencedores.
Corresponde ao módulo "Intel. competitiva" do diagrama de arquitetura.
"""

from typing import Optional


class AnalisadorCompetitivo:
    """
    Três capacidades principais (conforme diagrama de arquitetura):
      1. Monitorar rivais       — comparar métricas chave vs concorrentes
      2. Gap de oportunidade    — identificar onde o cliente perde para rivais
      3. Replicar vencedores    — extrair padrões dos concorrentes em alta
    """

    # ──────────────────────────────────────────────────────────
    # 1. MONITORAR RIVAIS
    # ──────────────────────────────────────────────────────────

    def monitorar_rivais(self, dados_loja: dict, dados_concorrentes: list[dict]) -> str:
        """Comparação direta de métricas entre o cliente e os principais concorrentes."""
        if not dados_concorrentes:
            return "Dados de concorrentes não disponíveis."

        nome  = dados_loja.get("nome_loja", "Loja analisada")
        linhas = [f"### Monitoramento de Rivais — {nome}\n"]

        # Ranking de concorrentes por vendas
        rivais = sorted(
            dados_concorrentes,
            key=lambda c: c.get("vendas_30d", 0),
            reverse=True
        )[:5]

        preco_cliente = dados_loja.get("preco_medio", 0)
        aval_cliente  = dados_loja.get("avaliacao", 0)
        vendas_cliente = dados_loja.get("vendas_30d", 0)

        linhas.append(
            f"**Cliente:** {nome} | "
            f"Preço médio: R${preco_cliente:.2f} | "
            f"Avaliação: {aval_cliente} | "
            f"Vendas/30d: {vendas_cliente}\n"
        )
        linhas.append("**Top concorrentes:**")

        for c in rivais:
            preco_c  = c.get("preco_medio", 0)
            aval_c   = c.get("avaliacao", 0)
            vendas_c = c.get("vendas_30d", 0)

            # Indicadores rápidos
            preco_flag  = "🔴 mais caro" if preco_cliente > preco_c * 1.1 else ("🟢 mais barato" if preco_cliente < preco_c * 0.9 else "🟡 similar")
            aval_flag   = "🔴 abaixo" if aval_cliente < aval_c - 0.3 else "🟢 ok"
            vendas_flag = "🔴 menos" if vendas_cliente < vendas_c * 0.7 else "🟢 ok"

            linhas.append(
                f"\n- **{c.get('nome', '?')}** | "
                f"Preço: R${preco_c:.2f} ({preco_flag}) | "
                f"Aval: {aval_c} ({aval_flag}) | "
                f"Vendas/30d: {vendas_c} ({vendas_flag})"
            )

        return "\n".join(linhas)

    # ──────────────────────────────────────────────────────────
    # 2. GAP DE OPORTUNIDADE
    # ──────────────────────────────────────────────────────────

    def gap_oportunidade(self, dados_loja: dict, dados_concorrentes: list[dict]) -> list[dict]:
        """
        Identifica onde o cliente está perdendo para os concorrentes.
        Retorna lista de gaps ordenados por impacto potencial.
        """
        gaps = []

        if not dados_concorrentes:
            return gaps

        # Calcular médias dos concorrentes
        precos  = [c.get("preco_medio", 0) for c in dados_concorrentes if c.get("preco_medio")]
        avals   = [c.get("avaliacao", 0) for c in dados_concorrentes if c.get("avaliacao")]
        fotos   = [c.get("qtd_fotos", 0) for c in dados_concorrentes if c.get("qtd_fotos")]
        vendas  = [c.get("vendas_30d", 0) for c in dados_concorrentes if c.get("vendas_30d")]

        media_preco  = sum(precos)  / len(precos)  if precos  else 0
        media_aval   = sum(avals)   / len(avals)   if avals   else 0
        media_fotos  = sum(fotos)   / len(fotos)   if fotos   else 0
        media_vendas = sum(vendas)  / len(vendas)  if vendas  else 0

        # Verificar cada gap
        preco_cliente = dados_loja.get("preco_medio", 0)
        if preco_cliente and media_preco and preco_cliente > media_preco * 1.15:
            diff = ((preco_cliente - media_preco) / media_preco) * 100
            gaps.append({
                "gap":           "Preço acima do mercado",
                "descricao":     f"Preço {diff:.0f}% acima da média dos concorrentes (R${media_preco:.2f})",
                "impacto":       "alto",
                "sugestao":      f"Reduzir para R${media_preco * 1.05:.2f} ou justificar com diferenciais",
            })

        aval_cliente = dados_loja.get("avaliacao", 0)
        if aval_cliente and media_aval and aval_cliente < media_aval - 0.3:
            gaps.append({
                "gap":       "Avaliação abaixo dos rivais",
                "descricao": f"Avaliação {aval_cliente} vs média dos concorrentes {media_aval:.1f}",
                "impacto":   "alto",
                "sugestao":  "Melhorar atendimento pós-venda, responder avaliações negativas",
            })

        fotos_cliente = dados_loja.get("qtd_fotos_media", 0)
        if fotos_cliente and media_fotos and fotos_cliente < media_fotos - 1:
            gaps.append({
                "gap":       "Poucas fotos nos produtos",
                "descricao": f"Média de {fotos_cliente:.0f} fotos vs {media_fotos:.0f} dos concorrentes",
                "impacto":   "médio",
                "sugestao":  f"Adicionar fotos até atingir média de {media_fotos:.0f} por produto",
            })

        vendas_cliente = dados_loja.get("vendas_30d", 0)
        if vendas_cliente and media_vendas and vendas_cliente < media_vendas * 0.5:
            gaps.append({
                "gap":       "Volume de vendas muito abaixo dos rivais",
                "descricao": f"{vendas_cliente} vs média de {media_vendas:.0f} vendas/30d",
                "impacto":   "muito_alto",
                "sugestao":  "Revisar ranking dos produtos, ativar promoções, investir em Shopee Ads",
            })

        # Atributos preenchidos
        atributos_pct = dados_loja.get("atributos_preenchidos_pct", 100)
        if atributos_pct < 80:
            gaps.append({
                "gap":       "Atributos de categoria incompletos",
                "descricao": f"Apenas {atributos_pct:.0f}% dos atributos preenchidos",
                "impacto":   "médio",
                "sugestao":  "Preencher todos os atributos obrigatórios e opcionais de cada categoria",
            })

        # Ordenar por impacto
        ordem = {"muito_alto": 0, "alto": 1, "médio": 2, "baixo": 3}
        gaps.sort(key=lambda g: ordem.get(g["impacto"], 9))
        return gaps

    def gap_oportunidade_texto(self, dados_loja: dict, dados_concorrentes: list[dict]) -> str:
        """Versão em texto do gap de oportunidade para incluir em relatórios."""
        gaps = self.gap_oportunidade(dados_loja, dados_concorrentes)
        if not gaps:
            return "Nenhum gap crítico identificado em relação aos concorrentes."

        linhas = ["### Gaps de Oportunidade vs Concorrentes\n"]
        icons  = {"muito_alto": "🔴", "alto": "🔴", "médio": "🟡", "baixo": "🟢"}
        for g in gaps:
            icon = icons.get(g["impacto"], "⚪")
            linhas.append(f"{icon} **{g['gap']}**")
            linhas.append(f"   {g['descricao']}")
            linhas.append(f"   ➡️  {g['sugestao']}\n")
        return "\n".join(linhas)

    # ──────────────────────────────────────────────────────────
    # 3. REPLICAR VENCEDORES
    # ──────────────────────────────────────────────────────────

    def replicar_vencedores(self, dados_concorrentes: list[dict]) -> str:
        """
        Extrai padrões dos concorrentes com maior performance
        para replicar as melhores práticas na loja do cliente.
        """
        if not dados_concorrentes:
            return "Dados insuficientes para identificar padrões dos vencedores."

        # Top 3 por vendas
        vencedores = sorted(
            dados_concorrentes,
            key=lambda c: c.get("vendas_30d", 0),
            reverse=True
        )[:3]

        linhas = ["### Padrões dos Vencedores a Replicar\n"]

        for v in vencedores:
            linhas.append(f"**{v.get('nome', '?')}** — {v.get('vendas_30d', '?')} vendas/30d")

            # Padrões de título
            titulo = v.get("titulo_produto", "")
            if titulo:
                tamanho = len(titulo)
                linhas.append(f"  • Título: {tamanho} chars — exemplo: \"{titulo[:60]}...\"")

            # Padrão de preço
            preco = v.get("preco_medio")
            if preco:
                linhas.append(f"  • Preço médio: R${preco:.2f}")

            # Padrão de fotos
            fotos = v.get("qtd_fotos")
            if fotos:
                linhas.append(f"  • Fotos por produto: {fotos}")

            # Promoções ativas
            promocoes = v.get("promocoes_ativas", [])
            if promocoes:
                linhas.append(f"  • Promoções: {', '.join(promocoes)}")

            # Frete grátis
            frete_gratis = v.get("frete_gratis", False)
            if frete_gratis:
                linhas.append(f"  • Frete grátis: SIM ✅")

            linhas.append("")  # linha em branco entre concorrentes

        linhas.append("> Adaptar estes padrões à realidade da loja, respeitando margem e políticas Shopee.")
        return "\n".join(linhas)

    # ──────────────────────────────────────────────────────────
    # MÉTODO LEGADO — mantido para compatibilidade
    # ──────────────────────────────────────────────────────────

    def comparar(self, dados_loja: dict, dados_concorrentes: list[dict]) -> str:
        """Relatório consolidado de inteligência competitiva."""
        secoes = [
            self.monitorar_rivais(dados_loja, dados_concorrentes),
            "",
            self.gap_oportunidade_texto(dados_loja, dados_concorrentes),
            "",
            self.replicar_vencedores(dados_concorrentes),
        ]
        return "\n".join(secoes)
