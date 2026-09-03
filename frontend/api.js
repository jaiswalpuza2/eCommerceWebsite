/**
 * api.js — Sastosaman API client
 * All network calls to the Django backend live here.
 * Base URL: http://127.0.0.1:8000/api
 */

const API_BASE = "http://127.0.0.1:8000/api";

// ---------------------------------------------------------------------------
// Token helpers
// ---------------------------------------------------------------------------
const Auth = {
  getAccess: () => localStorage.getItem("access_token"),
  getRefresh: () => localStorage.getItem("refresh_token"),
  getUser: () => {
    try {
      return JSON.parse(localStorage.getItem("user")) || null;
    } catch {
      return null;
    }
  },

  /** Returns true if the stored user is admin (is_staff OR is_superuser). */
  isAdmin: () => {
    try {
      const user = JSON.parse(localStorage.getItem("user"));
      return !!(user && (user.is_staff || user.is_superuser));
    } catch {
      return false;
    }
  },

  save(tokens, user) {
    localStorage.setItem("access_token", tokens.access);
    localStorage.setItem("refresh_token", tokens.refresh);
    if (user) localStorage.setItem("user", JSON.stringify(user));
  },

  clear() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user");
  },

  isLoggedIn: () => !!localStorage.getItem("access_token"),
};

// ---------------------------------------------------------------------------
// Core fetch wrapper with automatic token refresh
// ---------------------------------------------------------------------------
async function apiFetch(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };

  const access = Auth.getAccess();
  if (access) headers["Authorization"] = `Bearer ${access}`;

  let response = await fetch(url, { ...options, headers });

  // 401 → try refreshing the token once
  if (response.status === 401 && Auth.getRefresh()) {
    const refreshed = await fetch(`${API_BASE}/auth/token/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh: Auth.getRefresh() }),
    });

    if (refreshed.ok) {
      const data = await refreshed.json();
      localStorage.setItem("access_token", data.access);
      headers["Authorization"] = `Bearer ${data.access}`;
      response = await fetch(url, { ...options, headers });
    } else {
      // Refresh also failed — session is truly expired
      Auth.clear();
      window.location.href = "login.html";
      return null;
    }
  }

  return response;
}

// ---------------------------------------------------------------------------
// Auth API
// ---------------------------------------------------------------------------
const AuthAPI = {
  async register(fullName, email, password, confirmPassword) {
    const res = await apiFetch("/auth/register/", {
      method: "POST",
      body: JSON.stringify({
        full_name: fullName,
        email,
        password,
        confirm_password: confirmPassword,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw data;
    Auth.save(data.tokens, data.user);
    return data;
  },

  async login(email, password) {
    const res = await apiFetch("/auth/login/", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json();
    if (!res.ok) throw data;
    Auth.save({ access: data.access, refresh: data.refresh }, data.user);
    return data;
  },

  async logout() {
    const refresh = Auth.getRefresh();
    if (refresh) {
      await apiFetch("/auth/logout/", {
        method: "POST",
        body: JSON.stringify({ refresh }),
      });
    }
    Auth.clear();
  },

  async getProfile() {
    const res = await apiFetch("/auth/profile/");
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async updateProfile(data) {
    const res = await apiFetch("/auth/profile/", {
      method: "PATCH",
      body: JSON.stringify(data),
    });
    if (!res.ok) throw await res.json();
    return res.json();
  },
};

// ---------------------------------------------------------------------------
// Products API
// ---------------------------------------------------------------------------
const ProductsAPI = {
  async list(params = {}) {
    const qs = new URLSearchParams(params).toString();
    const res = await apiFetch(`/products/?${qs}`);
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async get(id) {
    const res = await apiFetch(`/products/${id}/`);
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async featured() {
    const res = await apiFetch("/products/featured/");
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async categories() {
    const res = await apiFetch("/products/categories/");
    if (!res.ok) throw await res.json();
    return res.json();
  },
};

// ---------------------------------------------------------------------------
// Cart API  (requires login)
// ---------------------------------------------------------------------------
const CartAPI = {
  async get() {
    const res = await apiFetch("/cart/");
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async add(productId, quantity = 1) {
    const res = await apiFetch("/cart/add/", {
      method: "POST",
      body: JSON.stringify({ product_id: productId, quantity }),
    });
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async updateItem(itemId, quantity) {
    const res = await apiFetch(`/cart/items/${itemId}/`, {
      method: "PATCH",
      body: JSON.stringify({ quantity }),
    });
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async removeItem(itemId) {
    const res = await apiFetch(`/cart/items/${itemId}/`, { method: "DELETE" });
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async clear() {
    const res = await apiFetch("/cart/", { method: "DELETE" });
    if (!res.ok) throw await res.json();
    return res.json();
  },
};

// ---------------------------------------------------------------------------
// Orders API  (requires login)
// ---------------------------------------------------------------------------
const OrdersAPI = {
  async checkout(formData) {
    const res = await apiFetch("/orders/checkout/", {
      method: "POST",
      body: JSON.stringify(formData),
    });
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async list() {
    const res = await apiFetch("/orders/");
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async get(id) {
    const res = await apiFetch(`/orders/${id}/`);
    if (!res.ok) throw await res.json();
    return res.json();
  },

  async pay(orderId, paymentMethod = "cash", transactionId = "") {
    const res = await apiFetch(`/orders/${orderId}/pay/`, {
      method: "POST",
      body: JSON.stringify({ payment_method: paymentMethod, transaction_id: transactionId }),
    });
    if (!res.ok) throw await res.json();
    return res.json();
  },
};

// Make everything globally available
window.API_BASE = API_BASE;
window.Auth = Auth;
window.AuthAPI = AuthAPI;
window.ProductsAPI = ProductsAPI;
window.CartAPI = CartAPI;
window.OrdersAPI = OrdersAPI;
