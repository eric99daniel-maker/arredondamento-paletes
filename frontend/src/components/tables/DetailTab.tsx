import React, { useState, useEffect } from 'react';
import { AgGridReact } from 'ag-grid-react';
import { ModuleRegistry, AllCommunityModule } from 'ag-grid-community';

ModuleRegistry.registerModules([AllCommunityModule]);

import 'ag-grid-community/styles/ag-grid.css';
import 'ag-grid-community/styles/ag-theme-alpine.css';
import { paletesApi } from '../../services/api';

interface DetailTabProps {
  items: any[];
  onBack: () => void;
}

const DetailTab: React.FC<DetailTabProps> = ({ items, onBack }) => {
  const [detailData, setDetailData] = useState<any>({});
  const [alteracoes, setAlteracoes] = useState<any[]>([]);

  useEffect(() => {
    const loadRealDetails = async () => {
      if (items.length === 0) return;
      setAlteracoes([]);

      try {
        const itemIds = items.map((item: any) => item.Item);
        const response = await paletesApi.getDetalhesItens(itemIds);

        const grouped: any = {};
        response.data.forEach((row: any) => {
          const key = row.Item;
          if (!grouped[key]) grouped[key] = [];
          grouped[key].push({ ...row });
        });

        setDetailData(grouped);
      } catch (err) {
        console.error(err);
        alert("Erro ao carregar dados detalhados.");
      }
    };

    loadRealDetails();
  }, [items]);

  // Detecta alterações
  const onCellValueChanged = (params: any) => {
    if (params.newValue !== params.oldValue) {
      const alteracao = {
        Item: Number(params.data.Item),
        Lj: String(params.data.Lj || ""),
        Identificacao: String(params.data.Identificacao || "Extra"),
        Data: String(params.data.Data),
        Quantidade_Original: Number(params.oldValue),
        Quantidade_Nova: Number(params.newValue),
        Data_Hora: new Date().toISOString().slice(0, 19).replace('T', ' ')
      };

      setAlteracoes((prev: any[]) => {
        const filtered = prev.filter(a =>
          !(a.Item === alteracao.Item && a.Lj === alteracao.Lj && a.Data === alteracao.Data)
        );
        return [...filtered, alteracao];
      });
    }
  };

  // Adicionar nova linha no final
    const addNewRow = (itemId: number) => {
    const today = new Date();
    const day = String(today.getDate()).padStart(2, '0');
    const month = String(today.getMonth() + 1).padStart(2, '0');
    const year = today.getFullYear();
    const todayBR = `${day}/${month}/${year}`;   // DD/MM/YYYY

    const newRow = {
      Item: itemId,
      Lj: "",
      Identificacao: "Extra",
      Data: todayBR,           // ← Agora já vem como DD/MM/YYYY
      Quantidade: 0
    };

    setDetailData((prev: any) => ({
      ...prev,
      [itemId]: [...(prev[itemId] || []), newRow]
    }));
  };

  // Formatação inteligente da data (aceita vários formatos)
  const formatDate = (value: any) => {
    if (!value) return "";

    const str = String(value).trim();

    // Se já estiver no formato DD/MM/YYYY
    if (/^\d{2}\/\d{2}\/\d{4}$/.test(str)) return str;

    // Se estiver no formato YYYY-MM-DD
    if (/^\d{4}-\d{2}-\d{2}$/.test(str)) {
      const [year, month, day] = str.split('-');
      return `${day}/${month}/${year}`;
    }

    // Se for timestamp ou outro formato
    try {
      const date = new Date(str);
      if (!isNaN(date.getTime())) {
        return date.toLocaleDateString('pt-BR');
      }
    } catch (e) {}

    return str;
  };

  const columnDefsDetail = [
    {
      field: 'Lj',
      headerName: 'Loja',
      width: 120,
      editable: true,
      valueFormatter: (p: any) => p.value ? String(p.value) : ""
    },
    {
      field: 'Identificacao',
      headerName: 'Identificação',
      flex: 1,
      editable: false
    },
    {
      field: 'Data',
      headerName: 'Data',
      width: 140,
      editable: false,
      valueFormatter: (p: any) => formatDate(p.value)
    },
    {
      field: 'Quantidade',
      headerName: 'Quantidade',
      width: 160,
      editable: true,
      cellEditor: 'agNumberCellEditor',
      valueFormatter: (p: any) => Number(p.value || 0).toLocaleString('pt-BR')
    },
  ];

  const salvarAlteracoes = async () => {
    if (alteracoes.length === 0) {
      alert("Nenhuma alteração foi detectada.");
      return;
    }

    try {
      const payload = { alteracoes: alteracoes };
      const response = await paletesApi.salvarAlteracoes(payload);

      alert(`✅ Sucesso!\n${alteracoes.length} alterações salvas!\nArquivo: ${response.arquivo || 'alteracoes_paletes_...csv'}`);
      setAlteracoes([]);
    } catch (err: any) {
      console.error("Erro ao salvar:", err.response?.data || err);
      alert(`Erro ao salvar:\n${err.response?.data?.detail || err.message}`);
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2>✏️ 2. Edição Detalhada por Item</h2>
        <button
          onClick={onBack}
          style={{ padding: '10px 20px', background: '#666', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
        >
          ← Voltar para Tabela Principal
        </button>
      </div>

      <p><strong>Itens em edição:</strong> {items.length} | <strong>Alterações pendentes:</strong> {alteracoes.length}</p>

      {items.map((item) => {
        const rows = detailData[item.Item] || [];
        const currentTotal = rows.reduce((sum: number, row: any) => sum + Number(row.Quantidade || 0), 0);
        const ideal = Math.round(item.Paletes_Desejados * item.Norma);

        return (
          <div key={item.Item} style={{
            marginBottom: '40px',
            border: '1px solid #1976d2',
            padding: '20px',
            borderRadius: '8px',
            backgroundColor: '#f8f9fa'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
              <h3>Item {item.Item} — {item.Descricao_Final}</h3>
              <button
                onClick={() => addNewRow(item.Item)}
                style={{
                  padding: '8px 18px',
                  background: '#4caf50',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                + Nova Linha
              </button>
            </div>

            <p>
              <strong>Paletes Desejados:</strong> {item.Paletes_Desejados} |
              <strong> Ideal:</strong> {ideal} caixas
            </p>

            <div style={{ display: 'flex', gap: '30px', margin: '12px 0', fontSize: '15px' }}>
              <div><strong>Total Editado:</strong> <span style={{ color: '#1976d2' }}>{currentTotal.toLocaleString('pt-BR')}</span></div>
              <div><strong>Restante:</strong> <span style={{ color: currentTotal === ideal ? 'green' : 'red' }}>{(ideal - currentTotal).toLocaleString('pt-BR')}</span></div>
            </div>

            <div className="ag-theme-alpine" style={{ height: 420, width: '100%', marginTop: '10px' }}>
              <AgGridReact
                rowData={rows}
                columnDefs={columnDefsDetail}
                enterNavigatesVerticallyAfterEdit={true}
                enterNavigatesVertically={true}
                onCellValueChanged={onCellValueChanged}
                defaultColDef={{ resizable: true }}
                animateRows={true}
              />
            </div>
          </div>
        );
      })}

      <div style={{ textAlign: 'center', marginTop: '40px' }}>
        <button
          onClick={salvarAlteracoes}
          disabled={alteracoes.length === 0}
          style={{
            padding: '14px 40px',
            fontSize: '17px',
            background: alteracoes.length > 0 ? '#1976d2' : '#ccc',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            cursor: alteracoes.length > 0 ? 'pointer' : 'not-allowed'
          }}
        >
          💾 FINALIZAR EDIÇÃO E SALVAR ALTERAÇÕES ({alteracoes.length})
        </button>
      </div>
    </div>
  );
};

export default DetailTab;