"""
Fachada de coleta de dados da loja.
Delega para o coletor certo conforme o modo de acesso escolhido.
"""

from .modos_acesso import Caminho


class ColetaLoja:

    def coletar(
        self,
        identificador: str,
        caminho: Caminho,
        dados_acesso: dict,
    ) -> tuple[dict, str, str]:
        """
        Retorna: (dados_loja: dict, texto_loja: str, nome_loja: str)
        """
        if caminho == Caminho.LOJA_PUBLICA:
            return self._coletar_publica(identificador)

        if caminho == Caminho.SELLER_CENTER:
            return self._coletar_seller_center(identificador, dados_acesso)

        if caminho == Caminho.API_OFICIAL:
            return self._coletar_api(identificador, dados_acesso)

        if caminho == Caminho.DADOS_MANUAIS:
            return self._coletar_manual(identificador)

        if caminho == Caminho.RELATORIO_EXPORTADO:
            return self._coletar_relatorio(identificador, dados_acesso)

        return {}, "Modo de acesso não suportado.", identificador

    def _coletar_publica(self, identificador: str) -> tuple[dict, str, str]:
        """Coleta dados da vitrine pública via scraping."""
        # Reutiliza a lógica do MIDAS (coleta/coleta_loja_publica.py)
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../shopee-analista"))
            from coleta.coleta_loja_publica import ColetaLojaPublica

            coletor = ColetaLojaPublica()
            dados   = coletor.coletar_tudo(identificador)
            texto   = coletor.formatar_para_analise(dados)
            nome    = dados.get("loja", {}).get("nome", identificador)
            return dados, texto, nome
        except ImportError:
            return self._stub_dados(identificador), "Coleta pública não disponível.", identificador

    def _coletar_seller_center(self, identificador: str, dados_acesso: dict) -> tuple[dict, str, str]:
        """Coleta dados autenticados do Seller Center."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../shopee-analista"))
            from coleta.seller_center import SellerCenterScraper

            scraper = SellerCenterScraper(
                email=dados_acesso.get("email", ""),
                senha=dados_acesso.get("senha", ""),
            )
            dados = scraper.coletar_tudo()
            texto = scraper.formatar_para_analise(dados)
            nome  = dados.get("loja", {}).get("nome", identificador)
            return dados, texto, nome
        except ImportError:
            return self._stub_dados(identificador), "Seller Center scraper não disponível.", identificador

    def _coletar_api(self, identificador: str, dados_acesso: dict) -> tuple[dict, str, str]:
        """Coleta via Shopee Open API."""
        return self._stub_dados(identificador), "API Oficial: implementação pendente.", identificador

    def _coletar_manual(self, identificador: str) -> tuple[dict, str, str]:
        """Coleta dados inseridos manualmente pelo usuário."""
        print("\n  Informe as métricas da conta (Enter para pular):")
        metricas: dict = {}
        campos = [
            ("avaliacao_loja",     "Avaliação da loja (ex: 4.8)"),
            ("taxa_resposta_chat", "Taxa de resposta ao chat % (ex: 95)"),
            ("taxa_envio_prazo",   "Taxa de envio no prazo % (ex: 97)"),
            ("taxa_cancelamento",  "Taxa de cancelamento % (ex: 1.2)"),
        ]
        for chave, label in campos:
            valor = input(f"  {label}: ").strip()
            if valor:
                try:
                    metricas[chave] = float(valor)
                except ValueError:
                    metricas[chave] = valor

        dados = {"loja": {"nome": identificador}, "metricas": metricas, "produtos": []}
        texto = f"Loja: {identificador}\nMétricas fornecidas manualmente:\n"
        for k, v in metricas.items():
            texto += f"- {k}: {v}\n"
        return dados, texto, identificador

    def _coletar_relatorio(self, identificador: str, dados_acesso: dict) -> tuple[dict, str, str]:
        """Lê arquivo exportado do Seller Center."""
        arquivo = dados_acesso.get("arquivo", "")
        if not arquivo:
            return self._stub_dados(identificador), "Nenhum arquivo informado.", identificador
        try:
            with open(arquivo, encoding="utf-8-sig") as f:
                conteudo = f.read()
            return {"loja": {"nome": identificador}}, conteudo, identificador
        except OSError as e:
            return self._stub_dados(identificador), f"Erro ao ler arquivo: {e}", identificador

    def _stub_dados(self, identificador: str) -> dict:
        return {"loja": {"nome": identificador}, "metricas": {}, "produtos": []}
