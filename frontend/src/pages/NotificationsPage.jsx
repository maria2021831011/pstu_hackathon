import { useEffect, useState } from 'react';

import StatusMessage from '../components/StatusMessage';
import { getNotifications } from '../services/notificationService';
import { formatDate } from '../utils/formatters';

export default function NotificationsPage() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadNotifications = async () => {
      try {
        const data = await getNotifications();
        setNotifications(data || []);
      } catch (loadError) {
        setError(loadError.response?.data?.detail || 'Unable to load notifications.');
      } finally {
        setLoading(false);
      }
    };

    loadNotifications();
  }, []);

  return (
    <div className="panel">
      <div className="panel-header">
        <h3>Notifications</h3>
      </div>

      <StatusMessage type="error" message={error} />

      {loading ? (
        <div className="empty-state">Loading notifications...</div>
      ) : notifications.length ? (
        <div className="list-stack">
          {notifications.map((notification) => (
            <div key={notification.id} className="list-row notification-row">
              <div>
                <strong>{notification.title}</strong>
                <small>{notification.message}</small>
              </div>
              <div className="row-meta">
                <span className={`pill ${notification.status?.toLowerCase() || 'info'}`}>
                  {notification.status || 'INFO'}
                </span>
                <small>{formatDate(notification.time)}</small>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="empty-state">You are all caught up.</div>
      )}
    </div>
  );
}
