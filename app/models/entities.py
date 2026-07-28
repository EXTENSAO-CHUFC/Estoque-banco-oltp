from datetime import date, datetime
from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.config.database import Base

class Medicamento(Base):
    __tablename__ = "medicamentos"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    principio_ativo: Mapped[str | None] = mapped_column(String(100))
    laboratorio: Mapped[str | None] = mapped_column(String(100))
    estoque_maximo: Mapped[int] = mapped_column(Integer, nullable=False, default=500)
    lotes: Mapped[list["Lote"]] = relationship(back_populates="medicamento")
    # Relação de 1 para muitos com a tabela Lote, onde um medicamento pode ter vários lotes associados a ele.

class Fornecedor(Base):
    __tablename__ = "fornecedores"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    contato: Mapped[str | None] = mapped_column(String(100))
    #Relação de 1 para muitos com a tabela Lote, onde um fornecedor pode fornecer vários lotes de medicamentos.

class Almoxarifado(Base):
    __tablename__ = "almoxarifados"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    localizacao: Mapped[str | None] = mapped_column(String(200))
    lotes: Mapped[list["Lote"]] = relationship(back_populates="almoxarifado")
    #Relação de 1 para muitos com a tabela Lote, onde um almoxarifado pode armazenar vários lotes de medicamentos.

class Usuario(Base):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str | None] = mapped_column(String(20))
    #Relação de 1 para muitos com a tabela Movimentacao, onde um usuário pode registrar várias movimentações de saída de lotes de medicamentos.
class Lote(Base):
    __tablename__ = "lotes"
    id: Mapped[int] = mapped_column(primary_key=True)
    medicamento_id: Mapped[int | None] = mapped_column(ForeignKey("medicamentos.id"))
    numero_lote: Mapped[str] = mapped_column(String(50), nullable=False)
    data_validade: Mapped[date] = mapped_column(Date, nullable=False)
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False)
    almoxarifado_id: Mapped[int | None] = mapped_column(ForeignKey("almoxarifados.id"))
    medicamento: Mapped[Medicamento] = relationship(back_populates="lotes")
    almoxarifado: Mapped[Almoxarifado] = relationship(back_populates="lotes")
    movimentacoes: Mapped[list["Movimentacao"]] = relationship(back_populates="lote")
    #Relação de 1 para muitos com a tabela Movimentacao, onde um lote pode ter várias movimentações de saída registradas.

class Movimentacao(Base):
    __tablename__ = "movimentacoes"
    id: Mapped[int] = mapped_column(primary_key=True)
    lote_id: Mapped[int | None] = mapped_column(ForeignKey("lotes.id"))
    tipo: Mapped[str] = mapped_column(String(10), nullable=False)
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False)
    data_movimentacao: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    usuario_id: Mapped[int | None] = mapped_column(Integer)
    lote: Mapped[Lote] = relationship(back_populates="movimentacoes")
    #Relação de 1 para muitos com a tabela Lote, onde uma movimentação está associada a um lote específico de medicamento.