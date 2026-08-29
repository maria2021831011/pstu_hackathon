import api from './api';

export const createGroupRequest = async ({ title, participants }) => {
  const response = await api.post('/group-requests', {
    title,
    participants,
  });

  return response.data;
};

export const getGroupRequests = async () => {
  const response = await api.get('/group-requests');
  return response.data;
};

export const payGroupRequest = async (requestId) => {
  const response = await api.post(`/group-requests/${requestId}/pay`);
  return response.data;
};
