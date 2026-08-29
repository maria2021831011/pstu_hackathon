import api from './api';

export const fetchMyAuditLog = async (limit = 50) => {
  const { data } = await api.get('/audit/me', { params: { limit } });
  return data;
};
