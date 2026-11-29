"""
Análise de gaps competitivos.
Compara a conta do cliente com os concorrentes em alta e identifica
exatamente o que deve ser replicado ou adaptado.
Portado do MIDAS DA SHOPEE — mesmo motor de conhecimento.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class GapIdentificado:
    """Um gap específico encontrado entre a conta do cliente e os concorrentes."""
    area: str                       # "titulo", "preco", "imagens", "promocoes", "descricao"
    descricao: str                  # O que está diferente
    impacto_estimado: str           # "alto", "medio", "baixo"
    esforco_implementacao: str      # "facil", "moderado", "dificil"
    acao_recomendada: str           # Instrução clara do que fazer
    exemplo_concorrente: str = ""   # Como o concorrente faz


@dataclass
class RelatorioCompetitivo:
    """Resultado da análise competitiva completa."""
    nome_conta: str
    total_concorrentes_analisados: int
    gaps: list[GapIdentificado] = field(default_factory=list)
    vantagens: list[str] = field(default_factory=list)
    score_competitivo: float = 0.0  # 0 a 100


class AnalisadorGaps:
    """
    Compara métricas e características de um produto/loja com concorrentes
    e identifica oportunidades de melhoria com alta precisão.
    """

    def analisar_gap_titulo(
        self,
        titulo_conta: str,
        titulos_concorrentes: list[str],
    ) -> list[GapIdentificado]:
        """
        Compara o título do produto com os concorrentes para identificar
        keywords ausentes e problemas estruturais.
        """
        gaps = []

        palavras_concorrentes = set()
        for titulo in titulos_concorrentes:
            palavras = set(titulo.lower().split())
            palavras_concorrentes.update(palavras)

        palavras_conta = set(titulo_conta.lower().split())

        stopwords = {"de", "da", "do", "e", "em", "com", "para", "o", "a", "os", "as", "um", "uma"}
        keywords_faltando    = palavras_concorrentes - palavras_conta - stopwords
        keywords_relevantes  = [k for k in keywords_faltando if len(k) > 3][:5]

        if keywords_relevantes:
            gaps.append(GapIdentificado(
                area="titulo",
                descricao=f"Keywords presentes nos concorrentes mas ausentes no título: {', '.join(keywords_relevantes)}",
                impacto_estimado="alto",
                esforco_implementacao="facil",
                acao_recomendada=f"Incluir no título (ou na descrição): {', '.join(keywords_relevantes[:3])}",
                exemplo_concorrente=titulos_concorrentes[0] if titulos_concorrentes else "",
            ))

        len_conta         = len(titulo_conta)
        lens_concorrentes = [len(t) for t in titulos_concorrentes]
        media_concorrentes = sum(lens_concorrentes) / len(lens_concorrentes) if lens_concorrentes else 0

        if len_conta < media_concorrentes - 20:
            gaps.append(GapIdentificado(
                area="titulo",
                descricao=f"Título mais curto que a média dos concorrentes ({len_conta} vs {media_concorrentes:.0f} chars)",
                impacto_estimado="medio",
                esforco_implementacao="facil",
                acao_recomendada=f"Expandir título para ~{int(media_concorrentes)} caracteres adicionando mais keywords relevantes",
            ))

        return gaps

    def analisar_gap_preco(
        self,
        preco_conta: float,
        precos_concorrentes: list[float],
        tem_frete_gratis_conta: bool = False,
        fretes_gratis_concorrentes: Optional[list[bool]] = None,
    ) -> list[GapIdentificado]:
        """Analisa o posicionamento de preço vs. concorrentes."""
        gaps = []
        if not precos_concorrentes:
            return gaps

        preco_medio  = sum(precos_concorrentes) / len(precos_concorrentes)
        diferenca_pct = ((preco_conta - preco_medio) / preco_medio) * 100

        if diferenca_pct > 20:
            gaps.append(GapIdentificado(
                area="preco",
                descricao=f"Preço {diferenca_pct:.0f}% acima da média dos concorrentes (R${preco_conta:.2f} vs média R${preco_medio:.2f})",
                impacto_estimado="alto",
                esforco_implementacao="facil",
                acao_recomendada=f"Reduzir preço para R${preco_medio:.2f} ou adicionar valor percebido (frete grátis, brinde, qualidade) para justificar diferença",
            ))
        elif diferenca_pct < -20:
            gaps.append(GapIdentificado(
                area="preco",
                descricao=f"Preço {abs(diferenca_pct):.0f}% abaixo da média — pode estar subavaliando o produto",
                impacto_estimado="medio",
                esforco_implementacao="facil",
                acao_recomendada=f"Testar aumento de preço para R${preco_medio:.2f}. Preço muito baixo pode sinalizar baixa qualidade.",
            ))

        if fretes_gratis_concorrentes:
            qtd_com_frete = sum(1 for f in fretes_gratis_concorrentes if f)
            pct_com_frete = qtd_com_frete / len(fretes_gratis_concorrentes) * 100
            if pct_com_frete >= 50 and not tem_frete_gratis_conta:
                gaps.append(GapIdentificado(
                    area="promocoes",
                    descricao=f"{pct_com_frete:.0f}% dos concorrentes oferecem frete grátis, mas a conta não oferece",
                    impacto_estimado="alto",
                    esforco_implementacao="facil",
                    acao_recomendada="Ativar frete grátis (absorver no preço se necessário). É o principal driver de conversão no Brasil.",
                ))

        return gaps

    def analisar_gap_imagens(
        self,
        qtd_imagens_conta: int,
        tem_video_conta: bool,
        tem_infografico_conta: bool,
        qtd_imagens_media_concorrentes: float,
        pct_concorrentes_com_video: float,
        pct_concorrentes_com_infografico: float,
    ) -> list[GapIdentificado]:
        """Analisa gaps em imagens e conteúdo visual."""
        gaps = []

        if qtd_imagens_conta < qtd_imagens_media_concorrentes - 1:
            gaps.append(GapIdentificado(
                area="imagens",
                descricao=f"Menos imagens que concorrentes ({qtd_imagens_conta} vs média {qtd_imagens_media_concorrentes:.0f})",
                impacto_estimado="medio",
                esforco_implementacao="moderado",
                acao_recomendada=f"Adicionar mais fotos para chegar a {int(qtd_imagens_media_concorrentes)+1} imagens: ângulos diferentes, detalhes, produto em uso",
            ))

        if pct_concorrentes_com_infografico >= 50 and not tem_infografico_conta:
            gaps.append(GapIdentificado(
                area="imagens",
                descricao=f"{pct_concorrentes_com_infografico:.0f}% dos concorrentes têm infográfico, a conta não tem",
                impacto_estimado="alto",
                esforco_implementacao="moderado",
                acao_recomendada="Criar infográfico com especificações do produto (dimensões, material, usos). Aumenta conversão em ~20%.",
            ))

        if pct_concorrentes_com_video >= 40 and not tem_video_conta:
            gaps.append(GapIdentificado(
                area="imagens",
                descricao=f"{pct_concorrentes_com_video:.0f}% dos concorrentes têm vídeo do produto",
                impacto_estimado="alto",
                esforco_implementacao="dificil",
                acao_recomendada="Adicionar vídeo de 15-30s mostrando o produto em uso. Aumenta conversão em 25-40%.",
            ))

        return gaps

    def priorizar_gaps(self, gaps: list[GapIdentificado]) -> list[GapIdentificado]:
        """
        Ordena os gaps por prioridade de implementação:
        Alto impacto + Fácil implementação = máxima prioridade.
        """
        def score(gap: GapIdentificado) -> int:
            impacto_score = {"alto": 3, "medio": 2, "baixo": 1}.get(gap.impacto_estimado, 0)
            esforco_score = {"facil": 3, "moderado": 2, "dificil": 1}.get(gap.esforco_implementacao, 0)
            return impacto_score * 2 + esforco_score

        return sorted(gaps, key=score, reverse=True)

    def gerar_plano_replicacao(
        self,
        gaps: list[GapIdentificado],
        nome_loja: str = "conta analisada",
    ) -> str:
        """Gera o plano de ação de replicação dos concorrentes em texto estruturado."""
        gaps_priorizados = self.priorizar_gaps(gaps)

        urgentes     = [g for g in gaps_priorizados if g.impacto_estimado == "alto" and g.esforco_implementacao == "facil"]
        importantes  = [g for g in gaps_priorizados if g not in urgentes and g.impacto_estimado in ("alto", "medio")]
        oportunidades = [g for g in gaps_priorizados if g not in urgentes and g not in importantes]

        linhas = [f"=== PLANO DE REPLICAÇÃO — {nome_loja.upper()} ===\n"]

        if urgentes:
            linhas.append("🚨 FAZER ESTA SEMANA (alto impacto, fácil implementação):")
            for i, gap in enumerate(urgentes, 1):
                linhas.append(f"\n{i}. [{gap.area.upper()}] {gap.descricao}")
                linhas.append(f"   ✅ Ação: {gap.acao_recomendada}")
                if gap.exemplo_concorrente:
                    linhas.append(f"   📌 Exemplo do concorrente: {gap.exemplo_concorrente[:100]}...")
            linhas.append("")

        if importantes:
            linhas.append("⚠️ FAZER ESTE MÊS (impacto significativo):")
            for i, gap in enumerate(importantes, 1):
                linhas.append(f"\n{i}. [{gap.area.upper()}] {gap.descricao}")
                linhas.append(f"   ✅ Ação: {gap.acao_recomendada}")
            linhas.append("")

        if oportunidades:
            linhas.append("📈 OPORTUNIDADES DE LONGO PRAZO:")
            for i, gap in enumerate(oportunidades, 1):
                linhas.append(f"\n{i}. [{gap.area.upper()}] {gap.descricao}")
                linhas.append(f"   ✅ Ação: {gap.acao_recomendada}")

        return "\n".join(linhas)
