const Api = {
  async request(path, options = {}) {
    const settings = {
      credentials: 'same-origin',
      headers: { Accept: 'application/json' },
      ...options,
    };
    if (options.body !== undefined) {
      settings.headers['Content-Type'] = 'application/json';
    }

    const url = API_BASE_URL + String(path).replace(/^\/api/, '');
    let response;
    try {
      response = await fetch(url, settings);
    } catch (error) {
      throw new Error('Cannot reach the API server. Check that the backend is available.');
    }

    let data;
    try {
      data = await response.json();
    } catch (error) {
      data = {};
    }
    if (!response.ok) {
      throw new Error(data.error || `Request failed (${response.status}).`);
    }
    return data;
  },

  get(path) {
    return this.request(path);
  },

  post(path, body) {
    return this.request(path, { method: 'POST', body: JSON.stringify(body) });
  },

  put(path, body) {
    return this.request(path, { method: 'PUT', body: JSON.stringify(body) });
  },

  delete(path) {
    return this.request(path, { method: 'DELETE' });
  },
};
