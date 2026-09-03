/**
 * script.js — Sastosaman frontend logic
 * Connects every HTML page to the Django REST API via api.js.
 *
 * Pages handled:
 *   index.html          → featured products
 *   products.html       → product listing with filters + search
 *   product-detail.html → single product, add-to-cart
 *   cart.html           → server-side cart view
 *   checkout.html       → checkout form + order summary
 *   login.html          → login form
 *   signup.html         → registration form
 */

// ---------------------------------------------------------------------------
// Utility helpers
// ---------------------------------------------------------------------------

/** Show a temporary toast notification */
function showToast(message, type = "success") {
  const existing = document.querySelector(".site-toast");
  if (existing) existing.remove();

  const toast = document.createElement("div");
  toast.className = "site-toast";
  toast.textContent = message;
  toast.style.cssText = `
    position:fixed;bottom:24px;right:24px;padding:12px 20px;border-radius:6px;
    font-family:Poppins,sans-serif;font-size:14px;font-weight:500;
    color:#fff;z-index:9999;box-shadow:0 4px 14px rgba(0,0,0,.18);
    background:${type === "error" ? "#e53e3e" : "#38a169"};
    animation:slideInToast .3s ease-out;
  `;
  document.body.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transition = "opacity .4s";
    setTimeout(() => toast.remove(), 400);
  }, 3000);
}

// Inject keyframe once
if (!document.getElementById("toast-style")) {
  const s = document.createElement("style");
  s.id = "toast-style";
  s.textContent = `
    @keyframes slideInToast {
      from { transform: translateY(20px); opacity: 0; }
      to   { transform: translateY(0);    opacity: 1; }
    }
    .site-toast { pointer-events: none; }
  `;
  document.head.appendChild(s);
}

/** Format price in NRs */
const fmt = (n) => `NRs ${parseFloat(n).toLocaleString("en-NP")}`;

/** Extract first error string from DRF error response */
function extractError(errObj) {
  if (!errObj) return "Something went wrong.";
  if (typeof errObj === "string") return errObj;
  const values = Object.values(errObj);
  if (!values.length) return "Something went wrong.";
  const first = values[0];
  if (Array.isArray(first)) return first[0];
  if (typeof first === "string") return first;
  return JSON.stringify(first);
}

/** Display an inline error message below a form */
function showFormError(formEl, message) {
  let errDiv = formEl.querySelector(".form-api-error");
  if (!errDiv) {
    errDiv = document.createElement("div");
    errDiv.className = "form-api-error";
    errDiv.style.cssText =
      "color:#e53e3e;background:#fff5f5;border:1px solid #feb2b2;border-radius:4px;" +
      "padding:10px 14px;margin-bottom:12px;font-size:14px;";
    formEl.prepend(errDiv);
  }
  errDiv.textContent = message;
  errDiv.style.display = "block";
}

function clearFormError(formEl) {
  const errDiv = formEl.querySelector(".form-api-error");
  if (errDiv) errDiv.style.display = "none";
}

// ---------------------------------------------------------------------------
// Shared: cart count badge (header)
// ---------------------------------------------------------------------------
async function refreshCartCount() {
  const badges = document.querySelectorAll(".cart-count");
  if (!badges.length) return;

  if (!Auth.isLoggedIn()) {
    badges.forEach((b) => (b.textContent = "0"));
    return;
  }
  try {
    const cart = await CartAPI.get();
    badges.forEach((b) => (b.textContent = cart.item_count || 0));
  } catch {
    badges.forEach((b) => (b.textContent = "0"));
  }
}

// ---------------------------------------------------------------------------
// Shared: update header nav based on auth state
// Replaces the plain login icon with a user dropdown when logged in
// ---------------------------------------------------------------------------
function updateAuthNav() {
  const user = Auth.getUser();

  // Find every login icon link across all headers on the page
  document.querySelectorAll('a[href="login.html"].icon-btn').forEach((loginLink) => {
    if (!user) {
      // Not logged in — keep the plain login icon as-is
      return;
    }

    // Already replaced? skip
    if (loginLink.parentElement.classList.contains("user-menu")) return;

    // Build the dropdown wrapper
    const wrapper = document.createElement("div");
    wrapper.className = "user-menu";

    const firstName = (user.full_name || user.email).split(" ")[0];

    wrapper.innerHTML = `
      <button class="user-menu-btn" aria-haspopup="true" aria-expanded="false">
        <i class="fas fa-user-circle"></i>
        <span class="user-name">${firstName}</span>
        <i class="fas fa-chevron-down" style="font-size:11px;opacity:0.7;"></i>
      </button>
      <div class="user-dropdown">
        <a href="#" style="pointer-events:none;opacity:0.6;font-size:12px;">
          ${user.email}
        </a>
        <div class="dropdown-divider"></div>
        ${user.is_staff || user.is_superuser ? `<a href="admin-dashboard.html"><i class="fas fa-chart-pie"></i> Admin Dashboard</a><div class="dropdown-divider"></div>` : ""}
        <button class="logout-btn" data-action="logout">
          <i class="fas fa-sign-out-alt"></i> Logout
        </button>
      </div>`;

    // Replace the login link with the dropdown
    loginLink.parentNode.replaceChild(wrapper, loginLink);

    // Toggle dropdown on button click
    const btn = wrapper.querySelector(".user-menu-btn");
    const dropdown = wrapper.querySelector(".user-dropdown");

    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const isOpen = dropdown.classList.toggle("open");
      btn.setAttribute("aria-expanded", isOpen);
    });

    // Close when clicking outside
    document.addEventListener("click", () => {
      dropdown.classList.remove("open");
      btn.setAttribute("aria-expanded", "false");
    });
  });
}

