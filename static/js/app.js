// === Utility: Fetch JSON with CSRF ===
async function fetchJSON(url, options = {}) {
  const tokenElement = document.querySelector('meta[name="csrf-token"]');
  const token = tokenElement ? tokenElement.getAttribute('content') : '';
  const headers = Object.assign(
    { 'Content-Type': 'application/json', 'X-CSRFToken': token },
    options.headers || {}
  );

  const res = await fetch(url, { credentials: 'same-origin', ...options, headers });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Fetch failed: ${res.status} ${text}`);
  }
  return res.json();
}

// === Toast Popup Utility ===
function showToast(message) {
  const container = document.getElementById('toast-container');
  if (!container) {
    console.error('⚠️ Missing <div id="toast-container"></div> in HTML!');
    return;
  }
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = message;
  container.appendChild(toast);
  // Remove after 6 seconds
  setTimeout(() => toast.remove(), 6000);
}

// === Load Wishlist Items ===
async function loadWishlist() {
  const list = document.getElementById('wishlist');
  if (!list) return;
  list.innerHTML = 'Loading...';
  try {
    const data = await fetchJSON('/api/wishlist/');
    list.innerHTML = '';
    if (data.length === 0) {
      list.innerHTML = '<em>No items yet.</em>';
      return;
    }

    data.forEach(row => {
      const div = document.createElement('div');
      div.className = 'item';
      div.innerHTML = `
        <div class="item-content">
          <strong>${row.name}</strong><br/>
          ₹${row.price} ${row.link ? ` · <a href="${row.link}" target="_blank">link</a>` : ''}
        </div>
        <div class="item-actions">
          <span>${row.user_email}</span>
          <button class="delete-btn" data-name="${row.name}" data-email="${row.user_email}">🗑️</button>
        </div>
      `;
      list.appendChild(div);
    });

    // Attach delete button handlers
    document.querySelectorAll('.delete-btn').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        const productName = e.target.getAttribute('data-name');
        const email = e.target.getAttribute('data-email');
        if (confirm(`Delete ${productName} from wishlist?`)) {
          await deleteWishlistItem(productName, email);
        }
      });
    });
  } catch (err) {
    console.error('Failed to load wishlist:', err);
    list.innerHTML = '❌ Failed to load wishlist.';
  }
}


// === Add to Wishlist ===
const addForm = document.getElementById('add-form');
if (addForm) {
  addForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
      name: document.getElementById('name').value.trim(),
      price: document.getElementById('price').value,
      link: document.getElementById('link').value.trim(),
      email: document.getElementById('email').value.trim(),
    };
    console.log("Sending payload:", payload);

    try {
      await fetchJSON('/api/wishlist/add/', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
      e.target.reset();
      await loadWishlist();
      showToast('✅ Product added to wishlist!');
    } catch (err) {
      console.error(err);
      showToast('❌ Failed to add item.');
    }
  });
}

// === Update Product Price (for simulation) ===
const priceForm = document.getElementById('price-form');
if (priceForm) {
  priceForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('upd-name').value.trim();
    const newPrice = parseFloat(document.getElementById('upd-price').value);

    try {
      // 🔹 Step 1: Fetch current price first
      const wishlist = await fetchJSON('/api/wishlist/');
      const product = wishlist.find(item => item.name.toLowerCase() === name.toLowerCase());

      if (!product) {
        showToast('⚠️ Product not found in wishlist.');
        return;
      }

      const currentPrice = parseFloat(product.price);

      // 🔹 Step 2: Update price in backend
      await fetchJSON('/api/product/update_price/', {
        method: 'POST',
        body: JSON.stringify({ name, price: newPrice })
      });

      // 🔹 Step 3: Show appropriate alert
      if (newPrice < currentPrice) {
        showToast(`💰 Price dropped for ${name}! ₹${currentPrice} → ₹${newPrice}`);
      } else if (newPrice > currentPrice) {
        showToast(`📈 Price increased for ${name}. ₹${currentPrice} → ₹${newPrice}`);
      } else {
        showToast(`ℹ️ Price unchanged for ${name}.`);
      }

      // 🔹 Step 4: Refresh list and clear form
      e.target.reset();
      await loadWishlist();

    } catch (err) {
      console.error(err);
      showToast('❌ Failed to update price.');
    }
  });
}


// === Load Notifications List (for static section) ===
async function loadNotifications() {
  const container = document.getElementById('notifications');
  if (!container) return;

  container.innerHTML = 'Loading...';
  try {
    const data = await fetchJSON('/api/notifications/');
    container.innerHTML = '';

    if (data.length === 0) {
      container.innerHTML = '<em>No notifications yet.</em>';
      return;
    }

    data.forEach(n => {
      const div = document.createElement('div');
      div.className = 'item';
      div.innerHTML = `
        <div>
          <strong>${n.product}</strong><br/>
          ${n.message}<br/>
          <small>${n.created_at}</small>
        </div>
      `;
      container.appendChild(div);
    });
  } catch (err) {
    console.error('Error loading notifications:', err);
    container.innerHTML = '<em>Failed to load notifications.</em>';
  }
}

// === Poll Unread Notifications for Toasts ===
async function pollToasts() {
  try {
    const data = await fetchJSON('/api/notifications/consume/', {
      method: 'POST',
      body: JSON.stringify({})
    });
    if (data.length > 0) {
      data.forEach(n => {
        showToast(`🔔 ${n.product}: ${n.message}`);
      });
    }
  } catch (e) {
    console.error('Toast poll failed:', e);
  }
}



// === Initialize on page load ===
loadWishlist();

async function deleteWishlistItem(name, email) {
  try {
    const url = `/api/wishlist/delete/${encodeURIComponent(name)}/?email=${encodeURIComponent(email)}`;
    await fetchJSON(url, { method: 'DELETE' });
    showToast(`🗑️ Removed ${name} from wishlist.`);
    await loadWishlist(); // refresh the list
  } catch (err) {
    console.error('Delete failed:', err);
    showToast('❌ Failed to delete item.');
  }
}

loadNotifications();
pollToasts();
setInterval(pollToasts, 15000); // every 15 seconds
