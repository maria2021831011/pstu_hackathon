import api from './api';

export const createMoneyRequest = async ({ payer_email, amount, note }) => {
  const response = await api.post('/money-requests', {
    payer_email,
    amount: Number(amount),
    note,
  });

  return response.data;
};

export const getMoneyRequests = async () => {
  const response = await api.get('/money-requests');
  return response.data;
};

export const payMoneyRequest = async (requestId) => {
  const response = await api.post(`/money-requests/${requestId}/pay`);
  return response.data;
};
