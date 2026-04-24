import { useState, useEffect } from 'react';
import { AgGridReact } from 'ag-grid-react';
import { ModuleRegistry, AllCommunityModule } from 'ag-grid-community';

ModuleRegistry.registerModules([AllCommunityModule]);

import 'ag-grid-community/styles/ag-grid.css';
import 'ag-grid-community/styles/ag-theme-alpine.css';
import { paletesApi } from './services/api';
import DetailTab from './components/tables/DetailTab';

function App() {
  const [rowData, setRowData] = useState<any[]>([]);
  const [selectedRows, setSelectedRows] = useState<any[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busca, setBusca] = useState('');
  const [minPaletes, setMinPaletes] = useState(0.9);
  const [activeTab, setActiveTab] = useState<'principal' | 'edicao'>('principal');
  const [itemsForEdition, setItemsForEdition] = useState<any[]>([]);
  const [isReloading, setIsReloading] = useState(false);

  const columnDefs = [
    {
      field: 'Manter',
      headerName: 'Manter',
      checkboxSelection: true,
      headerCheckboxSelection: true,
      width: 110,
      editable: false,
    },
    { field: 'Item', headerName: 'Item', width: 130, sortable: true, filter: true },
    { field: 'Descricao_Final', headerName: 'Descrição', flex: 1, sortable: true, filter: true },
    {
      field: 'Qtd_Total',
      headerName: 'Qtd Total',
      width: 130,
      valueFormatter: (p: any) => Number(p.value).toLocaleString('pt-BR')
    },
    { field: 'Norma', headerName: 'Norma', width: 100 },
    {
      field: 'Total_Paletes',
      headerName: 'Total Paletes',
      width: 140,
      valueFormatter: (p: any) => Number(p.value).toFixed(2)
    },
    {
      field: 'Paletes_Desejados',
      headerName: 'Paletes Desejados',
      width: 170,
      editable: true,
      cellEditor: 'agNumberCellEditor'
    },
  ];

  const carregarDados = async () => {
    try {
      setIsReloading(true);
      setError(null);

      const response = await paletesApi.getDados(true);  // força reload no backend

      const dadosComEdicao = response.data.map((item: any) => ({
        ...item,
        Manter: true,
        Paletes_Desejados: Math.round(item.Total_Paletes || 0),
      }));

      setRowData(dadosComEdicao);
      console.log(`✅ Recarregados ${dadosComEdicao.length} itens do disco`);
    } catch (err: any) {
      setError(err.message || "Erro ao recarregar dados");
      console.error(err);
    } finally {
      setIsReloading(false);
    }
  };

  useEffect(() => {
    carregarDados();
  }, []);

  const aplicarFiltro = async () => {
    try {
      setError(null);
      const response = await paletesApi.filtrarDados(busca, minPaletes);
      const dadosComEdicao = response.data.map((item: any) => ({
        ...item,
        Manter: true,
        Paletes_Desejados: Math.round(item.Total_Paletes || 0),
      }));
      setRowData(dadosComEdicao);
    } catch (err: any) {
      setError(err.message || "Erro ao aplicar filtro");
    }
  };

  const onSelectionChanged = (params: any) => {
    setSelectedRows(params.api.getSelectedRows());
  };

  const enviarParaEdicao = () => {
    if (selectedRows.length === 0) {
      alert("Selecione pelo menos um item!");
      return;
    }
    setItemsForEdition([...selectedRows]);
    setActiveTab('edicao');
  };

  return (
    <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      <h1>🛠️ Arredondamento de Paletes</h1>

      <div style={{ marginBottom: '20px', borderBottom: '2px solid #ddd' }}>
        <button
          onClick={() => setActiveTab('principal')}
          style={{
            padding: '12px 24px',
            marginRight: '8px',
            background: activeTab === 'principal' ? '#1976d2' : '#f0f0f0',
            color: activeTab === 'principal' ? 'white' : 'black',
            border: 'none',
            borderRadius: '4px 4px 0 0',
            cursor: 'pointer',
            fontWeight: activeTab === 'principal' ? 'bold' : 'normal'
          }}
        >
          📋 1. Tabela Principal
        </button>

        <button
          onClick={() => setActiveTab('edicao')}
          disabled={itemsForEdition.length === 0}
          style={{
            padding: '12px 24px',
            background: activeTab === 'edicao' ? '#1976d2' : '#f0f0f0',
            color: activeTab === 'edicao' ? 'white' : 'black',
            border: 'none',
            borderRadius: '4px 4px 0 0',
            cursor: itemsForEdition.length === 0 ? 'not-allowed' : 'pointer',
            fontWeight: activeTab === 'edicao' ? 'bold' : 'normal'
          }}
        >
          ✏️ 2. Edição Detalhada ({itemsForEdition.length} itens)
        </button>
      </div>

      {error && <div style={{ color: 'red', padding: '10px', background: '#ffebee', borderRadius: '4px', marginBottom: '15px' }}>❌ {error}</div>}

      {activeTab === 'principal' && (
        <>
          <div style={{ marginBottom: '20px', display: 'flex', gap: '15px', alignItems: 'end', flexWrap: 'wrap' }}>
            <div>
              <label>Buscar Item ou Descrição:</label><br />
              <input
                type="text"
                value={busca}
                onChange={(e) => setBusca(e.target.value)}
                placeholder="Digite aqui..."
                style={{ padding: '8px', width: '320px' }}
              />
            </div>
            <div>
              <label>Mínimo de Paletes:</label><br />
              <input
                type="number"
                value={minPaletes}
                onChange={(e) => setMinPaletes(parseFloat(e.target.value) || 0.9)}
                step="0.1"
                style={{ padding: '8px', width: '120px' }}
              />
            </div>
            <button onClick={aplicarFiltro} style={{ padding: '10px 20px' }}>🔍 Filtrar</button>

            <button
              onClick={carregarDados}
              disabled={isReloading}
              style={{
                padding: '10px 26px',
                backgroundColor: isReloading ? '#666' : '#ff9800',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: isReloading ? 'not-allowed' : 'pointer'
              }}
            >
              {isReloading ? "🔄 Recarregando do Disco..." : "🔄 Recarregar Todos os Dados"}
            </button>
          </div>

          <div style={{ marginBottom: '15px' }}>
            <button
              onClick={enviarParaEdicao}
              disabled={selectedRows.length === 0}
              style={{
                padding: '12px 24px',
                backgroundColor: selectedRows.length > 0 ? '#1976d2' : '#ccc',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: selectedRows.length > 0 ? 'pointer' : 'not-allowed'
              }}
            >
              🔄 Enviar para Edição Detalhada ({selectedRows.length})
            </button>
          </div>

          <div className="ag-theme-alpine" style={{ height: 720, width: '100%' }}>
            <AgGridReact
              rowData={rowData}
              columnDefs={columnDefs}
              rowSelection="multiple"
              suppressRowClickSelection={true}
              onSelectionChanged={onSelectionChanged}
              enterNavigatesVerticallyAfterEdit={true}
              enterNavigatesVertically={true}
              animateRows={true}
              defaultColDef={{ sortable: true, filter: true, resizable: true, editable: true }}
              pagination={false}
              domLayout="normal"
            />
          </div>
        </>
      )}

      {activeTab === 'edicao' && (
        <DetailTab
          items={itemsForEdition}
          onBack={() => setActiveTab('principal')}
        />
      )}
    </div>
  );
}

export default App;