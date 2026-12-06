const Auth = {
  async currentUser() {
    try {
      const data = await Api.get('/api/auth/me');
      return data.user || null;
    } catch (error) {
      return null;
    }
  },

  dashboardUrl() {
    return 'campus-equipment-frontend.html';
  },

  async requireAuth() {
    const user = await this.currentUser();
    if (!user) {
      window.location.replace('login.html');
      return null;
    }
    return user;
  },

  async requireAdmin() {
    const user = await this.requireAuth();
    if (!user) return null;
    if (user.role !== 'admin') {
      window.location.replace(this.dashboardUrl());
      return null;
    }
    return user;
  },

  async logout() {
    await Api.post('/api/auth/logout', {}).catch(() => null);
    window.location.replace('login.html');
  },
};
