import api from './api';

export const getAccount = async () => {
  const response = await api.get('/accounts/me');
  return response.data;
};

export const getBalance = async () => {
  const response = await api.get('/accounts/me');
  return response.data;
};