// ---------------------------------------------------------------------------
// Shared: add-to-cart handler (delegated — works on any page)
// ---------------------------------------------------------------------------
async function handleAddToCart(e) {
  const btn =
    e.target.closest(".quick-add-btn") ||
    (e.target.id === "add-to-cart-btn" ? e.target : null);
  if (!btn) return;

  e.preventDefault();

  if (!Auth.isLoggedIn()) {
    showToast("Please log in to add items to your cart.", "error");
    setTimeout(() => (window.location.href = "login.html"), 1500);
    return;
  }

  // Get the product ID from the closest card or from the URL
  let productId;
  const card = btn.closest("[data-product-id]");
  if (card) {
    productId = parseInt(card.dataset.productId, 10);
  } else {
    // product-detail page: read from URL
    const params = new URLSearchParams(window.location.search);
    productId = parseInt(params.get("id"), 10);
  }

  if (!productId) return;

  const originalText = btn.textContent;
  btn.disabled = true;
  btn.textContent = "Adding…";

  try {
    const cart = await CartAPI.add(productId, 1);
    const badges = document.querySelectorAll(".cart-count");
    badges.forEach((b) => (b.textContent = cart.item_count || 0));
    btn.textContent = "Added!";
    btn.style.background = "#38a169";
    showToast("Item added to cart!");
    setTimeout(() => {
      btn.textContent = originalText;
      btn.style.background = "";
      btn.disabled = false;
    }, 2000);
  } catch (err) {
    btn.textContent = originalText;
    btn.disabled = false;
    showToast(extractError(err), "error");
  }
}

// ---------------------------------------------------------------------------
// Shared: search box in header
// ---------------------------------------------------------------------------
function setupHeaderSearch() {
  const boxes = document.querySelectorAll(".search-box");
  boxes.forEach((box) => {
    const input = box.querySelector("input");
    const button = box.querySelector("button");
    if (!input || !button) return;

    const doSearch = () => {
      const q = input.value.trim();
      if (q) {
        window.location.href = `products.html?search=${encodeURIComponent(q)}`;
      }
    };
    button.addEventListener("click", doSearch);
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") doSearch();
    });
  });
}

// ---------------------------------------------------------------------------
// Shared: mobile menu toggle
// ---------------------------------------------------------------------------
function setupMobileMenu() {
  const btn = document.querySelector(".mobile-menu-btn");
  if (!btn) return;
  btn.addEventListener("click", () => {
    const nav = document.querySelector(".main-nav");
    if (nav) nav.classList.toggle("active");
    btn.classList.toggle("active");
  });
}

// ---------------------------------------------------------------------------
// Product card builder (reused across pages)
// ---------------------------------------------------------------------------
function createProductCard(product) {
  const card = document.createElement("div");
  card.className = "product-card";
  card.dataset.productId = product.id;
  card.dataset.condition = product.condition || "";
  card.dataset.size = product.size || "";
  card.dataset.price = product.price || 0;
  card.dataset.category = product.category_slug || product.category || "";

  const imgSrc = product.display_image || product.image_url || "";
  const badgeHtml = product.is_featured
    ? '<span class="product-badge">Featured</span>'
    : "";
  const catDisplay = product.category_name || "Clothing";

  card.innerHTML = `
    <div class="product-image">
      <a href="product-detail.html?id=${product.id}">
        <img src="${imgSrc}" alt="${product.name}" loading="lazy"
             onerror="this.src='https://via.placeholder.com/300x400?text=No+Image'">
      </a>
      ${badgeHtml}
    </div>
    <div class="product-details">
      <span class="product-category">${catDisplay}</span>
      <h3><a href="product-detail.html?id=${product.id}">${product.name}</a></h3>
      <span class="product-price">${fmt(product.price)}</span>
      <span class="product-size">Size: ${(product.size || "—").toUpperCase()}</span>
      <button class="quick-add-btn">Add to Cart</button>
    </div>
  `;
  return card;
}

