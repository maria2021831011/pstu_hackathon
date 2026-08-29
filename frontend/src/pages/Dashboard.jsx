import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { logout } from '../services/authService';
import { getBalance } from '../services/accountService';

function Dashboard() {
  const navigate = useNavigate();
  const [balance, setBalance] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadBalance = async () => {
      try {
        const data = await getBalance();
        setBalance(data.balance);
      } catch (loadError) {
        setError(loadError.response?.data?.detail || 'Failed to load balance');
      } finally {
        setLoading(false);
      }
    };

    loadBalance();
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div>
      <h1>Money Movement</h1>
      <h2>Dashboard</h2>

      <div>
        <h3>Available Balance</h3>
        {loading ? <p>Loading...</p> : <p>৳{Number(balance).toLocaleString()}</p>}
        {error && <p>{error}</p>}
      </div>

      <div>
        <button onClick={() => navigate('/send-money')}>Send Money</button>
        <button onClick={() => navigate('/request-money')}>Request Money</button>
        <button onClick={() => navigate('/group-request')}>Group Request</button>
        <button onClick={() => navigate('/transactions')}>Transactions</button>
      </div>

      <button onClick={handleLogout}>Logout</button>
    </div>
  );
}

export default Dashboard;