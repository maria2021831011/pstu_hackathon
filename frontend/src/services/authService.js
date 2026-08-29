import api from './api';

const AUTH_TOKEN_KEY = 'mm_token';

export const saveToken = (token) => {
  localStorage.setItem(AUTH_TOKEN_KEY, token);
};

export const clearToken = () => {
  localStorage.removeItem(AUTH_TOKEN_KEY);
};

export const login = async (email, password) => {
  const response = await api.post('/auth/login', { email, password });
  const { access_token } = response.data;

  if (access_token) {
    saveToken(access_token);
  }

  return response.data;
};

export const register = async ({ name, email, password }) => {
  const response = await api.post('/auth/register', { name, email, password });
  return response.data;
};

export const getCurrentUser = async () => {
  const response = await api.get('/users/me');
  return response.data;
};

export const logout = () => {
  clearToken();
};