// ---------------------------------------------------------------------------
// PAGE: index.html — featured products
// ---------------------------------------------------------------------------
async function initIndexPage() {
  const grid = document.getElementById("featured-products-grid");
  if (!grid) return;

  grid.innerHTML = '<p style="text-align:center;padding:2rem;">Loading…</p>';

  try {
    const data = await ProductsAPI.featured();
    const products = Array.isArray(data) ? data : data.results || [];
    grid.innerHTML = "";

    if (!products.length) {
      grid.innerHTML = "<p>No featured products yet.</p>";
      return;
    }
    products.slice(0, 4).forEach((p) => grid.appendChild(createProductCard(p)));
  } catch {
    grid.innerHTML = "<p>Could not load products. Make sure the backend is running.</p>";
  }
}

// ---------------------------------------------------------------------------
// PAGE: products.html — listing + filters
// ---------------------------------------------------------------------------
let currentPage = 1;
let currentFilters = {};
let totalPages = 1;

async function loadProducts() {
  const grid = document.getElementById("products-grid");
  const feedback = document.getElementById("filter-feedback");
  if (!grid) return;

  grid.innerHTML = '<p style="padding:2rem;text-align:center;">Loading products…</p>';

  const params = { page: currentPage, ...currentFilters };

  try {
    const data = await ProductsAPI.list(params);
    const products = Array.isArray(data) ? data : data.results || [];
    totalPages = data.total_pages || Math.ceil((data.count || products.length) / 12) || 1;

    grid.innerHTML = "";
    if (!products.length) {
      grid.innerHTML =
        '<div class="no-products-message"><p>No products match your filters. Try adjusting your criteria.</p></div>';
      if (feedback) feedback.innerHTML = "";
      renderPagination();
      return;
    }

    products.forEach((p) => grid.appendChild(createProductCard(p)));

    if (feedback) {
      const count = data.count || products.length;
      feedback.innerHTML = `<div class="filter-results-count"><p>Showing ${count} product${count !== 1 ? "s" : ""}</p></div>`;
    }

    renderPagination();
  } catch (err) {
    grid.innerHTML = `<p style="color:red;">Error loading products: ${extractError(err)}</p>`;
  }
}

function renderPagination() {
  const container = document.getElementById("pagination");
  if (!container) return;
  container.innerHTML = "";

  if (totalPages <= 1) {
    container.style.display = "none";
    return;
  }
  container.style.display = "flex";

  const makeBtn = (label, page, disabled = false, active = false) => {
    const btn = document.createElement("button");
    btn.className = "pagination-btn" + (active ? " active" : "");
    btn.innerHTML = label;
    btn.disabled = disabled;
    btn.addEventListener("click", () => {
      currentPage = page;
      loadProducts();
      window.scrollTo(0, 0);
    });
    return btn;
  };

  if (currentPage > 1)
    container.appendChild(makeBtn('<i class="fas fa-chevron-left"></i>', currentPage - 1));

  for (let i = 1; i <= totalPages; i++)
    container.appendChild(makeBtn(i, i, false, i === currentPage));

  if (currentPage < totalPages)
    container.appendChild(makeBtn('<i class="fas fa-chevron-right"></i>', currentPage + 1));
}

function initProductsPage() {
  const params = new URLSearchParams(window.location.search);

  // Pre-select category from URL query param
  const catParam = params.get("category");
  const searchParam = params.get("search");

  if (catParam) {
    currentFilters.category = catParam;
    document.querySelectorAll(".category-filter").forEach((f) => {
      if (f.dataset.category === catParam) f.classList.add("active");
    });
  }

  if (searchParam) {
    currentFilters.search = searchParam;
    const searchInputs = document.querySelectorAll(".search-box input");
    searchInputs.forEach((i) => (i.value = searchParam));
  }

  loadProducts();

  // Category filter clicks
  document.querySelectorAll(".category-filter").forEach((f) => {
    f.addEventListener("click", (e) => {
      e.preventDefault();
      document.querySelectorAll(".category-filter").forEach((x) => x.classList.remove("active"));
      f.classList.add("active");
      currentFilters.category = f.dataset.category;
      currentPage = 1;
      loadProducts();
      window.scrollTo(0, 0);
    });
  });

  // Apply filters button
  const applyBtn = document.querySelector(".apply-filters-btn");
  if (applyBtn) {
    applyBtn.addEventListener("click", () => {
      const minPriceEl = document.getElementById("min-price-input");
      const maxPriceEl = document.getElementById("max-price-input");
      const conditions = [...document.querySelectorAll('input[name="condition"]:checked')].map(
        (c) => c.value
      );
      const sizes = [...document.querySelectorAll('input[name="size"]:checked')].map(
        (s) => s.value
      );

      if (minPriceEl && minPriceEl.value) currentFilters.min_price = minPriceEl.value;
      if (maxPriceEl && maxPriceEl.value) currentFilters.max_price = maxPriceEl.value;
      if (conditions.length) currentFilters.condition = conditions[0]; // API supports one at a time
      if (sizes.length) currentFilters.size = sizes[0];

      currentPage = 1;
      loadProducts();
    });
  }

  // Clear filters button
  const clearBtn = document.getElementById("clear-filters-btn");
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      currentFilters = {};
      currentPage = 1;
      document.querySelectorAll(".category-filter").forEach((f) => f.classList.remove("active"));
      document.querySelectorAll('input[name="condition"]').forEach((c) => (c.checked = false));
      document.querySelectorAll('input[name="size"]').forEach((s) => (s.checked = false));
      const minEl = document.getElementById("min-price-input");
      const maxEl = document.getElementById("max-price-input");
      if (minEl) minEl.value = "";
      if (maxEl) maxEl.value = "";
      loadProducts();
    });
  }

  // Collapsible filter sections on mobile
  document.querySelectorAll(".filter-section h3").forEach((h) => {
    h.addEventListener("click", () => {
      if (window.innerWidth < 768) h.parentElement.classList.toggle("collapsed");
    });
  });
}

