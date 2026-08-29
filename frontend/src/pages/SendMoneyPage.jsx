import { useState } from 'react';

import StatusMessage from '../components/StatusMessage';
import { sendMoney } from '../services/transferService';

export default function SendMoneyPage() {
  const [form, setForm] = useState({ receiver_email: '', amount: '' });
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState({ type: '', message: '' });

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setStatus({ type: '', message: '' });

    try {
      const result = await sendMoney(form);
      setStatus({
        type: 'success',
        message: `Transfer successful to ${result.receiver_email}.`,
      });
      setForm({ receiver_email: '', amount: '' });
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Money transfer failed.',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="panel form-panel">
      <div className="panel-header">
        <h3>Send money</h3>
      </div>

      <form className="form-grid" onSubmit={handleSubmit}>
        <label>
          Receiver email
          <input
            type="email"
            name="receiver_email"
            value={form.receiver_email}
            onChange={handleChange}
            placeholder="receiver@example.com"
            required
          />
        </label>

        <label>
          Amount (BDT)
          <input
            type="number"
            name="amount"
            value={form.amount}
            onChange={handleChange}
            min="1"
            step="0.01"
            placeholder="500"
            required
          />
        </label>

        <button type="submit" className="button" disabled={loading}>
          {loading ? 'Processing...' : 'Send'}
        </button>
      </form>

      <StatusMessage type={status.type} message={status.message} />
    </div>
  );
}
