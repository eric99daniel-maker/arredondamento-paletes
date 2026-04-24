import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from ..config import DIRETORIO_CSV, get_simu_file

def carregar_dados():
    """Carrega os dados do simu do dia e do sp10a02.csv com tratamento de erros"""
    try:
        SIMU_FILE = get_simu_file()
        SP10_FILE = DIRETORIO_CSV / "sp10a02.csv"

        print(f"🔍 Tentando ler SIMU: {SIMU_FILE}")
        print(f"🔍 Tentando ler SP10: {SP10_FILE}")

        if not SIMU_FILE.exists():
            raise FileNotFoundError(f"Arquivo SIMU não encontrado: {SIMU_FILE}")
        if not SP10_FILE.exists():
            raise FileNotFoundError(f"Arquivo SP10 não encontrado: {SP10_FILE}")

        # Lê os arquivos
        simu = pd.read_csv(SIMU_FILE, sep=';', encoding='latin1', low_memory=False)
        sp10 = pd.read_csv(SP10_FILE, sep=';', encoding='latin1')

        # Limpa colunas
        simu.columns = [col.strip() for col in simu.columns]
        sp10.columns = [col.strip() for col in sp10.columns]

        # Converte tipos
        simu['Item'] = pd.to_numeric(simu['Item'], errors='coerce')
        simu['Quantidade'] = pd.to_numeric(
            simu['Quantidade'].astype(str).str.replace(',', '.'),
            errors='coerce'
        )

        sp10['Produto'] = pd.to_numeric(sp10['Produto'], errors='coerce')
        sp10['Norma'] = pd.to_numeric(sp10['Norma'], errors='coerce')

        # Agregação
        agg = simu.groupby('Item', as_index=False).agg({
            'Descricao': 'first',
            'Quantidade': 'sum',
            'Lj': 'nunique'
        }).rename(columns={'Quantidade': 'Qtd_Total', 'Lj': 'Num_Lojas'})

        # Merge com SP10
        df = agg.merge(
            sp10[['Produto', 'Desc', 'Norma']],
            left_on='Item',
            right_on='Produto',
            how='left'
        )

        # Correções
        df['Norma'] = df['Norma'].fillna(1).replace(0, 1)
        df['Descricao_Final'] = df['Desc'].fillna(df['Descricao'].fillna('Sem descrição'))

        df['Total_Paletes'] = (df['Qtd_Total'] / df['Norma']).round(4)
        df['Total_Paletes'] = df['Total_Paletes'].replace([np.inf, -np.inf], np.nan).fillna(0)

        df = df.sort_values('Total_Paletes', ascending=False).reset_index(drop=True)

        print(f"✅ Dados carregados com sucesso! {len(df)} itens encontrados.")
        return df, simu

    except Exception as e:
        print(f"❌ ERRO ao carregar dados: {type(e).__name__}: {e}")
        raise


def salvar_alteracoes(df_alteracoes: pd.DataFrame):
    """Salva as alterações em CSV na rede com formato de data brasileiro (DD/MM/YYYY)"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        nome_arquivo = f"alteracoes_paletes_{timestamp}.csv"
        caminho = DIRETORIO_CSV / nome_arquivo

        # Força o formato de data como no Streamlit antigo: DD/MM/YYYY
        df_salvar = df_alteracoes.copy()

        # Se existir coluna Data_Hora, converte para DD/MM/YYYY HH:MM:SS
        if 'Data_Hora' in df_salvar.columns:
            df_salvar['Data_Hora'] = pd.to_datetime(df_salvar['Data_Hora'], errors='coerce')
            df_salvar['Data_Hora'] = df_salvar['Data_Hora'].dt.strftime('%d/%m/%Y %H:%M:%S')

        df_salvar.to_csv(
            caminho,
            sep=';',
            index=False,
            encoding='latin1',
            date_format='%d/%m/%Y'  # ← Isso força o formato brasileiro
        )

        print(f"✅ Alterações salvas em: {caminho}")
        return caminho
    except Exception as e:
        print(f"❌ Erro ao salvar alterações: {e}")
        raise