// ---------------------------------------------------------------------------
// PAGE: product-detail.html
// ---------------------------------------------------------------------------
async function initProductDetailPage() {
  const container = document.getElementById("product-detail-container");
  if (!container) return;

  const params = new URLSearchParams(window.location.search);
  const productId = parseInt(params.get("id"), 10);

  if (!productId) {
    container.innerHTML = notFoundHTML();
    return;
  }

  container.innerHTML = '<p style="padding:2rem;text-align:center;">Loading product…</p>';

  try {
    const product = await ProductsAPI.get(productId);
    document.title = `${product.name} – Sastosaman`;
    renderBreadcrumbs(product);
    renderProductDetail(product);
    renderRelatedProducts(product);
    setupProductDetailEvents();
  } catch {
    container.innerHTML = notFoundHTML();
  }
}

function notFoundHTML() {
  return `
    <div class="product-not-found" style="padding:3rem;text-align:center;">
      <h2>Product Not Found</h2>
      <p>Sorry, the product you're looking for could not be found.</p>
      <a href="products.html" class="btn btn-primary">Back to Products</a>
    </div>`;
}

function renderBreadcrumbs(product) {
  const el = document.getElementById("product-breadcrumbs");
  if (!el) return;
  el.innerHTML = `
    <ul>
      <li><a href="index.html">Home</a></li>
      <li><a href="products.html">Shop</a></li>
      <li><a href="products.html?category=${product.category_slug || ""}">${product.category_name || "All"}</a></li>
      <li>${product.name}</li>
    </ul>`;
}

function getConditionDescription(condition) {
  const map = {
    new: "Brand new or never worn item with original tags still attached.",
    "like-new": "Item appears unworn and shows no signs of use.",
    excellent: "Minimal signs of wear. Maintained in great condition.",
    good: "Some signs of wear but still in good condition.",
    fair: "Noticeable signs of wear but still functional and wearable.",
  };
  return map[condition] || "Item is in used condition.";
}

