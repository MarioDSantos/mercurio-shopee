"""
Modos de acesso para coleta de dados da conta Shopee.
O MERCURIO suporta 5 caminhos de entrada.
"""

from enum import Enum


class Caminho(Enum):
    API_OFICIAL       = "api_oficial"
    SELLER_CENTER     = "seller_center"
    LOJA_PUBLICA      = "loja_publica"
    DADOS_MANUAIS     = "dados_manuais"
    RELATORIO_EXPORTADO = "relatorio_exportado"


def apresentar_caminhos() -> Caminho:
    print("""
  Como acessar os dados da conta?

  [1] API Oficial Shopee    — mais completo, requer credenciais de desenvolvedor
  [2] Seller Center         — login do vendedor, coleta automatizada
  [3] Loja pública          — sem login, análise de posicionamento
  [4] Dados manuais         — você fornece as métricas no terminal
  [5] Relatório exportado   — arquivo CSV/Excel do Seller Center

""")
    opcao = input("  Modo de acesso [padrão: 3]: ").strip() or "3"
    mapa = {
        "1": Caminho.API_OFICIAL,
        "2": Caminho.SELLER_CENTER,
        "3": Caminho.LOJA_PUBLICA,
        "4": Caminho.DADOS_MANUAIS,
        "5": Caminho.RELATORIO_EXPORTADO,
    }
    return mapa.get(opcao, Caminho.LOJA_PUBLICA)


def coletar_dados_acesso(caminho: Caminho) -> dict:
    dados: dict = {}

    if caminho == Caminho.API_OFICIAL:
        dados["shop_id"]    = input("  Shop ID: ").strip()
        dados["partner_id"] = input("  Partner ID: ").strip()
        dados["secret"]     = input("  Partner Secret: ").strip()

    elif caminho == Caminho.SELLER_CENTER:
        dados["email"] = input("  E-mail do vendedor: ").strip()
        import getpass
        dados["senha"] = getpass.getpass("  Senha: ")

    elif caminho == Caminho.RELATORIO_EXPORTADO:
        dados["arquivo"] = input("  Caminho do arquivo (.csv/.xlsx): ").strip()

    return dados
