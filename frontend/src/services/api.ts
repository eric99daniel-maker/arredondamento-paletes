import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

export const paletesApi = {
    getDados: async (reload: boolean = false) => {
    const response = await api.get(`/dados?reload=${reload}`);
    return response.data;
  },

  filtrarDados: async (busca: string = '', minPaletes: number = 0.9) => {
    const response = await api.post('/filtrar', { busca, min_paletes: minPaletes });
    return response.data;
  },

  getDetalhesItens: async (itemIds: number[]) => {
    const response = await api.post('/detalhes-item', itemIds);
    return response.data;
  },

  salvarAlteracoes: async (payload: { alteracoes: any[] }) => {
    const response = await api.post('/salvar-alteracoes', payload);
    return response.data;
  },
};

export default api;