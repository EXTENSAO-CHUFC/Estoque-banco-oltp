from pydantic import BaseModel, Field

class SaidaRequest(BaseModel):
    lote_id: int
    quantidade: int = Field(gt=0)
    usuario_id: int = 1

class ReabastecimentoRequest(BaseModel):
    medicamento_id: int
    quantidade: int = Field(gt=0)
