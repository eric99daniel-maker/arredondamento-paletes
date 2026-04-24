from fastapi import APIRouter, HTTPException
from ..services.data_service import carregar_dados, salvar_alteracoes
import pandas as pd
import numpy as np
from ..schemas.paletes import FiltroRequest, SalvarAlteracoesRequest

router = APIRouter(tags=["paletes"])


@router.get("/dados")
async def obter_dados(reload: bool = True):  # reload sempre True por padrão
    try:
        print("🔄 Recarregando TODOS os arquivos CSV da rede (sem cache)...")
        df_cons, df_simu = carregar_dados()

        print(f"✅ Carregados {len(df_cons)} itens do disco")

        return {
            "status": "success",
            "data": df_cons.to_dict(orient="records"),
            "total_items": len(df_cons)
        }
    except Exception as e:
        print(f"❌ Erro ao carregar dados: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/filtrar")
async def filtrar_dados(filtro: FiltroRequest):
    try:
        print("🔄 Recarregando dados para filtro...")
        df_cons, _ = carregar_dados()

        df = df_cons.copy()
        if filtro.busca:
            df = df[
                df['Descricao_Final'].str.contains(filtro.busca, case=False, na=False) |
                df['Item'].astype(str).str.contains(filtro.busca)
                ].copy()

        df = df[df['Total_Paletes'] >= filtro.min_paletes].copy()

        return {
            "status": "success",
            "data": df.to_dict(orient="records"),
            "total_items": len(df)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detalhes-item")
async def obter_detalhes_item(item_ids: list[int]):
    try:
        print("🔄 Recarregando simu para detalhes...")
        _, df_simu = carregar_dados()

        detalhes = df_simu[df_simu['Item'].isin(item_ids)].copy()
        detalhes = detalhes.replace([np.nan, np.inf, -np.inf], 0)
        detalhes = detalhes.sort_values(['Item', 'Lj', 'Data'])

        return {
            "status": "success",
            "data": detalhes.to_dict(orient="records")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/salvar-alteracoes")
async def salvar_alteracoes_endpoint(request: SalvarAlteracoesRequest):
    try:
        print(f"Recebidas {len(request.alteracoes)} alterações")
        if not request.alteracoes:
            return {"status": "info", "message": "Nenhuma alteração recebida"}

        df_salvar = pd.DataFrame([alt.dict() for alt in request.alteracoes])
        caminho_salvo = salvar_alteracoes(df_salvar)

        return {
            "status": "success",
            "message": f"{len(df_salvar)} alterações salvas!",
            "arquivo": str(caminho_salvo.name)
        }
    except Exception as e:
        print(f"ERRO ao salvar: {e}")
        raise HTTPException(status_code=500, detail=str(e))