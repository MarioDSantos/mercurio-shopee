"""
Avaliador automático de métricas da loja.
Compara dados coletados contra benchmarks e retorna resumo textual.
"""


class AnalisadorMetricas:

    BENCHMARKS = {
        "avaliacao_loja":          {"critico": 4.0, "alerta": 4.6, "ideal": 4.8},
        "taxa_resposta_chat":      {"critico": 85,  "alerta": 90,  "ideal": 98},
        "taxa_envio_prazo":        {"critico": 90,  "alerta": 95,  "ideal": 99},
        "taxa_cancelamento":       {"critico": 5,   "alerta": 2,   "ideal": 0.5},
        "taxa_devolucao":          {"critico": 5,   "alerta": 2,   "ideal": 0.5},
        "pontos_penalizacao":      {"critico": 6,   "alerta": 3,   "ideal": 0},
        "taxa_conversao":          {"critico": 0.5, "alerta": 1.5, "ideal": 3.0},
        "ctr":                     {"critico": 1,   "alerta": 3,   "ideal": 5},
    }

    def avaliar(self, dados_loja: dict) -> str:
        metricas = dados_loja.get("metricas", {})
        if not metricas:
            return "Métricas não disponíveis para avaliação automática."

        linhas = ["### Avaliação Automática de Métricas\n"]
        alertas = []

        for campo, bench in self.BENCHMARKS.items():
            valor = metricas.get(campo)
            if valor is None:
                continue

            # Métricas onde menor é pior (avaliação, taxas positivas)
            inverso = campo in ("taxa_cancelamento", "taxa_devolucao", "pontos_penalizacao")

            if inverso:
                if valor >= bench["critico"]:
                    status = "🔴 CRÍTICO"
                    alertas.append(campo)
                elif valor >= bench["alerta"]:
                    status = "🟡 ALERTA"
                else:
                    status = "🟢 OK"
            else:
                if valor <= bench["critico"]:
                    status = "🔴 CRÍTICO"
                    alertas.append(campo)
                elif valor <= bench["alerta"]:
                    status = "🟡 ALERTA"
                else:
                    status = "🟢 OK"

            linhas.append(f"- {status} **{campo}**: {valor}")

        if alertas:
            linhas.append(f"\n⚠️ {len(alertas)} métrica(s) em estado crítico: {', '.join(alertas)}")

        return "\n".join(linhas)
