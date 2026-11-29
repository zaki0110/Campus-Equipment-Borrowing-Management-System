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
};
