/* =============================================
   FITPRO API CLIENT
   api.js — Centralized HTTP layer
   ============================================= */

const API_BASE = 'http://localhost:8000/api';

const api = {
  // ─── Headers ────────────────────────────────
  _getHeaders(isFormData = false) {
    const headers = {};
    const token = localStorage.getItem('token');
    if (token) headers['Authorization'] = `Bearer ${token}`;
    if (!isFormData) headers['Content-Type'] = 'application/json';
    return headers;
  },

  // ─── Error handler ──────────────────────────
  async _handleResponse(response) {
    if (response.status === 401) {
      localStorage.clear();
      window.location.href = '/';
      return;
    }
    if (response.status === 204) return null; // No content
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const message = data.detail || data.message || `Error ${response.status}`;
      throw new Error(Array.isArray(message)
        ? message.map(e => e.msg || e).join(', ')
        : message
      );
    }
    return data;
  },

  // ─── GET ────────────────────────────────────
  async get(endpoint) {
    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'GET',
        headers: this._getHeaders(),
      });
      return await this._handleResponse(response);
    } catch (err) {
      if (err.name === 'TypeError') throw new Error('No se pudo conectar al servidor. Verifique su conexión.');
      throw err;
    }
  },

  // ─── POST ───────────────────────────────────
  async post(endpoint, data = {}) {
    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        headers: this._getHeaders(),
        body: JSON.stringify(data),
      });
      return await this._handleResponse(response);
    } catch (err) {
      if (err.name === 'TypeError') throw new Error('No se pudo conectar al servidor. Verifique su conexión.');
      throw err;
    }
  },

  // ─── PUT ────────────────────────────────────
  async put(endpoint, data = {}) {
    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'PUT',
        headers: this._getHeaders(),
        body: JSON.stringify(data),
      });
      return await this._handleResponse(response);
    } catch (err) {
      if (err.name === 'TypeError') throw new Error('No se pudo conectar al servidor. Verifique su conexión.');
      throw err;
    }
  },

  // ─── PATCH ──────────────────────────────────
  async patch(endpoint, data = {}) {
    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'PATCH',
        headers: this._getHeaders(),
        body: JSON.stringify(data),
      });
      return await this._handleResponse(response);
    } catch (err) {
      if (err.name === 'TypeError') throw new Error('No se pudo conectar al servidor. Verifique su conexión.');
      throw err;
    }
  },

  // ─── DELETE ─────────────────────────────────
  async delete(endpoint) {
    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'DELETE',
        headers: this._getHeaders(),
      });
      return await this._handleResponse(response);
    } catch (err) {
      if (err.name === 'TypeError') throw new Error('No se pudo conectar al servidor. Verifique su conexión.');
      throw err;
    }
  },

  // ─── POST FormData ──────────────────────────
  async postForm(endpoint, formData) {
    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        headers: this._getHeaders(true),
        body: formData,
      });
      return await this._handleResponse(response);
    } catch (err) {
      if (err.name === 'TypeError') throw new Error('No se pudo conectar al servidor. Verifique su conexión.');
      throw err;
    }
  },

  // ─── Auth helpers ───────────────────────────
  async login(email, password) {
    return this.post('/auth/login', { email, password });
  },

  async register(userData) {
    return this.post('/auth/register', userData);
  },

  async getMe() {
    return this.get('/auth/me');
  },

  // ─── Evaluations ────────────────────────────
  async getMyEvaluation() {
    return this.get('/evaluations/me');
  },

  async getEvaluationByUser(userId) {
    return this.get(`/evaluations/user/${userId}`);
  },

  // ─── Routines ────────────────────────────────
  async getMyRoutine() {
    return this.get('/routines/me');
  },

  async getRoutineByUser(userId) {
    return this.get(`/routines/user/${userId}`);
  },

  async updateRoutineNotes(userId, notes) {
    return this.put(`/routines/user/${userId}/notes`, { notes });
  },

  // ─── Meal Plans ──────────────────────────────
  async getMyMealPlan() {
    return this.get('/meal-plans/me');
  },

  // ─── Progress ────────────────────────────────
  async getMyProgress() {
    return this.get('/progress/me');
  },

  async addProgress(data) {
    return this.post('/progress/', data);
  },

  // ─── Appointments ────────────────────────────
  async getMyAppointments() {
    return this.get('/appointments/me');
  },

  async createAppointment(data) {
    return this.post('/appointments/', data);
  },

  async updateAppointmentStatus(id, status, notes = '') {
    return this.patch(`/appointments/${id}/status`, { status, notes });
  },

  async cancelAppointment(id) {
    return this.patch(`/appointments/${id}/status`, { status: 'cancelled' });
  },

  // ─── Coaches ─────────────────────────────────
  async getCoaches() {
    return this.get('/coaches/');
  },

  async getMyCoach() {
    return this.get('/coaches/me');
  },

  async getMyClients() {
    return this.get('/coaches/me/clients');
  },

  async getCoachAppointments() {
    return this.get('/coaches/me/appointments');
  },

  // ─── Admin ───────────────────────────────────
  async getAdminStats() {
    return this.get('/admin/stats');
  },

  async getAdminUsers() {
    return this.get('/admin/users');
  },

  async getAdminCoaches() {
    return this.get('/admin/coaches');
  },

  async getAdminAppointments() {
    return this.get('/admin/appointments');
  },

  async assignCoach(userId, coachId) {
    return this.patch(`/admin/users/${userId}/assign-coach`, { coach_id: coachId });
  },

  async toggleUserActive(userId) {
    return this.patch(`/admin/users/${userId}/toggle-active`, {});
  },

  async toggleCoachAvailable(coachId) {
    return this.patch(`/admin/coaches/${coachId}/toggle-available`, {});
  },
};

// Export globally
window.api = api;