function renderProductDetail(product) {
  const el = document.getElementById("product-detail-container");
  if (!el) return;

  const imgSrc = product.display_image || "https://via.placeholder.com/600x700?text=No+Image";
  const conditionDisplay =
    (product.condition || "good").charAt(0).toUpperCase() + (product.condition || "good").slice(1);
  const stockBadge =
    product.stock === 0
      ? '<span style="color:#e53e3e;font-weight:600;">Out of stock</span>'
      : product.stock <= 5
      ? `<span style="color:#dd6b20;font-weight:600;">Only ${product.stock} left!</span>`
      : `<span style="color:#38a169;">In stock (${product.stock})</span>`;

  el.innerHTML = `
    <div class="product-gallery">
      <div class="main-image">
        <img id="main-product-image" src="${imgSrc}" alt="${product.name}"
             onerror="this.src='https://via.placeholder.com/600x700?text=No+Image'">
        <div class="image-controls">
          <button class="zoom-btn" id="zoom-toggle"><i class="fas fa-search-plus"></i></button>
        </div>
      </div>
      <div class="thumbnail-gallery">
        <button class="thumbnail active" data-image="${imgSrc}">
          <img src="${imgSrc}" alt="View">
        </button>
      </div>
    </div>

    <div class="product-info">
      <div class="product-badges">
        <span class="badge category-badge">${product.category_name || "Clothing"}</span>
        ${product.brand ? `<span class="badge brand-badge">${product.brand}</span>` : ""}
        ${product.is_featured ? '<span class="badge new-badge">Featured</span>' : ""}
      </div>

      <h1 class="product-title">${product.name}</h1>

      <div class="product-price-condition">
        <span class="price">${fmt(product.price)}</span>
        <span class="condition ${product.condition}">${conditionDisplay}</span>
      </div>

      <p class="product-description">${product.description || ""}</p>

      <div class="product-attributes">
        <div class="attribute">
          <i class="fas fa-tag"></i>
          <div><strong>Size:</strong> ${(product.size || "—").toUpperCase()}</div>
        </div>
        <div class="attribute">
          <i class="fas fa-info-circle"></i>
          <div>
            <strong>Condition:</strong> ${conditionDisplay}
            <p class="condition-details">${getConditionDescription(product.condition)}</p>
          </div>
        </div>
        <div class="attribute">
          <i class="fas fa-box"></i>
          <div><strong>Stock:</strong> ${stockBadge}</div>
        </div>
      </div>

      <div class="add-to-cart-section">
        <button id="add-to-cart-btn" class="add-to-cart-btn"
          ${product.stock === 0 ? "disabled" : ""}>
          <i class="fas fa-shopping-cart"></i>
          ${product.stock === 0 ? "Out of Stock" : "Add to Cart"}
        </button>
      </div>

      <!-- Product Tabs -->
      <div class="product-tabs">
        <div class="tabs-header">
          <button class="tab-btn active" data-tab="details">Details</button>
          <button class="tab-btn" data-tab="sizing">Sizing</button>
          <button class="tab-btn" data-tab="shipping">Shipping</button>
        </div>

        <div class="tab-content active" id="details-tab">
          ${product.material ? `<div class="detail-section"><h3>Material</h3><p>${product.material}</p></div>` : ""}
          ${product.care_instructions ? `<div class="detail-section"><h3>Care Instructions</h3><p>${product.care_instructions}</p></div>` : ""}
          <div class="detail-section">
            <h3>Item Specifics</h3>
            <ul class="specs-list">
              ${product.brand ? `<li>Brand: ${product.brand}</li>` : ""}
              ${product.size ? `<li>Size: ${product.size.toUpperCase()}</li>` : ""}
              <li>Condition: ${conditionDisplay}</li>
              ${product.color ? `<li>Color: ${product.color}</li>` : ""}
              ${product.style ? `<li>Style: ${product.style}</li>` : ""}
              ${product.era ? `<li>Era: ${product.era}</li>` : ""}
            </ul>
          </div>
        </div>

        <div class="tab-content" id="sizing-tab">
          <div class="sizing-info">
            <p>Sizes may differ from modern sizing standards. Check measurements and size up when in doubt.</p>
            <div class="size-chart">
              <table>
                <thead><tr><th>Size</th><th>Chest (cm)</th><th>Shoulder (cm)</th><th>Length (cm)</th></tr></thead>
                <tbody>
                  ${[["xs","86-90","38-40","58-60"],["s","96-100","42-44","62-64"],["m","104-108","45-47","65-67"],["l","112-116","48-50","68-70"],["xl","120-124","51-53","71-73"]]
                    .map(([sz,...vals]) => `<tr ${(product.size||"").toLowerCase()===sz?'class="current-size"':""}><td>${sz.toUpperCase()}</td>${vals.map(v=>`<td>${v}</td>`).join("")}</tr>`)
                    .join("")}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div class="tab-content" id="shipping-tab">
          <div class="shipping-info">
            <div class="shipping-section">
              <i class="fas fa-truck"></i>
              <div><h3>Delivery</h3><p>2–4 days in Kathmandu Valley. 5–7 days elsewhere in Nepal.</p></div>
            </div>
            <div class="shipping-section">
              <i class="fas fa-exchange-alt"></i>
              <div><h3>Returns</h3><p>Returns accepted within 7 days if item doesn't match description.</p></div>
            </div>
            <div class="shipping-section">
              <i class="fas fa-credit-card"></i>
              <div><h3>Payment</h3><p>Cash on Delivery · eSewa · Khalti</p></div>
            </div>
          </div>
        </div>
      </div>
    </div>`;
}

async function renderRelatedProducts(product) {
  const container = document.getElementById("related-products-grid");
  if (!container) return;
  try {
    const data = await ProductsAPI.list({
      category: product.category_slug || "",
      page: 1,
    });
    const products = (Array.isArray(data) ? data : data.results || [])
      .filter((p) => p.id !== product.id)
      .slice(0, 4);

    if (!products.length) {
      const section = document.querySelector(".related-products");
      if (section) section.style.display = "none";
      return;
    }
    container.innerHTML = "";
    products.forEach((p) => container.appendChild(createProductCard(p)));
  } catch {
    /* silently hide related section on error */
    const section = document.querySelector(".related-products");
    if (section) section.style.display = "none";
  }
}

function setupProductDetailEvents() {
  // Tab switching
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-content").forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      const tab = document.getElementById(`${btn.dataset.tab}-tab`);
      if (tab) tab.classList.add("active");
    });
  });

  // Zoom toggle
  const zoomBtn = document.getElementById("zoom-toggle");
  const mainImg = document.querySelector(".main-image");
  if (zoomBtn && mainImg) {
    zoomBtn.addEventListener("click", () => {
      mainImg.classList.toggle("zoomed");
      const icon = zoomBtn.querySelector("i");
      icon.className = mainImg.classList.contains("zoomed")
        ? "fas fa-search-minus"
        : "fas fa-search-plus";
    });
  }
}

