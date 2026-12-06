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

    let response;
    try {
      response = await fetch(path, settings);
    } catch (error) {
      throw new Error('Cannot reach the server. Make sure the Flask backend is running.');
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
