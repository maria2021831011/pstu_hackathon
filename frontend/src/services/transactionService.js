import api from './api';

export const getTransactionHistory = async () => {
  const response = await api.get('/transactions/history');
  return response.data;
};