// ---------------------------------------------------------------------------
// PAGE: cart.html
// ---------------------------------------------------------------------------
async function initCartPage() {
  const emptyDiv = document.getElementById("empty-cart");
  const filledDiv = document.getElementById("cart-with-items");
  const itemsContainer = document.getElementById("cart-items-container");

  if (!emptyDiv || !filledDiv || !itemsContainer) return;

  if (!Auth.isLoggedIn()) {
    emptyDiv.style.display = "block";
    filledDiv.style.display = "none";
    emptyDiv.innerHTML = `
      <div class="empty-cart-icon"><i class="fas fa-shopping-bag"></i></div>
      <h2>Sign in to view your cart</h2>
      <p>Your cart is saved to your account.</p>
      <a href="login.html" class="btn btn-primary">Sign In</a>`;
    return;
  }

  await renderCartPage();
}

async function renderCartPage() {
  const emptyDiv = document.getElementById("empty-cart");
  const filledDiv = document.getElementById("cart-with-items");
  const itemsContainer = document.getElementById("cart-items-container");
  if (!emptyDiv || !filledDiv || !itemsContainer) return;

  try {
    const cart = await CartAPI.get();
    const items = cart.items || [];

    if (!items.length) {
      emptyDiv.style.display = "block";
      filledDiv.style.display = "none";
      return;
    }

    emptyDiv.style.display = "none";
    filledDiv.style.display = "block";
    itemsContainer.innerHTML = "";

    items.forEach((item) => {
      const product = item.product_detail || {};
      const imgSrc =
        product.display_image ||
        "https://via.placeholder.com/80x100?text=Item";

      const row = document.createElement("div");
      row.className = "cart-item";
      row.dataset.itemId = item.id;
      row.innerHTML = `
        <div class="cart-product">
          <div class="cart-product-image">
            <img src="${imgSrc}" alt="${product.name || "Product"}"
                 onerror="this.src='https://via.placeholder.com/80x100?text=Item'">
          </div>
          <div class="cart-product-details">
            <h3>${product.name || "Unknown product"}</h3>
            <span class="product-category">${product.category_name || "Clothing"}</span>
            <span class="product-size">Size: ${(product.size || "—").toUpperCase()}</span>
          </div>
        </div>
        <div class="cart-price">${fmt(product.price || 0)}</div>
        <div class="cart-quantity">
          <button class="quantity-btn decrease-btn" data-item-id="${item.id}">-</button>
          <input type="number" class="quantity-input" value="${item.quantity}"
                 min="1" max="50" data-item-id="${item.id}">
          <button class="quantity-btn increase-btn" data-item-id="${item.id}">+</button>
        </div>
        <div class="cart-total">${fmt(item.subtotal || 0)}</div>
        <button class="cart-remove" data-item-id="${item.id}">
          <i class="fas fa-trash-alt"></i> Remove
        </button>`;
      itemsContainer.appendChild(row);
    });

    // Update totals
    const subtotalEl = document.getElementById("cart-subtotal");
    const totalEl = document.getElementById("cart-total");
    if (subtotalEl) subtotalEl.textContent = fmt(cart.total || 0);
    if (totalEl) totalEl.textContent = fmt(cart.total || 0);

    // Cart count badge
    document
      .querySelectorAll(".cart-count")
      .forEach((b) => (b.textContent = cart.item_count || 0));

    // Attach event listeners
    attachCartEventListeners();
  } catch (err) {
    itemsContainer.innerHTML = `<p style="color:red;">Could not load cart: ${extractError(err)}</p>`;
  }
}

function attachCartEventListeners() {
  document.querySelectorAll(".decrease-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const itemId = btn.dataset.itemId;
      const input = document.querySelector(`.quantity-input[data-item-id="${itemId}"]`);
      const newQty = Math.max(1, parseInt(input.value, 10) - 1);
      await updateCartItem(itemId, newQty);
    });
  });

  document.querySelectorAll(".increase-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const itemId = btn.dataset.itemId;
      const input = document.querySelector(`.quantity-input[data-item-id="${itemId}"]`);
      const newQty = parseInt(input.value, 10) + 1;
      await updateCartItem(itemId, newQty);
    });
  });

  document.querySelectorAll(".quantity-input").forEach((input) => {
    input.addEventListener("change", async () => {
      const itemId = input.dataset.itemId;
      const qty = Math.max(1, parseInt(input.value, 10) || 1);
      await updateCartItem(itemId, qty);
    });
  });

  document.querySelectorAll(".cart-remove").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const itemId = btn.dataset.itemId;
      try {
        await CartAPI.removeItem(itemId);
        await renderCartPage();
        showToast("Item removed from cart.");
      } catch (err) {
        showToast(extractError(err), "error");
      }
    });
  });
}

