import { getGroupRequests } from './groupRequestService';
import { getMoneyRequests } from './requestMoneyService';
import { getTransactionHistory } from './transactionService';

export const getNotifications = async () => {
  const [transactions, groupRequests, moneyRequests] = await Promise.all([
    getTransactionHistory(),
    getGroupRequests(),
    getMoneyRequests(),
  ]);

  const transactionNotifications = transactions.map((transaction) => ({
    id: `tx-${transaction.transaction_id}`,
    type: 'transaction',
    title: transaction.type === 'SEND' ? 'Money sent' : 'Money received',
    message: `${transaction.amount} ${transaction.currency} • ${transaction.status}`,
    time: transaction.created_at,
    status: transaction.status,
  }));

  const groupNotifications = groupRequests.map((request) => ({
    id: `group-${request.request_id}`,
    type: 'group-request',
    title: request.title,
    message: `${request.status} • ${request.participants.length} participant(s)`,
    time: request.created_at || new Date().toISOString(),
    status: request.status,
  }));

  const requestNotifications = moneyRequests.map((request) => ({
    id: `money-${request.request_id}`,
    type: 'money-request',
    title: request.note || 'Money request',
    message: `${request.payer_email} • ${request.amount} ${request.currency} • ${request.status}`,
    time: request.created_at,
    status: request.status,
  }));

  return [...transactionNotifications, ...groupNotifications, ...requestNotifications].sort(
    (a, b) => new Date(b.time) - new Date(a.time),
  );
};
