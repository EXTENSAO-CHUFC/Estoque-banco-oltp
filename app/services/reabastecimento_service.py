import time
from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.models import Lote
from app.repositories.almoxarifado_repository import AlmoxarifadoRepository
from app.repositories.lote_repository import LoteRepository
from app.repositories.movimentacao_repository import MovimentacaoRepository
from app.schemas.estoque import ReabastecimentoRequest

class ReabastecimentoService:
    def __init__(self, session: Session):
        self.session = session
        self.lotes = LoteRepository(session)
        self.almoxarifados = AlmoxarifadoRepository(session)
        self.movimentacoes = MovimentacaoRepository(session)

    def processar(self, dados: ReabastecimentoRequest, usuario_id: int = 1) -> Lote:
        try:
            lote = self.lotes.buscar_mais_antigo_por_medicamento(dados.medicamento_id)
            if lote is None:
                almoxarifado = self.almoxarifados.sortear()
                if almoxarifado is None:
                    raise RuntimeError("Nenhum almoxarifado cadastrado")
                lote = self.lotes.adicionar(Lote(medicamento_id=dados.medicamento_id, numero_lote=f"LOTE{dados.medicamento_id:02d}{int(time.time())}", data_validade=date.today() + timedelta(days=365), quantidade=0, almoxarifado_id=almoxarifado.id))
            lote.quantidade += dados.quantidade
            self.movimentacoes.registrar(lote.id, "ENTRADA", dados.quantidade, usuario_id)
            self.session.commit()
            return lote
        except Exception:
            self.session.rollback()
            raise
