from dataclasses import dataclass
from sqlalchemy.orm import Session
from app.repositories.lote_repository import LoteRepository
from app.repositories.movimentacao_repository import MovimentacaoRepository

class EstoqueError(Exception):
    pass
class LoteNaoEncontradoError(EstoqueError):
    pass
class EstoqueInsuficienteError(EstoqueError):
    def __init__(self, disponivel: int):
        self.disponivel = disponivel
        super().__init__(f"Estoque insuficiente (disponível: {disponivel})")

@dataclass(frozen=True)
class ResultadoMovimentacao:
    lote_id: int
    quantidade_movimentada: int
    quantidade_restante: int

class EstoqueService:
    def __init__(self, session: Session):
        self.session = session
        self.lotes = LoteRepository(session)
        self.movimentacoes = MovimentacaoRepository(session)

    def listar_lotes(self) -> list[dict]:
        return [{"lote_id": l.id, "numero_lote": l.numero_lote, "quantidade": l.quantidade, "data_validade": l.data_validade, "medicamento": l.medicamento.nome, "almoxarifado": l.almoxarifado.nome} for l in self.lotes.listar_detalhados()]

    def registrar_saida(self, lote_id: int, quantidade: int, usuario_id: int = 1) -> ResultadoMovimentacao:
        try:
            lote = self.lotes.buscar_para_atualizacao(lote_id)
            if lote is None:
                raise LoteNaoEncontradoError("Lote não encontrado")
            if quantidade > lote.quantidade:
                raise EstoqueInsuficienteError(lote.quantidade)
            lote.quantidade -= quantidade
            self.movimentacoes.registrar(lote.id, "SAIDA", quantidade, usuario_id)
            self.session.commit()
            return ResultadoMovimentacao(lote.id, quantidade, lote.quantidade)
        except Exception:
            self.session.rollback()
            raise

    def registrar_saida_aleatoria(self, quantidade: int, usuario_id: int = 1) -> ResultadoMovimentacao | None:
        try:
            lote = self.lotes.sortear_com_estoque()
            if lote is None:
                self.session.rollback()
                return None
            retirada = min(quantidade, lote.quantidade)
            lote.quantidade -= retirada
            self.movimentacoes.registrar(lote.id, "SAIDA", retirada, usuario_id)
            self.session.commit()
            return ResultadoMovimentacao(lote.id, retirada, lote.quantidade)
        except Exception:
            self.session.rollback()
            raise

#Arquivo responsável por gerenciar a lógica de negócios relacionada ao estoque de medicamentos, incluindo a listagem de lotes, o registro de saídas e a verificação de disponibilidade de estoque. Ele utiliza repositórios para interagir com o banco de dados e define exceções personalizadas para lidar com erros específicos do domínio do estoque.