async function updateCartItem(itemId, quantity) {
  try {
    await CartAPI.updateItem(itemId, quantity);
    await renderCartPage();
  } catch (err) {
    showToast(extractError(err), "error");
  }
}

// ---------------------------------------------------------------------------
// PAGE: checkout.html
// ---------------------------------------------------------------------------
async function initCheckoutPage() {
  if (!Auth.isLoggedIn()) {
    showToast("Please log in to checkout.", "error");
    setTimeout(() => (window.location.href = "login.html"), 1500);
    return;
  }

  // Populate order summary from server cart
  try {
    const cart = await CartAPI.get();
    renderCheckoutSummary(cart);
  } catch {
    showToast("Could not load cart. Please try again.", "error");
  }

  // Pre-fill profile data
  try {
    const profile = await AuthAPI.getProfile();
    const firstNameEl = document.getElementById("first-name");
    const lastNameEl = document.getElementById("last-name");
    const phoneEl = document.getElementById("phone");
    const addressEl = document.getElementById("address");

    if (profile.full_name) {
      const parts = profile.full_name.trim().split(" ");
      if (firstNameEl) firstNameEl.value = parts[0] || "";
      if (lastNameEl) lastNameEl.value = parts.slice(1).join(" ") || "";
    }
    if (phoneEl && profile.phone) phoneEl.value = profile.phone;
    if (addressEl && profile.address) addressEl.value = profile.address;
  } catch {
    /* profile prefill is best-effort */
  }

  // Shipping cost toggle
  document.querySelectorAll('input[name="shipping"]').forEach((opt) => {
    opt.addEventListener("change", () => {
      const cost = opt.value === "express" ? 300 : 150;
      const shippingEl = document.getElementById("checkout-shipping");
      const totalEl = document.getElementById("checkout-total");
      const subtotalEl = document.getElementById("checkout-subtotal");
      if (shippingEl) shippingEl.textContent = `NRs ${cost}`;
      if (subtotalEl && totalEl) {
        const sub = parseFloat(subtotalEl.textContent.replace(/[^0-9.]/g, "")) || 0;
        if (totalEl) totalEl.textContent = `NRs ${sub + cost}`;
      }
    });
  });

  // Form submit
  const form = document.getElementById("checkout-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFormError(form);

    const shippingOpt = form.querySelector('input[name="shipping"]:checked');
    const paymentOpt = form.querySelector('input[name="payment"]:checked');

    const payload = {
      first_name: form.querySelector("#first-name")?.value.trim() || "",
      last_name: form.querySelector("#last-name")?.value.trim() || "",
      phone: form.querySelector("#phone")?.value.trim() || "",
      address: form.querySelector("#address")?.value.trim() || "",
      city: form.querySelector("#city")?.value.trim() || "",
      shipping_method: shippingOpt?.value || "standard",
      payment_method: paymentOpt?.value || "cash",
      notes: form.querySelector("#order-notes")?.value.trim() || "",
    };

    const submitBtn = form.querySelector(".checkout-btn");
    submitBtn.textContent = "Processing…";
    submitBtn.disabled = true;

    try {
      const result = await OrdersAPI.checkout(payload);
      const orderId = result.order?.id;

      // If not cash-on-delivery, trigger mock payment
      if (payload.payment_method !== "cash" && orderId) {
        await OrdersAPI.pay(orderId, payload.payment_method, "MOCK-" + Date.now());
      }

      showToast("Order placed successfully! Thank you for shopping with Sastosaman.");

      // Redirect to confirmation
      setTimeout(() => {
        window.location.href = orderId
          ? `index.html?order_success=1&order_id=${orderId}`
          : "index.html";
      }, 2000);
    } catch (err) {
      submitBtn.textContent = "Complete Order";
      submitBtn.disabled = false;
      showFormError(form, extractError(err));
    }
  });
}

function renderCheckoutSummary(cart) {
  const itemsEl = document.getElementById("checkout-items");
  const subtotalEl = document.getElementById("checkout-subtotal");
  const shippingEl = document.getElementById("checkout-shipping");
  const totalEl = document.getElementById("checkout-total");

  if (!itemsEl) return;

  const items = cart.items || [];
  if (!items.length) {
    itemsEl.innerHTML = "<p>Your cart is empty. <a href='products.html'>Shop now</a></p>";
    return;
  }

  itemsEl.innerHTML = items
    .map((item) => {
      const p = item.product_detail || {};
      return `
        <div class="order-item">
          <div class="order-item-image">
            <img src="${p.display_image || ""}" alt="${p.name || ""}"
                 onerror="this.style.display='none'">
          </div>
          <div class="order-item-details">
            <h3>${p.name || "Product"}</h3>
            <p>Size: ${(p.size || "—").toUpperCase()}</p>
            <p>Qty: ${item.quantity}</p>
          </div>
          <div class="order-item-price">${fmt(item.subtotal || 0)}</div>
        </div>`;
    })
    .join("");

  const shipping = 150;
  const sub = parseFloat(cart.total) || 0;
  if (subtotalEl) subtotalEl.textContent = fmt(sub);
  if (shippingEl) shippingEl.textContent = `NRs ${shipping}`;
  if (totalEl) totalEl.textContent = fmt(sub + shipping);
}

