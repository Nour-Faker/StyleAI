const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = 'GET', body } = {}) {
  const isForm = body instanceof FormData;
  let response;
  try {
    response = await fetch(API_URL + path, {
      method,
      headers: body && !isForm ? { 'Content-Type': 'application/json' } : undefined,
      body: isForm ? body : body && JSON.stringify(body),
    });
  } catch {
    throw new ApiError('Le serveur ne répond pas. Vérifie que le backend est lancé.', 0);
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    // Validation errors have a list as detail, written for developers
    const detail = typeof data?.detail === 'string' ? data.detail : 'Une erreur est survenue. Réessaie.';
    throw new ApiError(detail, response.status);
  }
  return data;
}

export const imageUrl = (item) => API_URL + item.image_url;

export const getProfile = () => request('/profile');
export const setCity = (city) => request('/profile', { method: 'PUT', body: { city } });

export const getTodaysOutfit = (occasion) => request(`/recommendations/today?occasion=${occasion}`);
export const getHistory = () => request('/recommendations/history');
export const sendFeedback = (id, feedback) =>
  request(`/recommendations/${id}/feedback`, { method: 'POST', body: { feedback } });

export const getWardrobe = () => request('/wardrobe');
export const getOptions = () => request('/wardrobe/options');
export const updateItem = (id, changes) => request(`/wardrobe/${id}`, { method: 'PATCH', body: changes });
export const deleteItem = (id) => request(`/wardrobe/${id}`, { method: 'DELETE' });
export function uploadItem(file) {
  const body = new FormData();
  body.append('file', file);
  return request('/wardrobe/upload', { method: 'POST', body });
}

export const sendChat = (message, history) =>
  request('/chat', { method: 'POST', body: { message, history } });
