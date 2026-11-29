"""
Orquestrador — cérebro do MERCURIO DA SHOPEE.
Diferente do MIDAS (analista), o MERCURIO age.
Três modos de operação por nível de risco controlam o que é automático
e o que precisa de aprovação humana antes de executar.
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
import anthropic

from .prompts import (
    SYSTEM_PROMPT,
    PROMPT_CICLO_COMPLETO,
    PROMPT_ANALISE_CONTA,
    PROMPT_PLANO_ACOES,
    PROMPT_RELATORIO_CICLO,
    CONTEXTOS_POR_CAMINHO,
)
from acoes.executor import Executor
from acoes.aprovacao import FilaAprovacao
from acoes.historico import HistoricoAcoes
from relatorios.gerador import GeradorRelatorio


class OrquestradorMercurio:
    """
    Orquestrador central do MERCURIO DA SHOPEE.

    Modos de operação por nível de risco:
      🟢 AUTO   — executa imediatamente (baixo risco)
      🟡 PROPÕE — enfileira para aprovação humana (médio risco)
      🔴 ALERTA — apenas registra no relatório, não age (alto risco)
    """

    # Modelos por complexidade da tarefa
    MODEL_EXTRACAO  = "claude-haiku-5-5"   # extração simples (keywords, listas)
    MODEL           = "claude-sonnet-4-6"  # análises estruturadas e planejamento
    MODEL_DETALHADO = "claude-opus-5-5"    # síntese complexa (relatório final)

    # Orçamentos de tokens por etapa (thinking + output)
    MAX_TOKENS          = 8192  # fallback genérico
    MAX_TOKENS_ANALISE  = 6000  # diagnóstico: thinking profundo + saída estruturada
    MAX_TOKENS_PLANO    = 3000  # plano JSON: thinking breve + array de ações
    MAX_TOKENS_RELATORIO= 6000  # relatório executivo: síntese Opus

    def __init__(self, api_key: Optional[str] = None):
        self.client = anthropic.Anthropic(
            api_key=api_key or os.environ.get("ANTHROPIC_API_KEY")
        )
        self.executor    = Executor()
        self.aprovacao   = FilaAprovacao()
        self.historico   = HistoricoAcoes()
        self.relatorio   = GeradorRelatorio()

        self.pasta_dados = Path("dados")
        self.pasta_dados.mkdir(parents=True, exist_ok=True)

    # ──────────────────────────────────────────────────────────
    # CICLO COMPLETO — coletar → analisar → planejar → agir → reportar
    # ──────────────────────────────────────────────────────────

    def ciclo_completo(self, identificador_loja: str) -> str:
        """
        Fluxo autônomo completo do MERCURIO.
        Escolhe o caminho de acesso, coleta, analisa, monta plano de ações
        e executa conforme o nível de risco de cada ação.
        """
        from coleta.modos_acesso import Caminho, apresentar_caminhos, coletar_dados_acesso
        from coleta.loja import ColetaLoja

        self._log("MERCURIO iniciando ciclo completo", identificador_loja)

        # ── ETAPA 0: modo de acesso ──────────────────────────
        caminho      = apresentar_caminhos()
        dados_acesso = coletar_dados_acesso(caminho)
        contexto_fonte = CONTEXTOS_POR_CAMINHO.get(caminho.name.lower(), "")

        # ── ETAPA 1: coleta ──────────────────────────────────
        self._etapa(1, 5, "Coletando dados da conta...")
        coleta = ColetaLoja()
        dados_loja, texto_loja, nome_loja = coleta.coletar(
            identificador_loja, caminho, dados_acesso
        )
        texto_loja = contexto_fonte + "\n" + texto_loja

        # ── ETAPA 2: análise ─────────────────────────────────
        self._etapa(2, 5, "Analisando saúde da conta e concorrentes...")
        diagnostico = self._analisar(texto_loja, dados_loja)

        # ── ETAPA 3: plano de ações ──────────────────────────
        self._etapa(3, 5, "Montando plano de ações...")
        plano = self._montar_plano(diagnostico, dados_loja)

        # ── ETAPA 4: execução por nível de risco ─────────────
        self._etapa(4, 5, "Executando ações...")
        resultado_execucao = self._executar_plano(plano, dados_loja)

        # ── ETAPA 5: relatório ───────────────────────────────
        self._etapa(5, 5, "Gerando relatório do ciclo...")
        relatorio = self._gerar_relatorio(
            nome_loja=nome_loja,
            diagnostico=diagnostico,
            plano=plano,
            execucao=resultado_execucao,
        )

        self._log("Ciclo concluído", nome_loja)
        return relatorio

    def apenas_analisar(self, identificador_loja: str) -> str:
        """
        Modo somente leitura: coleta e diagnóstico completo, sem executar nada.
        Equivalente ao MIDAS, mas usando o conhecimento e prompts do MERCURIO.
        """
        from coleta.modos_acesso import Caminho, apresentar_caminhos, coletar_dados_acesso
        from coleta.loja import ColetaLoja

        caminho      = apresentar_caminhos()
        dados_acesso = coletar_dados_acesso(caminho)
        contexto_fonte = CONTEXTOS_POR_CAMINHO.get(caminho.name.lower(), "")

        coleta = ColetaLoja()
        dados_loja, texto_loja, nome_loja = coleta.coletar(
            identificador_loja, caminho, dados_acesso
        )
        texto_loja = contexto_fonte + "\n" + texto_loja

        diagnostico = self._analisar(texto_loja, dados_loja)
        plano       = self._montar_plano(diagnostico, dados_loja)

        return self.relatorio.gerar_diagnostico(nome_loja, diagnostico, plano)

    def exibir_pendencias(self):
        """Mostra e processa ações que aguardam aprovação do usuário."""
        pendencias = self.aprovacao.listar_pendentes()
        if not pendencias:
            print("\n  Nenhuma ação pendente de aprovação.")
            return

        print(f"\n  {len(pendencias)} ação(ões) aguardando aprovação:\n")
        for i, acao in enumerate(pendencias, 1):
            print(f"  [{i}] {acao['emoji']} {acao['titulo']}")
            print(f"      Produto: {acao['produto']}")
            print(f"      Detalhe: {acao['detalhe']}")
            print(f"      Impacto: {acao['impacto_esperado']}")
            aprovado = input("\n      Aprovar? (s/n): ").strip().lower() in ("s", "sim", "y", "")
            if aprovado:
                resultado = self.executor.executar(acao)
                self.historico.registrar(acao, resultado, aprovado_por="usuario")
                print(f"      ✅ Executado: {resultado.get('mensagem', 'ok')}")
            else:
                self.aprovacao.rejeitar(acao["id"])
                print("      ⏭️  Pulado.")

    def exibir_historico(self):
        """Exibe o histórico das últimas ações executadas."""
        registros = self.historico.ultimos(20)
        if not registros:
            print("\n  Nenhuma ação registrada ainda.")
            return

        print(f"\n  Últimas {len(registros)} ações executadas:\n")
        for r in registros:
            print(
                f"  {r['timestamp'][:16]}  {r['emoji']}  {r['titulo']:<40}  "
                f"{'✅ OK' if r['sucesso'] else '❌ Falhou'}"
            )

    # ──────────────────────────────────────────────────────────
    # NÚCLEO DE ANÁLISE E PLANEJAMENTO
    # ──────────────────────────────────────────────────────────

    def _analisar(self, texto_loja: str, dados_loja: dict) -> str:
        """Diagnóstico completo da conta: saúde, produtos, ranking, gaps competitivos."""
        from analise.competitiva import AnalisadorCompetitivo
        from analise.analise_gaps import AnalisadorGaps
        from analise.metricas import AnalisadorMetricas
        from analise.ranking import AnalisadorRanking
        from conhecimento.calendario_eventos import CalendarioEventos

        calendario      = CalendarioEventos()
        alertas_cal     = calendario.gerar_alerta_texto()

        metricas        = AnalisadorMetricas()
        resumo_metricas = metricas.avaliar(dados_loja)

        # ── Saúde da loja (ranking) ───────────────────────────────
        ranking  = AnalisadorRanking()
        saude    = ranking.avaliar_saude_loja(
            taxa_resposta       = dados_loja.get("taxa_resposta"),
            tempo_resposta_horas= dados_loja.get("tempo_resposta_horas"),
            envio_prazo         = dados_loja.get("envio_prazo"),
            taxa_cancelamento   = dados_loja.get("taxa_cancelamento"),
            taxa_devolucao      = dados_loja.get("taxa_devolucao"),
            pontos_penalizacao  = dados_loja.get("pontos_penalizacao"),
        )
        resumo_saude = ranking.gerar_resumo_texto(saude)

        # ── Métricas e checklist por produto (top 5) ─────────────
        produtos = dados_loja.get("produtos", [])[:5]
        resumo_produtos = []
        for p in produtos:
            nome = p.get("nome") or p.get("titulo", "?")

            metricas_p = ranking.avaliar_metricas_produto(
                ctr             = p.get("ctr"),
                taxa_conversao  = p.get("taxa_conversao"),
                total_reviews   = p.get("total_reviews"),
                avaliacao_media = p.get("avaliacao"),
            )
            checklist = ranking.auditar_anuncio_campeao(
                titulo             = p.get("titulo", ""),
                num_fotos          = p.get("num_fotos", 0),
                tem_video          = p.get("tem_video", False),
                tem_descricao      = p.get("tem_descricao", False),
                keyword_principal  = p.get("keyword_principal", ""),
            )
            ads = ranking.avaliar_prontidao_ads(
                titulo             = p.get("titulo", ""),
                num_fotos          = p.get("num_fotos", 0),
                tem_video          = p.get("tem_video", False),
                atributos_preenchidos = bool(p.get("pct_atributos_preenchidos", 0) >= 80),
                avaliacao_media    = p.get("avaliacao", 0.0),
                total_reviews      = p.get("total_reviews", 0),
            )
            bloco = (
                f"**{nome}**\n"
                + ranking.gerar_resumo_texto(metricas_p)
                + f"\nAds: {ads['recomendacao']} (score {ads['score']})"
                + (f" — bloqueios: {'; '.join(ads['bloqueios'])}" if ads["bloqueios"] else "")
                + f"\nChecklist: {checklist['pontuacao_base']}/{checklist['criterios_verificados']} critérios ok"
            )
            resumo_produtos.append(bloco)

        # ── Inteligência competitiva (gaps estruturados) ──────────
        concorrentes = dados_loja.get("concorrentes", [])
        intel_comp   = ""
        if concorrentes:
            competitiva = AnalisadorCompetitivo()
            intel_comp  = competitiva.comparar(dados_loja, concorrentes)

            # Gap de títulos: produto principal vs titulos dos concorrentes
            titulo_conta        = (produtos[0].get("titulo", "") if produtos else "")
            titulos_concorrentes = [c.get("titulo_produto", "") for c in concorrentes if c.get("titulo_produto")]
            precos_concorrentes  = [c.get("preco_medio", 0) for c in concorrentes if c.get("preco_medio")]
            fretes_concorrentes  = [c.get("frete_gratis", False) for c in concorrentes]
            fotos_media_conc     = (
                sum(c.get("qtd_fotos", 0) for c in concorrentes) / len(concorrentes)
                if concorrentes else 0.0
            )
            pct_video_conc = (
                sum(1 for c in concorrentes if c.get("tem_video")) / len(concorrentes) * 100
                if concorrentes else 0.0
            )

            analisador_gaps = AnalisadorGaps()
            todos_gaps      = []
            if titulo_conta and titulos_concorrentes:
                todos_gaps += analisador_gaps.analisar_gap_titulo(titulo_conta, titulos_concorrentes)
            preco_conta = dados_loja.get("preco_medio", 0)
            if preco_conta and precos_concorrentes:
                todos_gaps += analisador_gaps.analisar_gap_preco(
                    preco_conta,
                    precos_concorrentes,
                    tem_frete_gratis_conta     = dados_loja.get("frete_gratis", False),
                    fretes_gratis_concorrentes = fretes_concorrentes,
                )
            if produtos:
                p0 = produtos[0]
                todos_gaps += analisador_gaps.analisar_gap_imagens(
                    qtd_imagens_conta                = p0.get("num_fotos", 0),
                    tem_video_conta                  = p0.get("tem_video", False),
                    tem_infografico_conta            = p0.get("tem_infografico", False),
                    qtd_imagens_media_concorrentes   = fotos_media_conc,
                    pct_concorrentes_com_video       = pct_video_conc,
                    pct_concorrentes_com_infografico = 0.0,
                )
            if todos_gaps:
                nome_loja  = dados_loja.get("nome_loja", "conta")
                plano_gaps = analisador_gaps.gerar_plano_replicacao(todos_gaps, nome_loja)
                intel_comp += f"\n\n{plano_gaps}"

        prompt = (
            PROMPT_ANALISE_CONTA
            + f"\n\nDADOS DA CONTA:\n{texto_loja}"
            + f"\n\nAVALIAÇÃO AUTOMÁTICA DE MÉTRICAS:\n{resumo_metricas}"
            + f"\n\nSAÚDE DA LOJA (RANKING):\n{resumo_saude}"
            + (f"\n\nANÁLISE POR PRODUTO:\n" + "\n\n".join(resumo_produtos) if resumo_produtos else "")
            + f"\n\nALERTAS DE CALENDÁRIO:\n{alertas_cal}"
            + (f"\n\nINTELIGÊNCIA COMPETITIVA + PLANO DE GAPS:\n{intel_comp}" if intel_comp else "")
        )
        return self._claude(
            prompt,
            modelo=self.MODEL,
            pensamento=True,
            esforco="high",
            max_tokens=self.MAX_TOKENS_ANALISE,
        )

    def _montar_plano(self, diagnostico: str, dados_loja: dict) -> list[dict]:
        """
        Converte o diagnóstico em lista estruturada de ações,
        cada uma com nível de risco, produto alvo e parâmetros de execução.
        """
        produtos_txt = json.dumps(
            dados_loja.get("produtos", [])[:5], ensure_ascii=False, indent=2
        )
        prompt = (
            PROMPT_PLANO_ACOES
            + f"\n\nDIAGNÓSTICO:\n{diagnostico}"
            + f"\n\nPRODUTOS:\n{produtos_txt}"
        )
        resposta = self._claude(
            prompt,
            modelo=self.MODEL,
            pensamento=True,
            esforco="low",
            max_tokens=self.MAX_TOKENS_PLANO,
        )

        # Tentar parsear JSON do plano; fallback para lista vazia
        try:
            inicio = resposta.find("[")
            fim    = resposta.rfind("]") + 1
            if inicio >= 0 and fim > inicio:
                return json.loads(resposta[inicio:fim])
        except Exception:
            pass
        return []

    def _executar_plano(self, plano: list[dict], dados_loja: dict) -> dict:
        """
        Distribui cada ação do plano conforme seu nível de risco:
          🟢 AUTO   → executa agora
          🟡 PROPÕE → enfileira para aprovação
          🔴 ALERTA → registra no relatório, não age
        """
        resultado = {"auto": [], "propoe": [], "alerta": [], "erros": []}

        for acao in plano:
            risco = acao.get("risco", "alto").lower()

            if risco == "baixo":
                try:
                    r = self.executor.executar(acao)
                    self.historico.registrar(acao, r, aprovado_por="auto")
                    resultado["auto"].append({**acao, "resultado": r})
                    print(f"  🟢 AUTO:   {acao.get('titulo', '?')} → {r.get('mensagem', 'ok')}")
                except Exception as e:
                    resultado["erros"].append({"acao": acao, "erro": str(e)})
                    print(f"  ❌ Erro:   {acao.get('titulo', '?')} → {e}")

            elif risco == "medio":
                self.aprovacao.enfileirar(acao)
                resultado["propoe"].append(acao)
                print(f"  🟡 PROPÕE: {acao.get('titulo', '?')} → aguardando aprovação")

            else:  # alto
                resultado["alerta"].append(acao)
                print(f"  🔴 ALERTA: {acao.get('titulo', '?')} → requer sua decisão")

        # Resumo
        print(f"\n  Resumo de execução:")
        print(f"    🟢 Executadas automaticamente : {len(resultado['auto'])}")
        print(f"    🟡 Aguardando sua aprovação   : {len(resultado['propoe'])}")
        print(f"    🔴 Requerem sua decisão       : {len(resultado['alerta'])}")
        if resultado["erros"]:
            print(f"    ❌ Erros                      : {len(resultado['erros'])}")

        if resultado["propoe"]:
            print("\n  ► Use a opção [3] do menu para revisar e aprovar as ações pendentes.")

        return resultado

    def _gerar_relatorio(
        self,
        nome_loja: str,
        diagnostico: str,
        plano: list[dict],
        execucao: dict,
    ) -> str:
        """Relatório final do ciclo usando Opus para síntese de qualidade."""
        contexto = {
            "nome_loja": nome_loja,
            "diagnostico": diagnostico,
            "acoes_auto": execucao.get("auto", []),
            "acoes_pendentes": execucao.get("propoe", []),
            "alertas": execucao.get("alerta", []),
            "erros": execucao.get("erros", []),
        }
        prompt = (
            PROMPT_RELATORIO_CICLO
            + f"\n\nCONTEXTO DO CICLO:\n{json.dumps(contexto, ensure_ascii=False, indent=2)}"
        )
        relatorio = self._claude(
            prompt,
            modelo=self.MODEL_DETALHADO,
            pensamento=True,
            esforco="medium",
            max_tokens=self.MAX_TOKENS_RELATORIO,
        )
        self.relatorio.salvar(nome_loja, relatorio)
        return relatorio

    # ──────────────────────────────────────────────────────────
    # HELPERS
    # ──────────────────────────────────────────────────────────

    def _claude(
        self,
        mensagem: str,
        modelo: Optional[str] = None,
        pensamento: bool = False,
        esforco: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Chama Claude com parâmetros opcionais de raciocínio e esforço.

        pensamento=True → ativa adaptive thinking (Sonnet 4.6+ precisa explícito).
        esforco        → "low" | "medium" | "high" | "max" via output_config.
        max_tokens     → sobrescreve o padrão; deve acomodar thinking + saída.
        """
        modelo     = modelo or self.MODEL
        max_tokens = max_tokens or self.MAX_TOKENS

        params: dict = dict(
            model=modelo,
            max_tokens=max_tokens,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": mensagem}],
        )
        if pensamento:
            params["thinking"] = {"type": "adaptive"}
        if esforco:
            params["output_config"] = {"effort": esforco}

        try:
            response = self.client.messages.create(**params)
            # Thinking blocks vêm antes do texto; percorre até achar o bloco de texto.
            for block in response.content:
                if getattr(block, "type", None) == "text":
                    return block.text
            return ""
        except anthropic.APIError as e:
            return f"[Erro API Claude: {e}]"

    def _etapa(self, num: int, total: int, descricao: str):
        print(f"\n  [{num}/{total}] {descricao}")

    def _log(self, evento: str, detalhe: str):
        log_path = self.pasta_dados / "mercurio.log"
        linha = f"{datetime.now().isoformat()} | {evento} | {detalhe}\n"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(linha)
