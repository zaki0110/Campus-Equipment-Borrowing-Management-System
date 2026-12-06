const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(
  /[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])
);
const icon = (name, size = '') => `<span class="icon i-${name}${size ? ' icon--' + size : ''}"></span>`;
const statusText = status => `<span class="status"><span class="dot dot--${String(status).toLowerCase()}"></span>${esc(status)}</span>`;

function showError(message) {
  $('alert').textContent = message;
  $('alert').classList.add('show');
}

async function init() {
  const user = await Auth.requireAuth();
  if (!user) return;

  const id = new URLSearchParams(window.location.search).get('id');
  if (!id) {
    showError('No equipment was selected');
    return;
  }

  try {
    const [equipmentData, categoryData] = await Promise.all([
      Api.get('/api/equipment/' + encodeURIComponent(id)),
      Api.get('/api/categories'),
    ]);
    const item = equipmentData.equipment;
    const category = (categoryData.categories || []).find(c => c.category_id === item.category_id);
    const qty = Number(item.available_quantity || 0);
    const canBorrow = item.status !== 'Unavailable' && qty > 0;
    const image = String(item.image || '');
    const picture = /^(https?:|\/|assets\/)/.test(image)
      ? `<img src="${esc(image)}" alt="${esc(item.name)}">`
      : '';

    $('detail').innerHTML = `
      <div class="hero">
        <div class="tag-lg">
          <span class="tag-code">${esc(item.equipment_id)} · ${esc(category?.name || 'Uncategorized')}</span>
          ${picture}
          <span class="tag-name">${esc(item.name)}</span>
          <span class="tag-stock">${qty} of ${esc(item.quantity)} free</span>
        </div>
        <div>
          <h2>${esc(item.name)}</h2>
          ${statusText(item.status)}
          <div class="meta">
            <div><label>Category</label><strong>${esc(category?.name || 'Uncategorized')}</strong></div>
            <div><label>Available</label><strong class="mono">${qty} / ${esc(item.quantity)}</strong></div>
            <div><label>Condition</label><strong>${esc(item.condition || 'Good')}</strong></div>
          </div>
          <div class="description"><h3>Description</h3><p>${esc(item.description || 'No description provided')}</p></div>
        </div>
      </div>
      <div class="actions">
        ${canBorrow
          ? `<a class="btn btn-primary" href="campus-equipment-frontend.html?borrow=${encodeURIComponent(item.equipment_id)}">${icon('plus', 16)} Request to borrow</a>`
          : '<button class="btn btn-primary" disabled>Not available</button>'}
        <a class="btn btn-light" href="campus-equipment-frontend.html">${icon('arrow-left', 16)} Back to dashboard</a>
      </div>
    `;
  } catch (error) {
    showError(error.message);
  }
}

init();
