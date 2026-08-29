import api from './api';

const makeIdempotencyKey = () => {
  if (crypto?.randomUUID) {
    return crypto.randomUUID();
  }

  return `mm-${Date.now()}-${Math.random().toString(16).slice(2)}`;
};

export const sendMoney = async ({ receiver_email, amount }) => {
  const response = await api.post(
    '/transfers',
    { receiver_email, amount: Number(amount) },
    {
      headers: {
        'Idempotency-Key': makeIdempotencyKey(),
      },
    },
  );

  return response.data;
};