// ---------------------------------------------------------------------------
// PAGE: login.html
// ---------------------------------------------------------------------------
function initLoginPage() {
  // If already logged in, send to the right place immediately
  if (Auth.isLoggedIn()) {
    window.location.replace(Auth.isAdmin() ? "admin-dashboard.html" : "index.html");
    return;
  }

  const form = document.getElementById("login-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFormError(form);

    const email = form.querySelector("#email")?.value.trim();
    const password = form.querySelector("#password")?.value;
    const btn = form.querySelector('[type="submit"]');

    btn.textContent = "Signing in…";
    btn.disabled = true;

    try {
      const data = await AuthAPI.login(email, password);

      // AuthAPI.login already called Auth.save() so user is stored.
      // Read it back to determine the redirect target.
      const user = Auth.getUser();
      const isAdmin = !!(user && (user.is_staff || user.is_superuser));

      showToast(isAdmin ? "Welcome, Admin!" : "Welcome back!");

      const next = new URLSearchParams(window.location.search).get("next");
      const redirect = isAdmin
        ? "admin-dashboard.html"
        : (next || "index.html");

      setTimeout(() => (window.location.replace(redirect)), 800);
    } catch (err) {
      btn.textContent = "Sign In";
      btn.disabled = false;
      showFormError(
        form,
        err?.detail || extractError(err) || "Invalid email or password."
      );
    }
  });
}

// ---------------------------------------------------------------------------
// PAGE: signup.html
// ---------------------------------------------------------------------------
function initSignupPage() {
  if (Auth.isLoggedIn()) {
    window.location.href = "index.html";
    return;
  }

  const form = document.getElementById("signup-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFormError(form);

    const fullName = form.querySelector("#name")?.value.trim();
    const email = form.querySelector("#email")?.value.trim();
    const password = form.querySelector("#password")?.value;
    const confirmPassword = form.querySelector("#confirm-password")?.value;
    const btn = form.querySelector('[type="submit"]');

    if (password !== confirmPassword) {
      showFormError(form, "Passwords do not match.");
      return;
    }

    btn.textContent = "Creating account…";
    btn.disabled = true;

    try {
      await AuthAPI.register(fullName, email, password, confirmPassword);
      showToast("Account created! Welcome to Sastosaman.");
      setTimeout(() => (window.location.href = "index.html"), 1000);
    } catch (err) {
      btn.textContent = "Create Account";
      btn.disabled = false;
      showFormError(form, extractError(err));
    }
  });
}

// ---------------------------------------------------------------------------
// Logout link/button handler (works site-wide, including dynamic dropdown)
// ---------------------------------------------------------------------------
function setupLogout() {
  // Static buttons (data-action="logout" already in HTML)
  document.querySelectorAll("[data-action='logout']").forEach((el) => {
    el.addEventListener("click", async (e) => {
      e.preventDefault();
      await AuthAPI.logout();
      showToast("Logged out successfully.");
      setTimeout(() => (window.location.href = "index.html"), 800);
    });
  });

  // Delegated handler for dynamically injected dropdown logout button
  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-action='logout']");
    if (!btn) return;
    e.preventDefault();
    await AuthAPI.logout();
    showToast("Logged out successfully.");
    setTimeout(() => (window.location.href = "index.html"), 800);
  });
}

// ---------------------------------------------------------------------------
// Bootstrap — detect current page and call the right init function
// ---------------------------------------------------------------------------
document.addEventListener("DOMContentLoaded", async () => {
  // Always run on every page
  setupHeaderSearch();
  setupMobileMenu();
  setupLogout();
  updateAuthNav();
  await refreshCartCount();

  // Add delegated add-to-cart listener
  document.addEventListener("click", handleAddToCart);

  const path = window.location.pathname;

  if (path.includes("index.html") || path === "/" || path.endsWith("/")) {
    initIndexPage();
  } else if (path.includes("products.html")) {
    initProductsPage();
  } else if (path.includes("product-detail.html")) {
    initProductDetailPage();
  } else if (path.includes("cart.html")) {
    initCartPage();
  } else if (path.includes("checkout.html")) {
    initCheckoutPage();
  } else if (path.includes("login.html")) {
    initLoginPage();
  } else if (path.includes("signup.html")) {
    initSignupPage();
  }
});
