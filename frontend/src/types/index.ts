export interface PaleteItem {
  Item: number;
  Descricao_Final: string;
  Qtd_Total: number;
  Norma: number;
  Total_Paletes: number;
  Paletes_Desejados?: number;
  Manter?: boolean;
  Num_Lojas?: number;
}

export interface ApiResponse {
  status: string;
  data: PaleteItem[];
  total_items: number;
}

export interface AlteracaoDetalhada {
  Item: number;
  Lj: string;
  Identificacao: string;
  Data: string;
  Quantidade_Original: number;
  Quantidade_Nova: number;
  Data_Hora: string;
}