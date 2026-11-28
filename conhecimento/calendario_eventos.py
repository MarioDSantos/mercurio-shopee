"""
Calendário de eventos e sazonalidade Shopee Brasil.
Gera alertas contextuais com base na data atual.
"""

from datetime import date, timedelta


EVENTOS = [
    # (mês, dia_inicio, dia_fim, nome, impacto)
    (2,  12, 14, "Dia dos Namorados (antecipação)",     "alto"),
    (3,  8,   8, "Dia da Mulher",                        "médio"),
    (4,  1,  30, "Páscoa / Semana do consumidor",        "alto"),
    (5,  1,  15, "Semana do Dia das Mães",               "muito_alto"),
    (6,  1,  12, "Dia dos Namorados (12/06)",            "alto"),
    (7,  1,  31, "Shopee Birthday (julho)",              "médio"),
    (8,  1,  14, "Semana do Dia dos Pais",               "alto"),
    (9,  1,  30, "Volta às Aulas",                       "médio"),
    (10, 12, 12, "Shopee 10.10",                         "alto"),
    (11, 1,  11, "Shopee 11.11 (maior evento do ano)",   "muito_alto"),
    (11, 20, 30, "Black Friday",                         "muito_alto"),
    (12, 1,  20, "Natal (período de pico)",              "muito_alto"),
    (12, 26, 31, "Pós-Natal / Troca de presentes",      "médio"),
]

ICON = {
    "muito_alto": "🔥",
    "alto":       "⚡",
    "médio":      "📅",
}


class CalendarioEventos:
    """Detecta eventos sazonais próximos e gera alertas de oportunidade."""

    def eventos_proximos(self, janela_dias: int = 30) -> list[dict]:
        """Retorna eventos que ocorrem nos próximos `janela_dias` dias."""
        hoje      = date.today()
        ano       = hoje.year
        proximos  = []

        for mes, d_ini, d_fim, nome, impacto in EVENTOS:
            inicio = date(ano, mes, d_ini)
            fim    = date(ano, mes, d_fim)
            # Se já passou, verifica no próximo ano
            if fim < hoje:
                try:
                    inicio = date(ano + 1, mes, d_ini)
                    fim    = date(ano + 1, mes, d_fim)
                except ValueError:
                    continue

            dias_ate_inicio = (inicio - hoje).days
            if 0 <= dias_ate_inicio <= janela_dias or (inicio <= hoje <= fim):
                em_andamento = inicio <= hoje <= fim
                proximos.append({
                    "nome":         nome,
                    "impacto":      impacto,
                    "inicio":       inicio.isoformat(),
                    "fim":          fim.isoformat(),
                    "dias_faltam":  max(0, dias_ate_inicio),
                    "em_andamento": em_andamento,
                })

        proximos.sort(key=lambda e: e["dias_faltam"])
        return proximos

    def gerar_alerta_texto(self, janela_dias: int = 30) -> str:
        """Texto formatado com alertas de oportunidade sazonal."""
        eventos = self.eventos_proximos(janela_dias)
        if not eventos:
            return "Nenhum evento sazonal de alto impacto nos próximos 30 dias."

        linhas = ["### Alertas de Sazonalidade (próximos 30 dias)\n"]
        for ev in eventos:
            icon   = ICON.get(ev["impacto"], "📅")
            status = "EM ANDAMENTO" if ev["em_andamento"] else f"em {ev['dias_faltam']} dias"
            linhas.append(
                f"{icon} **{ev['nome']}** — {status} "
                f"(impacto: {ev['impacto']}) | {ev['inicio']} → {ev['fim']}"
            )

        linhas.append(
            "\n> Prepare estoque, promoções e títulos com antecedência de 7-14 dias."
        )
        return "\n".join(linhas)
