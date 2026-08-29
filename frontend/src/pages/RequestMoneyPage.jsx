import { useEffect, useState } from 'react';

import StatusMessage from '../components/StatusMessage';
import { createMoneyRequest, getMoneyRequests, payMoneyRequest } from '../services/requestMoneyService';
import { formatCurrency, formatDate } from '../utils/formatters';

export default function RequestMoneyPage() {
  const [form, setForm] = useState({ payer_email: '', amount: '', note: '' });
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState({ type: '', message: '' });

  useEffect(() => {
    loadRequests();
  }, []);

  const loadRequests = async () => {
    try {
      const data = await getMoneyRequests();
      setRequests(data || []);
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Unable to load request list.',
      });
    }
  };

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setStatus({ type: '', message: '' });

    try {
      const result = await createMoneyRequest(form);
      setStatus({ type: 'success', message: `Request created for ${result.payer_email}.` });
      setForm({ payer_email: '', amount: '', note: '' });
      await loadRequests();
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Could not create the money request.',
      });
    } finally {
      setLoading(false);
    }
  };

  const handlePay = async (requestId) => {
    try {
      await payMoneyRequest(requestId);
      setStatus({ type: 'success', message: 'The money request was paid successfully.' });
      await loadRequests();
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Unable to pay this request.',
      });
    }
  };

  return (
    <div className="content-stack">
      <div className="panel form-panel">
        <div className="panel-header">
          <h3>Request money</h3>
        </div>

        <form className="form-grid" onSubmit={handleSubmit}>
          <label>
            Request from
            <input
              type="email"
              name="payer_email"
              value={form.payer_email}
              onChange={handleChange}
              placeholder="payer@example.com"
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
              placeholder="250"
              required
            />
          </label>

          <label>
            Note (optional)
            <input
              type="text"
              name="note"
              value={form.note}
              onChange={handleChange}
              placeholder="For the dinner bill"
            />
          </label>

          <button type="submit" className="button button-secondary" disabled={loading}>
            {loading ? 'Submitting...' : 'Submit request'}
          </button>
        </form>

        <StatusMessage type={status.type} message={status.message} />
      </div>

      <div className="panel">
        <div className="panel-header">
          <h3>Request list</h3>
        </div>

        {requests.length ? (
          <div className="list-stack">
            {requests.map((request) => (
              <div key={request.request_id} className="list-row">
                <div>
                  <strong>{request.payer_email}</strong>
                  <small>{request.note || 'No note'}</small>
                  <small>{formatDate(request.created_at)}</small>
                </div>
                <div className="row-meta">
                  <span className={`pill ${request.status.toLowerCase()}`}>{request.status}</span>
                  <strong>{formatCurrency(request.amount)}</strong>
                  {request.status !== 'PAID' && (
                    <button type="button" className="button button-small" onClick={() => handlePay(request.request_id)}>
                      Pay
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">No money requests yet.</div>
        )}
      </div>
    </div>
  );
}
