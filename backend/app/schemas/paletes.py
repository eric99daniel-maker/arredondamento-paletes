from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class FiltroRequest(BaseModel):
    busca: Optional[str] = ""
    min_paletes: float = 0.9


class AlteracaoDetalhada(BaseModel):
    Item: int
    Lj: str
    Identificacao: str
    Data: str
    Quantidade_Original: int          # Mantemos como int
    Quantidade_Nova: int              # Mantemos como int
    Data_Hora: Optional[str] = None


class SalvarAlteracoesRequest(BaseModel):
    alteracoes: List[AlteracaoDetalhada]


class MainTableResponse(BaseModel):
    status: str
    data: List[Dict[str, Any]]
    total_items: int