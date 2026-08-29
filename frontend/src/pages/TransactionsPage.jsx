import { useEffect, useState } from 'react';

import StatusMessage from '../components/StatusMessage';
import { getTransactionHistory } from '../services/transactionService';
import { formatCurrency, formatDate } from '../utils/formatters';

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadTransactions = async () => {
      try {
        const data = await getTransactionHistory();
        setTransactions(data || []);
      } catch (loadError) {
        setError(loadError.response?.data?.detail || 'Unable to load transaction history.');
      } finally {
        setLoading(false);
      }
    };

    loadTransactions();
  }, []);

  return (
    <div className="panel">
      <div className="panel-header">
        <h3>Transaction history</h3>
      </div>

      <StatusMessage type="error" message={error} />

      {loading ? (
        <div className="empty-state">Loading transactions...</div>
      ) : transactions.length ? (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Type</th>
                <th>Amount</th>
                <th>Status</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              {transactions.map((transaction) => (
                <tr key={transaction.transaction_id}>
                  <td>{transaction.type}</td>
                  <td>{formatCurrency(transaction.amount)}</td>
                  <td>
                    <span className={`pill ${transaction.status.toLowerCase()}`}>{transaction.status}</span>
                  </td>
                  <td>{formatDate(transaction.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="empty-state">No transaction history available.</div>
      )}
    </div>
  );
}
