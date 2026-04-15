import axios from 'axios';

// API Base URL - Backend server
const API_BASE_URL = 'http://localhost:8000/api';

// Create axios instance with default config
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor to add auth token
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor for error handling
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Token expired or invalid
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// Auth API
export const authAPI = {
    login: (username, password) => {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);
        return api.post('/auth/login', formData, {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
        });
    },
    getMe: () => api.get('/auth/me'),
};

// Users API
export const usersAPI = {
    getAll: (params) => api.get('/users', { params }),
    getById: (id) => api.get(`/users/${id}`),
    sendOtp: (data) => api.post('/users/send-otp', data),
    create: (data, otp) => api.post(`/users?otp=${encodeURIComponent(otp)}`, data),
    update: (id, data) => api.put(`/users/${id}`, data),
    delete: (id) => api.delete(`/users/${id}`),
    revoke: (id) => api.post(`/users/${id}/revoke`),
    changePassword: (id, data) => api.post(`/users/${id}/change-password`, data),
};

// Medicines API
export const medicinesAPI = {
    getAll: (params) => api.get('/medicines', { params }),
    getById: (id) => api.get(`/medicines/${id}`),
    create: (data) => api.post('/medicines', data),
    update: (id, data) => api.put(`/medicines/${id}`, data),
    delete: (id) => api.delete(`/medicines/${id}`),
    getLowStock: () => api.get('/medicines/low-stock'),
    getCategories: () => api.get('/medicines/categories'),
};

// Customers API
export const customersAPI = {
    getAll: (params) => api.get('/customers', { params }),
    getById: (id) => api.get(`/customers/${id}`),
    create: (data) => api.post('/customers', data),
    update: (id, data) => api.put(`/customers/${id}`, data),
    delete: (id) => api.delete(`/customers/${id}`),
    search: (query) => api.get('/customers', { params: { search: query } }),
    quickCreate: (data) => api.post('/customers/quick-create', data),
};

// Suppliers API
export const suppliersAPI = {
    getAll: (params) => api.get('/suppliers', { params }),
    getById: (id) => api.get(`/suppliers/${id}`),
    create: (data) => api.post('/suppliers', data),
    update: (id, data) => api.put(`/suppliers/${id}`, data),
    delete: (id) => api.delete(`/suppliers/${id}`),
};

// Purchases API
export const purchasesAPI = {
    getAll: (params) => api.get('/purchases', { params }),
    getById: (purchaseId, medicineId) => api.get(`/purchases/${purchaseId}/${medicineId}`),
    create: (data) => api.post('/purchases', data),
    delete: (purchaseId, medicineId) => api.delete(`/purchases/${purchaseId}/${medicineId}`),
    getExpiring: () => api.get('/purchases/expiring'),
};

// Sales API
export const salesAPI = {
    getAll: (params) => api.get('/sales', { params }),
    getById: (id) => api.get(`/sales/${id}`),
    create: (data) => api.post('/sales', data),
    delete: (id) => api.delete(`/sales/${id}`),
    getInvoice: (id) => api.get(`/sales/${id}/invoice`),
};

// Reports API
export const reportsAPI = {
    getDashboard: () => api.get('/reports/dashboard'),
    getSales: (params) => api.get('/reports/sales', { params }),
    getInventory: () => api.get('/reports/inventory'),
    getExpiry: () => api.get('/reports/expiry'),
    getSalesAmount: (startDate, endDate) =>
        api.get('/reports/sales-amount', { params: { start_date: startDate, end_date: endDate } }),
    getPurchaseAmount: (startDate, endDate) =>
        api.get('/reports/purchase-amount', { params: { start_date: startDate, end_date: endDate } }),
};

export default api;
