export const formatCurrency = (value) => {
  const amount = Number(value || 0);
  if (Number.isNaN(amount)) return '৳0.00';

  try {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'BDT',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(amount);
  } catch {
    return `৳${amount.toFixed(2)}`;
  }
};

import { toBDDate } from './bdTime';

export const formatDate = (value) => {
  const date = toBDDate(value);
  if (!date) return '—';

  try {
    return date.toLocaleString('en-GB', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      hour12: true,
    });
  } catch {
    return date.toISOString().replace('T', ' ').slice(0, 16);
  }
};

export const getInitials = (name = '') =>
  name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() || '')
    .join('') || 'U';
