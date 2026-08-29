import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';

import AIInsights from '../components/AIInsights';
import StatCard from '../components/StatCard';
import StatusMessage from '../components/StatusMessage';
import { getAccount } from '../services/accountService';
import { getTransactionHistory } from '../services/transactionService';
import { formatCurrency, formatDate } from '../utils/formatters';

export default function DashboardPage() {
  const [account, setAccount] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [accountResponse, transactionsResponse] = await Promise.all([
          getAccount(),
          getTransactionHistory(),
        ]);

        setAccount(accountResponse);
        setTransactions(transactionsResponse || []);
      } catch (loadError) {
        setError(loadError.response?.data?.detail || 'Unable to load dashboard data.');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const recentTransactions = transactions.slice(0, 5);

  return (
    <div className="content-stack">
      <div className="hero-card">
        <div>
          <p className="eyebrow">Available balance</p>
          <h2>{loading ? 'Loading...' : formatCurrency(account?.balance || 0)}</h2>
        </div>
        <div className="mini-tag">{account?.currency || 'BDT'}</div>
      </div>

      <StatusMessage type="error" message={error} />

      {!loading && !error && (
        <div className="stats-grid">
          <StatCard label="Wallet balance" value={formatCurrency(account?.balance || 0)} accent="blue" />
          <StatCard label="Transactions" value={String(transactions.length)} accent="green" />
          <StatCard label="Status" value={account ? 'Active' : 'Offline'} accent="purple" />
        </div>
      )}

      <div className="quick-actions">
        <Link to="/send-money" className="action-card">
          Send Money
        </Link>
        <Link to="/request-money" className="action-card">
          Request Money
        </Link>
        <Link to="/group-request" className="action-card">
          Group Request
        </Link>
        <Link to="/transactions" className="action-card">
          History
        </Link>
      </div>

      <AIInsights />

      <div className="panel">
        <div className="panel-header">
          <h3>Recent activity</h3>
          <Link to="/transactions">View all</Link>
        </div>

        {loading ? (
          <div className="empty-state">Loading recent activity...</div>
        ) : recentTransactions.length ? (
          <div className="list-stack">
            {recentTransactions.map((transaction) => (
              <div key={transaction.transaction_id} className="list-row">
                <div>
                  <strong>{transaction.type}</strong>
                  <small>{formatDate(transaction.created_at)}</small>
                </div>
                <div className="row-meta">
                  <span className={`pill ${transaction.status.toLowerCase()}`}>
                    {transaction.status}
                  </span>
                  <strong>{formatCurrency(transaction.amount)}</strong>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">No transactions yet.</div>
        )}
      </div>
    </div>
  );
}
