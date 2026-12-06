const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(
  /[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])
);

function showError(message) {
  $('alert').textContent = message;
  $('alert').classList.add('show');
}

function visual(image) {
  const value = String(image || '📦');
  return /^(https?:|\/|assets\/)/.test(value)
    ? `<img src="${esc(value)}" alt="Equipment image">`
    : esc(value);
}

async function init() {
  const user = await Auth.requireAuth();
  if (!user) return;

  const id = new URLSearchParams(window.location.search).get('id');
  if (!id) {
    showError('No equipment was selected.');
    return;
  }

  try {
    const [equipmentData, categoryData] = await Promise.all([
      Api.get('/api/equipment/' + encodeURIComponent(id)),
      Api.get('/api/categories'),
    ]);
    const item = equipmentData.equipment;
    const category = (categoryData.categories || []).find(c => c.category_id === item.category_id);
    const available = Number(item.available_quantity || 0);
    const canBorrow = item.status !== 'Unavailable' && available > 0;
    const statusClass = String(item.status).toLowerCase();

    $('detail').innerHTML = `
      <div class="hero">
        <div class="visual">${visual(item.image)}</div>
        <div><h2>${esc(item.name)}</h2><div class="category">${esc(category?.name || 'Uncategorized')} · ${esc(item.category_id)}</div></div>
      </div>
      <div class="meta">
        <div><label>Availability</label><span class="badge ${statusClass}">${esc(item.status)}</span></div>
        <div><label>Available quantity</label><strong>${available} of ${esc(item.quantity)}</strong></div>
        <div><label>Condition</label><strong>${esc(item.condition || 'Good')}</strong></div>
      </div>
      <div class="description"><h3>Description</h3><p>${esc(item.description || 'No description provided.')}</p></div>
      <div class="actions">
        ${canBorrow
          ? `<a class="btn btn-primary" href="campus-equipment-frontend.html?borrow=${encodeURIComponent(item.equipment_id)}">Request to borrow</a>`
          : '<button class="btn btn-primary" disabled>Not available</button>'}
        <a class="btn btn-light" href="campus-equipment-frontend.html">Back to dashboard</a>
      </div>
    `;
  } catch (error) {
    showError(error.message);
  }
}

init();
