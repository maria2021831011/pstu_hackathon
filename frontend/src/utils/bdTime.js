// Bangladesh timezone helpers (UTC+6 / Asia/Dhaka)
//
// All timestamps coming from the backend may be either UTC ISO strings or
// already BD-time ISO strings. We coerce safely and render in BD locale.

const BD_OFFSET_MINUTES = 6 * 60;
const BD_LOCALE = 'en-GB';

const pad = (n) => String(n).padStart(2, '0');

export const toBDDate = (value) => {
  if (!value) return null;
  try {
    const raw = String(value).replace('Z', '+00:00');
    const d = new Date(raw);
    if (Number.isNaN(d.getTime())) return null;
    // Convert from local-tz interpretation to BD by re-anchoring with offset.
    const localMs = d.getTime();
    const bdMs = localMs + (BD_OFFSET_MINUTES - d.getTimezoneOffset()) * 60_000;
    return new Date(bdMs);
  } catch {
    return null;
  }
};

export const formatBDDateTime = (value) => {
  const d = toBDDate(value);
  if (!d) return '—';
  return `${pad(d.getDate())} ${d.toLocaleString(BD_LOCALE, { month: 'short' })} ${d.getFullYear()}, ${pad(d.getHours())}:${pad(d.getMinutes())}`;
};

export const formatBDDate = (value) => {
  const d = toBDDate(value);
  if (!d) return '—';
  return `${pad(d.getDate())} ${d.toLocaleString(BD_LOCALE, { month: 'short' })} ${d.getFullYear()}`;
};

export const formatBDTime = (value) => {
  const d = toBDDate(value);
  if (!d) return '—';
  return `${pad(d.getHours())}:${pad(d.getMinutes())}`;
};

export const bdRelativeTime = (value) => {
  const d = toBDDate(value);
  if (!d) return '—';
  const diffMs = Date.now() - d.getTime();
  const sec = Math.round(diffMs / 1000);
  if (sec < 60) return 'just now';
  const min = Math.round(sec / 60);
  if (min < 60) return `${min} min ago`;
  const hr = Math.round(min / 60);
  if (hr < 24) return `${hr} hr ago`;
  const day = Math.round(hr / 24);
  if (day < 7) return `${day} day${day === 1 ? '' : 's'} ago`;
  return formatBDDate(value);
};