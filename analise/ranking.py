"""
Conhecimento sobre o algoritmo de ranking da Shopee.
Usado para diagnosticar por que um produto está mal posicionado
e gerar recomendações específicas de otimização.
Portado do MIDAS DA SHOPEE — mesmo motor de conhecimento.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AnaliseRanking:
    """Resultado da análise de posicionamento de um produto ou saúde de loja."""
    pontuacao_total: float = 0.0
    fatores_ok: list[str] = field(default_factory=list)
    fatores_alerta: list[str] = field(default_factory=list)
    fatores_criticos: list[str] = field(default_factory=list)
    acoes_recomendadas: list[str] = field(default_factory=list)


class AnalisadorRanking:
    """
    Avalia os fatores que afetam o posicionamento de um produto
    nos resultados de busca da Shopee e gera um relatório diagnóstico.
    Implementação completa — equivalente ao MIDAS.
    """

    # Pesos de cada fator no ranking (soma = 100)
    PESOS = {
        "relevancia_busca": 30,
        "velocidade_vendas": 25,
        "conversao_engajamento": 20,
        "avaliacoes_reputacao": 15,
        "performance_loja": 10,
    }

    # Benchmarks mínimos para cada indicador
    BENCHMARKS = {
        "ctr": {"ruim": 1.0, "regular": 3.0, "bom": 5.0},
        "taxa_conversao": {"ruim": 0.5, "regular": 1.5, "bom": 3.0},
        "avaliacao": {"critico": 4.0, "alerta": 4.6, "bom": 4.8},
        "total_reviews": {"baixo": 10, "regular": 50, "bom": 200},
        "taxa_resposta": {"critico": 90, "alerta": 95, "bom": 98},
        "envio_prazo": {"critico": 90, "alerta": 95, "bom": 98},
    }

    # ──────────────────────────────────────────────────────────────
    # AVALIAÇÃO RÁPIDA (compatibilidade com código anterior)
    # ──────────────────────────────────────────────────────────────

    def avaliar_produto(self, produto: dict) -> dict:
        """Score rápido de ranking 0-100 e lista de melhorias por produto."""
        score  = 100
        issues = []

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
            "produto":    produto.get("nome", "?"),
            "score":      max(0, score),
            "issues":     issues,
            "prioridade": "alta" if score < 50 else "media" if score < 75 else "baixa",
        }

    # ──────────────────────────────────────────────────────────────
    # AVALIAÇÃO DE TÍTULO (SEO)
    # ──────────────────────────────────────────────────────────────

    def avaliar_titulo(self, titulo: str, keyword_principal: str) -> dict:
        """
        Avalia a qualidade SEO do título de um produto.

        Returns:
            dict com 'pontuacao' (0-100), 'problemas' e 'sugestoes'.
        """
        problemas = []
        sugestoes = []
        pontuacao = 100

        comprimento = len(titulo)
        if comprimento < 60:
            problemas.append(f"Título muito curto ({comprimento} chars). Use os 120 caracteres disponíveis.")
            pontuacao -= 20
        elif comprimento < 90:
            sugestoes.append(f"Título com {comprimento} chars. Pode expandir até 120 para mais keywords.")
            pontuacao -= 10
        elif comprimento > 120:
            problemas.append(f"Título com {comprimento} chars — acima do limite de 120. Shopee trunca o restante.")
            pontuacao -= 15

        titulo_lower = titulo.lower()
        keyword_lower = keyword_principal.lower()
        if titulo_lower.startswith(keyword_lower):
            pass
        elif keyword_lower in titulo_lower[:40]:
            sugestoes.append(f"Mover '{keyword_principal}' para o início do título aumenta relevância.")
            pontuacao -= 10
        elif keyword_lower not in titulo_lower:
            problemas.append(f"Keyword principal '{keyword_principal}' não está no título!")
            pontuacao -= 30

        chars_spam = ["★", "☆", "✓", "✔", "♥", "→", "▶", "◆"]
        chars_encontrados = [c for c in chars_spam if c in titulo]
        if chars_encontrados:
            problemas.append(f"Caracteres especiais '{' '.join(chars_encontrados)}' podem ser considerados spam.")
            pontuacao -= 15

        superlativos = ["melhor", "único", "mais barato", "original", "exclusivo", "garantido"]
        super_encontrados = [s for s in superlativos if s.lower() in titulo_lower]
        if super_encontrados:
            problemas.append(f"Termos proibidos detectados: {', '.join(super_encontrados)}. Risco de remoção.")
            pontuacao -= 20

        exclamacoes = titulo.count("!")
        interrogacoes = titulo.count("?")
        if exclamacoes + interrogacoes > 1:
            problemas.append(f"Pontuação excessiva ({exclamacoes}! e {interrogacoes}?). Remover.")
            pontuacao -= 10

        return {
            "pontuacao":        max(0, pontuacao),
            "comprimento":      comprimento,
            "keyword_no_inicio": titulo_lower.startswith(keyword_lower),
            "problemas":        problemas,
            "sugestoes":        sugestoes,
        }

    # ──────────────────────────────────────────────────────────────
    # AVALIAÇÃO DE MÉTRICAS DE PRODUTO
    # ──────────────────────────────────────────────────────────────

    def avaliar_metricas_produto(
        self,
        ctr: Optional[float] = None,
        taxa_conversao: Optional[float] = None,
        total_reviews: Optional[int] = None,
        avaliacao_media: Optional[float] = None,
    ) -> AnaliseRanking:
        """
        Avalia as métricas de performance de um produto.

        Args:
            ctr: Taxa de clique em % (visualizações → cliques).
            taxa_conversao: Taxa de conversão em % (visitas → compras).
            total_reviews: Total de avaliações com texto.
            avaliacao_media: Nota média de 1 a 5.
        """
        analise = AnaliseRanking()
        pontos  = 0

        if ctr is not None:
            if ctr >= self.BENCHMARKS["ctr"]["bom"]:
                analise.fatores_ok.append(f"CTR excelente: {ctr:.1f}% (benchmark: >{self.BENCHMARKS['ctr']['bom']}%)")
                pontos += 20
            elif ctr >= self.BENCHMARKS["ctr"]["regular"]:
                analise.fatores_alerta.append(f"CTR regular: {ctr:.1f}%. Melhorar foto principal e preço pode aumentar.")
                pontos += 12
            else:
                analise.fatores_criticos.append(f"CTR baixo: {ctr:.1f}%. Foto principal e preço são os principais drivers.")
                analise.acoes_recomendadas.append("Trocar foto principal por imagem mais atrativa (fundo branco, produto grande)")
                analise.acoes_recomendadas.append("Revisar preço vs. concorrentes na categoria")
                pontos += 4

        if taxa_conversao is not None:
            if taxa_conversao >= self.BENCHMARKS["taxa_conversao"]["bom"]:
                analise.fatores_ok.append(f"Conversão excelente: {taxa_conversao:.1f}%")
                pontos += 20
            elif taxa_conversao >= self.BENCHMARKS["taxa_conversao"]["regular"]:
                analise.fatores_alerta.append(f"Conversão regular: {taxa_conversao:.1f}%. Descrever melhor os diferenciais.")
                pontos += 12
            else:
                analise.fatores_criticos.append(f"Conversão muito baixa: {taxa_conversao:.1f}%. Requer ação urgente.")
                analise.acoes_recomendadas.append("Adicionar frete grátis (maior driver de conversão no Brasil)")
                analise.acoes_recomendadas.append("Adicionar cupom de desconto na primeira compra")
                analise.acoes_recomendadas.append("Melhorar descrição com diferenciais claros e fotos de qualidade")
                pontos += 4

        if total_reviews is not None:
            if total_reviews >= self.BENCHMARKS["total_reviews"]["bom"]:
                analise.fatores_ok.append(f"Volume de avaliações bom: {total_reviews} reviews")
                pontos += 15
            elif total_reviews >= self.BENCHMARKS["total_reviews"]["regular"]:
                analise.fatores_alerta.append(f"Avaliações moderadas: {total_reviews}. Continuar incentivando.")
                pontos += 10
            else:
                analise.fatores_criticos.append(f"Poucas avaliações: {total_reviews}. Produto com baixa credibilidade.")
                analise.acoes_recomendadas.append("Usar Shopee Coins para incentivar primeiras avaliações")
                analise.acoes_recomendadas.append("Enviar mensagem pós-entrega solicitando avaliação")
                pontos += 3

        if avaliacao_media is not None:
            if avaliacao_media >= self.BENCHMARKS["avaliacao"]["bom"]:
                analise.fatores_ok.append(f"Avaliação excelente: {avaliacao_media:.1f}/5")
                pontos += 15
            elif avaliacao_media >= self.BENCHMARKS["avaliacao"]["alerta"]:
                analise.fatores_alerta.append(f"Avaliação boa mas pode melhorar: {avaliacao_media:.1f}/5")
                pontos += 10
            elif avaliacao_media >= self.BENCHMARKS["avaliacao"]["critico"]:
                analise.fatores_criticos.append(f"Avaliação abaixo do ideal: {avaliacao_media:.1f}/5. Responder avaliações negativas.")
                pontos += 5
            else:
                analise.fatores_criticos.append(f"Avaliação crítica: {avaliacao_media:.1f}/5. Risco de punição do algoritmo.")
                analise.acoes_recomendadas.append("Responder TODAS as avaliações negativas publicamente")
                analise.acoes_recomendadas.append("Investigar causa das avaliações ruins (qualidade, entrega, descrição)")

        analise.pontuacao_total = min(100, pontos)
        return analise

    # ──────────────────────────────────────────────────────────────
    # AVALIAÇÃO DE SAÚDE DA LOJA
    # ──────────────────────────────────────────────────────────────

    def avaliar_saude_loja(
        self,
        taxa_resposta: Optional[float] = None,
        tempo_resposta_horas: Optional[float] = None,
        envio_prazo: Optional[float] = None,
        taxa_cancelamento: Optional[float] = None,
        taxa_devolucao: Optional[float] = None,
        pontos_penalizacao: Optional[int] = None,
    ) -> AnaliseRanking:
        """
        Avalia a saúde geral da conta Shopee.
        Problemas aqui afetam TODOS os produtos da loja.
        """
        analise = AnaliseRanking()

        if taxa_resposta is not None:
            if taxa_resposta >= self.BENCHMARKS["taxa_resposta"]["bom"]:
                analise.fatores_ok.append(f"Taxa de resposta ótima: {taxa_resposta:.0f}%")
            elif taxa_resposta >= self.BENCHMARKS["taxa_resposta"]["alerta"]:
                analise.fatores_alerta.append(f"Taxa de resposta aceitável: {taxa_resposta:.0f}%. Meta: >98%")
            else:
                analise.fatores_criticos.append(f"Taxa de resposta baixa: {taxa_resposta:.0f}%. Risco de penalização!")
                analise.acoes_recomendadas.append("Ativar respostas automáticas para mensagens fora do horário")
                analise.acoes_recomendadas.append("Verificar se há mensagens não lidas acumuladas")

        if tempo_resposta_horas is not None:
            if tempo_resposta_horas <= 1:
                analise.fatores_ok.append(f"Tempo de resposta excelente: {tempo_resposta_horas:.1f}h")
            elif tempo_resposta_horas <= 12:
                analise.fatores_alerta.append(f"Tempo de resposta pode melhorar: {tempo_resposta_horas:.1f}h. Meta: <1h")
            else:
                analise.fatores_criticos.append(f"Tempo de resposta alto: {tempo_resposta_horas:.1f}h. Reduzir urgentemente.")

        if envio_prazo is not None:
            if envio_prazo >= self.BENCHMARKS["envio_prazo"]["bom"]:
                analise.fatores_ok.append(f"Envio no prazo excelente: {envio_prazo:.0f}%")
            elif envio_prazo >= self.BENCHMARKS["envio_prazo"]["critico"]:
                analise.fatores_alerta.append(f"Envio no prazo abaixo do ideal: {envio_prazo:.0f}%")
            else:
                analise.fatores_criticos.append(f"Taxa de atraso crítica: {100-envio_prazo:.0f}% de pedidos atrasados!")
                analise.acoes_recomendadas.append("Revisar processo de embalagem e postagem")
                analise.acoes_recomendadas.append("Reduzir prazo de preparação para 1-2 dias úteis")

        if taxa_cancelamento is not None:
            if taxa_cancelamento <= 1:
                analise.fatores_ok.append(f"Taxa de cancelamento ótima: {taxa_cancelamento:.1f}%")
            elif taxa_cancelamento <= 3:
                analise.fatores_alerta.append(f"Taxa de cancelamento moderada: {taxa_cancelamento:.1f}%. Verificar causas.")
            else:
                analise.fatores_criticos.append(f"Taxa de cancelamento alta: {taxa_cancelamento:.1f}%! Investigar urgente.")
                analise.acoes_recomendadas.append("Identificar qual produto está gerando mais cancelamentos")
                analise.acoes_recomendadas.append("Verificar se o estoque está atualizado corretamente")

        if taxa_devolucao is not None:
            if taxa_devolucao <= 1:
                analise.fatores_ok.append(f"Taxa de devolução ótima: {taxa_devolucao:.1f}%")
            elif taxa_devolucao <= 3:
                analise.fatores_alerta.append(f"Taxa de devolução moderada: {taxa_devolucao:.1f}%")
            else:
                analise.fatores_criticos.append(f"Taxa de devolução alta: {taxa_devolucao:.1f}%! Produto ou descrição enganosa?")
                analise.acoes_recomendadas.append("Revisar fotos e descrição — cliente recebe algo diferente do que esperava?")
                analise.acoes_recomendadas.append("Verificar qualidade do produto e embalagem")

        if pontos_penalizacao is not None:
            if pontos_penalizacao == 0:
                analise.fatores_ok.append("Sem penalizações ativas")
            elif pontos_penalizacao <= 2:
                analise.fatores_alerta.append(f"{pontos_penalizacao} ponto(s) de penalização. Monitorar.")
            elif pontos_penalizacao <= 5:
                analise.fatores_criticos.append(f"{pontos_penalizacao} pontos de penalização. Risco de restrições!")
            else:
                analise.fatores_criticos.append(f"{pontos_penalizacao} pontos de penalização. RISCO DE SUSPENSÃO!")
                analise.acoes_recomendadas.append("Verificar imediatamente qual regra foi violada")
                analise.acoes_recomendadas.append("Entrar em contato com suporte da Shopee")

        return analise

    # ──────────────────────────────────────────────────────────────
    # PRONTIDÃO PARA SHOPEE ADS
    # ──────────────────────────────────────────────────────────────

    def avaliar_prontidao_ads(
        self,
        titulo: str = "",
        num_fotos: int = 0,
        tem_video: bool = False,
        atributos_preenchidos: bool = False,
        avaliacao_media: float = 0.0,
        total_reviews: int = 0,
    ) -> dict:
        """
        Avalia se o produto está pronto para receber tráfego pago do Shopee Ads.
        Produto com cadastro ruim = lance alto e baixa conversão — desperdício duplo.

        Returns:
            dict com score (0-100), pronto_para_ads, bloqueios, alertas e vantagens.
        """
        score     = 0
        bloqueios: list[str] = []
        alertas:   list[str] = []
        vantagens: list[str] = []

        comp = len(titulo)
        if comp >= 90:
            score += 30
            vantagens.append(f"Título completo ({comp} chars) — menor CPC")
        elif comp >= 60:
            score += 18
            alertas.append(f"Título curto ({comp}/120 chars) — expandir reduz CPC")
        elif comp > 0:
            score += 5
            bloqueios.append(f"Título muito curto ({comp} chars) — corrigir antes de anunciar")

        if num_fotos >= 6:
            score += 25
            vantagens.append(f"{num_fotos} fotos — galeria completa aumenta CTR")
        elif num_fotos >= 4:
            score += 18
            alertas.append(f"Apenas {num_fotos} fotos — adicionar até 9 melhora CTR")
        elif num_fotos >= 1:
            score += 8
            bloqueios.append(f"Poucas fotos ({num_fotos}) — CTR baixo desperdiça orçamento")
        else:
            alertas.append("Contagem de fotos não disponível — verificar manualmente")
            score += 10

        if tem_video:
            score += 10
            vantagens.append("Vídeo de produto — aumenta conversão em 25-40%")
        else:
            alertas.append("Sem vídeo — adicionar pode aumentar ROAS significativamente")

        if atributos_preenchidos:
            score += 15
            vantagens.append("Atributos completos — algoritmo entende o produto melhor")
        else:
            alertas.append("Atributos incompletos — preencher reduz CPC e melhora relevância")

        if avaliacao_media >= 4.8:
            score += 10
            vantagens.append(f"Avaliação excelente ({avaliacao_media:.1f}) — alta conversão esperada")
        elif avaliacao_media >= 4.6:
            score += 7
            alertas.append(f"Avaliação boa ({avaliacao_media:.1f}) — pode melhorar")
        elif avaliacao_media >= 4.0:
            score += 3
            alertas.append(f"Avaliação regular ({avaliacao_media:.1f}) — reduz conversão dos Ads")
        elif avaliacao_media > 0:
            bloqueios.append(f"Avaliação baixa ({avaliacao_media:.1f}) — não anunciar até melhorar")

        if total_reviews >= 50:
            score += 10
            vantagens.append(f"{total_reviews} avaliações — prova social forte")
        elif total_reviews >= 10:
            score += 6
            alertas.append(f"Poucas avaliações ({total_reviews}) — produto novo, conversão menor")
        elif total_reviews > 0:
            alertas.append(f"Sem avaliações suficientes ({total_reviews}) — gerar primeiras avaliações antes dos Ads")

        pronto = score >= 55 and len(bloqueios) == 0

        return {
            "score":          min(100, score),
            "pronto_para_ads": pronto,
            "bloqueios":      bloqueios,
            "alertas":        alertas,
            "vantagens":      vantagens,
            "recomendacao": (
                "✅ Pronto para Shopee Ads" if pronto
                else f"❌ Corrigir {len(bloqueios)} bloqueio(s) antes de anunciar"
                if bloqueios else "⚠️ Pode anunciar, mas melhorar antes aumenta o ROAS"
            ),
        }

    # ──────────────────────────────────────────────────────────────
    # CHECKLIST DO ANÚNCIO CAMPEÃO
    # ──────────────────────────────────────────────────────────────

    def auditar_anuncio_campeao(
        self,
        titulo: str = "",
        num_fotos: int = 0,
        tem_video: bool = False,
        tem_descricao: bool = False,
        keyword_principal: str = "",
    ) -> dict:
        """
        Verificação programática dos critérios do Checklist do Anúncio Campeão
        que podem ser avaliados sem análise contextual.

        Returns:
            dict com 'criterios', 'pontuacao_base' e 'criterios_verificados'.
        """
        criterios: dict = {}
        pontuacao = 0

        if titulo:
            kw = keyword_principal or titulo.split()[0]
            av = self.avaliar_titulo(titulo, kw)
            ok = av["pontuacao"] >= 70 and len(titulo) >= 60
            criterios["titulo"] = {
                "num":      2,
                "nome":     "Título representa exatamente o produto?",
                "status":   "ok" if ok else "alerta",
                "detalhes": av["problemas"] + av["sugestoes"],
            }
            if ok:
                pontuacao += 1
        else:
            criterios["titulo"] = {"num": 2, "status": "sem_dados", "detalhes": []}

        if num_fotos > 0:
            ok = num_fotos >= 6
            criterios["imagens"] = {
                "num":      3,
                "nome":     "Imagens mostram o que será vendido?",
                "status":   "ok" if ok else ("alerta" if num_fotos >= 3 else "critico"),
                "detalhes": [f"{num_fotos} foto(s) — recomendado: 6+"],
            }
            if ok:
                pontuacao += 1
        else:
            criterios["imagens"] = {"num": 3, "status": "sem_dados", "detalhes": []}

        criterios["descricao"] = {
            "num":      4,
            "nome":     "Descrição tem informações essenciais?",
            "status":   "ok" if tem_descricao else "sem_dados",
            "detalhes": [] if tem_descricao else ["Verificar: material, dimensões, conteúdo da embalagem"],
        }
        if tem_descricao:
            pontuacao += 1

        criterios["video"] = {
            "num":      8,
            "nome":     "Vídeo de acordo com o anúncio?",
            "status":   "ok" if tem_video else "alerta",
            "detalhes": [] if tem_video else ["Sem vídeo — adicionar aumenta conversão em 25-40%"],
        }
        if tem_video:
            pontuacao += 1

        verificados = len([c for c in criterios.values() if c["status"] != "sem_dados"])
        return {
            "pontuacao_base":       pontuacao,
            "criterios_verificados": verificados,
            "total_criterios":      9,
            "criterios":            criterios,
            "nota":                 "Critérios 1, 5, 6, 7, 9 requerem análise contextual pelo Claude",
        }

    # ──────────────────────────────────────────────────────────────
    # FORMATAÇÃO
    # ──────────────────────────────────────────────────────────────

    def gerar_resumo_texto(self, analise: AnaliseRanking) -> str:
        """Converte AnaliseRanking em texto legível para o relatório."""
        linhas = []

        if analise.fatores_criticos:
            linhas.append("🚨 PROBLEMAS CRÍTICOS:")
            for f in analise.fatores_criticos:
                linhas.append(f"  • {f}")
            linhas.append("")

        if analise.fatores_alerta:
            linhas.append("⚠️ ALERTAS:")
            for f in analise.fatores_alerta:
                linhas.append(f"  • {f}")
            linhas.append("")

        if analise.fatores_ok:
            linhas.append("✅ PONTOS POSITIVOS:")
            for f in analise.fatores_ok:
                linhas.append(f"  • {f}")
            linhas.append("")

        if analise.acoes_recomendadas:
            linhas.append("📋 AÇÕES RECOMENDADAS:")
            for i, a in enumerate(analise.acoes_recomendadas, 1):
                linhas.append(f"  {i}. {a}")

        return "\n".join(linhas)
