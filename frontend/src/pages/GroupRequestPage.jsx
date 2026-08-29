import { useEffect, useState } from 'react';

import StatusMessage from '../components/StatusMessage';
import { createGroupRequest, getGroupRequests, payGroupRequest } from '../services/groupRequestService';

export default function GroupRequestPage() {
  const [title, setTitle] = useState('');
  const [participants, setParticipants] = useState([
    { email: '', amount: '' },
    { email: '', amount: '' },
  ]);
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState({ type: '', message: '' });

  useEffect(() => {
    loadRequests();
  }, []);

  const loadRequests = async () => {
    try {
      const data = await getGroupRequests();
      setRequests(data || []);
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Unable to load group requests.',
      });
    }
  };

  const handleParticipantChange = (index, field, value) => {
    setParticipants((current) =>
      current.map((participant, participantIndex) =>
        participantIndex === index ? { ...participant, [field]: value } : participant,
      ),
    );
  };

  const addParticipant = () => {
    setParticipants((current) => [...current, { email: '', amount: '' }]);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setStatus({ type: '', message: '' });

    try {
      const filtered = participants.filter((participant) => participant.email && participant.amount);
      const result = await createGroupRequest({ title, participants: filtered.map((participant) => ({
        email: participant.email,
        amount: Number(participant.amount),
      })) });

      setStatus({
        type: 'success',
        message: `Group request created: ${result.title}`,
      });
      setTitle('');
      setParticipants([{ email: '', amount: '' }, { email: '', amount: '' }]);
      await loadRequests();
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Unable to create group request.',
      });
    } finally {
      setLoading(false);
    }
  };

  const handlePay = async (requestId) => {
    try {
      await payGroupRequest(requestId);
      setStatus({ type: 'success', message: 'Your group payment was processed successfully.' });
      await loadRequests();
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Unable to complete payment.',
      });
    }
  };

  return (
    <div className="content-stack">
      <div className="panel form-panel">
        <div className="panel-header">
          <h3>Create group request</h3>
        </div>

        <form className="form-grid" onSubmit={handleSubmit}>
          <label>
            Title
            <input
              type="text"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Weekend trip"
              required
            />
          </label>

          {participants.map((participant, index) => (
            <div key={`participant-${index}`} className="participant-row">
              <input
                type="email"
                value={participant.email}
                onChange={(event) => handleParticipantChange(index, 'email', event.target.value)}
                placeholder="participant@example.com"
              />
              <input
                type="number"
                min="1"
                step="0.01"
                value={participant.amount}
                onChange={(event) => handleParticipantChange(index, 'amount', event.target.value)}
                placeholder="Amount"
              />
            </div>
          ))}

          <button type="button" className="button button-secondary" onClick={addParticipant}>
            Add participant
          </button>

          <button type="submit" className="button" disabled={loading}>
            {loading ? 'Creating...' : 'Create request'}
          </button>
        </form>

        <StatusMessage type={status.type} message={status.message} />
      </div>

      <div className="panel">
        <div className="panel-header">
          <h3>My group requests</h3>
        </div>

        {requests.length ? (
          <div className="list-stack">
            {requests.map((request) => (
              <div key={request.request_id} className="list-row group-request-row">
                <div>
                  <strong>{request.title}</strong>
                  <small>{request.participants.length} participants</small>
                </div>
                <div className="row-meta group-actions">
                  <span className={`pill ${request.status.toLowerCase()}`}>{request.status}</span>
                  <button type="button" className="button button-small" onClick={() => handlePay(request.request_id)}>
                    Pay now
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">No group requests yet.</div>
        )}
      </div>
    </div>
  );
}
