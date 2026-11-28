"""
MERCURIO DA SHOPEE — Agente Executor de Contas
TechnoSerg Engenharia

O agente que não só diagnostica — age. MERCURIO analisa a conta Shopee
do cliente e executa melhorias de forma autônoma, respeitando três modos
de operação por nível de risco.

MODOS DE OPERAÇÃO:
  🟢 AUTO    — executa sozinho (ações de baixo risco)
  🟡 PROPÕE  — apresenta plano e aguarda aprovação (risco médio)
  🔴 ALERTA  — apenas sinaliza, você decide e executa (alto risco)

USO:
    python main.py

CONFIGURAÇÃO:
    Copiar .env.example para .env e preencher as variáveis.
    Para navegação automática: pip install playwright && playwright install chromium
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def verificar_dependencias() -> bool:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("\n❌  ANTHROPIC_API_KEY não encontrada.")
        print("    Configure no arquivo .env")
        return False
    return True


def cabecalho():
    print("\n" + "━" * 60)
    print("  ⚡ MERCURIO DA SHOPEE — TechnoSerg Engenharia")
    print("  O agente que transforma análise em ação")
    print("━" * 60)
    print("""
  Modos de operação:
    🟢 AUTO    executa sozinho          (baixo risco)
    🟡 PROPÕE  aguarda sua aprovação    (médio risco)
    🔴 ALERTA  você decide e executa    (alto risco)
""")


def menu_principal() -> str:
    print("  O que deseja fazer?")
    print("  [1] Ciclo completo autônomo  (coletar → analisar → agir → reportar)")
    print("  [2] Apenas analisar          (diagnóstico sem executar nada)")
    print("  [3] Ver pendências           (ações aguardando sua aprovação)")
    print("  [4] Histórico de ações       (o que o MERCURIO já executou)")
    print("  [5] Sair")
    return input("\n  Escolha: ").strip()


def perguntar_loja() -> str:
    print("""
  Informe a loja do cliente:
    URL completa:  https://shopee.com.br/nome-da-loja
    Nome da loja:  nome-da-loja
""")
    return input("  Loja: ").strip()


def confirmar(mensagem: str) -> bool:
    r = input(f"\n  {mensagem} (s/n): ").strip().lower()
    return r in ("s", "sim", "y", "yes", "")


def main():
    cabecalho()

    if not verificar_dependencias():
        sys.exit(1)

    from agente.orquestrador import OrquestradorMercurio

    mercurio = OrquestradorMercurio()
    print("  ⚡ MERCURIO inicializado.\n")

    while True:
        opcao = menu_principal()

        if opcao == "1":
            loja = perguntar_loja()
            if not loja:
                print("  Nenhuma loja informada.")
                continue
            print(f"\n  Loja: {loja}")
            if confirmar("Iniciar ciclo completo?"):
                try:
                    mercurio.ciclo_completo(loja)
                except KeyboardInterrupt:
                    print("\n\n  ⚠️  Ciclo interrompido pelo usuário.")
                except Exception as e:
                    print(f"\n  ❌  Erro: {e}")

        elif opcao == "2":
            loja = perguntar_loja()
            if loja and confirmar("Iniciar análise?"):
                try:
                    mercurio.apenas_analisar(loja)
                except Exception as e:
                    print(f"\n  ❌  Erro: {e}")

        elif opcao == "3":
            mercurio.exibir_pendencias()

        elif opcao == "4":
            mercurio.exibir_historico()

        elif opcao == "5":
            break
        else:
            print("  Opção inválida.")

    print("\n  ⚡ MERCURIO sempre pronto para o próximo cliente.\n")


if __name__ == "__main__":
    main()
