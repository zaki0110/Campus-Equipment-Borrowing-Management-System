const state = {
  user: null,
  categories: [],
  equipment: [],
  borrowings: [],
  users: [],
  stats: {},
  page: 'dashboard',
};

const $ = id => document.getElementById(id);
const isAdmin = () => Boolean(state.user && state.user.role === 'admin');
const esc = value => String(value ?? '').replace(
  /[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])
);
const icon = (name, size = '') => `<span class="icon i-${name}${size ? ' icon--' + size : ''}"></span>`;
const statusText = status => `<span class="status"><span class="dot dot--${String(status).toLowerCase()}"></span>${esc(status)}</span>`;
const initials = name => String(name || '?').split(' ')
  .map(part => part[0]).filter(Boolean).slice(0, 2).join('').toUpperCase() || '?';
const categoryName = id => state.categories.find(c => c.category_id === id)?.name || 'Uncategorized';
const userName = id => state.users.find(u => u.user_id === id)?.name
  || (id === state.user?.user_id ? state.user.name : 'Unknown');
const equipmentName = id => state.equipment.find(e => e.equipment_id === id)?.name || 'Deleted equipment';
const available = item => Number(item?.available_quantity || 0);
const borrowable = item => item && item.status !== 'Unavailable' && available(item) > 0;

function today(offset = 0) {
  const date = new Date();
  date.setDate(date.getDate() + offset);
  return date.toISOString().slice(0, 10);
}

function toast(message) {
  const el = $('toast');
  el.textContent = String(message).replace(/\.+$/, '');
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 2800);
}

function applyIdentity() {
  const roleText = isAdmin() ? 'Administrator account' : 'Student account';
  $('role-label').textContent = roleText;
  $('sidebar-name').textContent = state.user.name;
  $('sidebar-role').textContent = roleText;
  $('sidebar-avatar').textContent = initials(state.user.name);
  $('header-action').innerHTML = `${icon('plus')} ${isAdmin() ? 'Add equipment' : 'Borrow equipment'}`;
  $('header-action').onclick = isAdmin() ? () => openEquipmentModal() : () => openBorrowModal();
  document.querySelectorAll('.admin-only').forEach(el => {
    el.style.display = isAdmin() ? '' : 'none';
  });
}

function populateFilters() {
  const select = $('equipment-category');
  const current = select.value;
  select.innerHTML = '<option value="">All categories</option>' + state.categories
    .map(c => `<option value="${esc(c.category_id)}">${esc(c.name)}</option>`).join('');
  select.value = current;
}

async function loadAll() {
  const requests = [
    Api.get('/api/categories'),
    Api.get('/api/equipment'),
    Api.get('/api/borrowings'),
    Api.get('/api/dashboard/stats'),
  ];
  if (isAdmin()) requests.push(Api.get('/api/users'));

  const [categories, equipment, borrowings, stats, users] = await Promise.all(requests);
  state.categories = categories.categories || [];
  state.equipment = equipment.equipment || [];
  state.borrowings = borrowings.borrowings || [];
  state.stats = stats.stats || {};
  state.users = users ? users.users || [] : [];
  populateFilters();
}

async function refresh() {
  await loadAll();
  renderAll();
}

function navigate(page) {
  state.page = page;
  document.querySelectorAll('.section').forEach(section => section.classList.remove('active'));
  $('page-' + page).classList.add('active');
  document.querySelectorAll('.nav-btn[data-page]').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.page === page);
  });
  $('page-title').textContent = {
    dashboard: 'Dashboard', equipment: 'Equipment', borrowings: 'Borrowings',
    categories: 'Categories', users: 'Users',
  }[page];
  renderAll();
}

function renderStats() {
  const stats = state.stats;
  $('stat-total').textContent = stats.total_equipment ?? 0;
  $('stat-available').textContent = stats.available_units ?? 0;
  $('stat-active').textContent = isAdmin()
    ? stats.active_borrowings ?? 0 : stats.my_active_borrowings ?? 0;
  $('stat-pending').textContent = isAdmin()
    ? stats.pending_requests ?? 0 : stats.my_pending_requests ?? 0;
}

function equipmentCard(item) {
  const qty = available(item);
  const disabled = borrowable(item) ? '' : 'disabled';
  const state = item.status === 'Unavailable' ? 'unavailable' : qty > 0 ? 'available' : 'borrowed';
  const action = isAdmin()
    ? `<a class="btn btn-light" href="equipment-detail.html?id=${encodeURIComponent(item.equipment_id)}">${icon('eye', 16)} Details</a> <button class="btn btn-light" onclick="openEquipmentModal('${esc(item.equipment_id)}')">${icon('pencil', 16)} Edit</button>`
    : `<button class="btn btn-primary" onclick="openBorrowModal('${esc(item.equipment_id)}')" ${disabled}>${icon('plus', 16)} Borrow</button>`;
  return `<article class="equipment-card"><div class="tag"><span class="tag-code">${esc(item.equipment_id)} · ${esc(categoryName(item.category_id))}</span><span class="tag-name">${esc(item.name)}</span><span class="tag-stock">${qty} of ${esc(item.quantity)} free</span></div><div class="card-foot"><span class="status"><span class="dot dot--${state}"></span>${esc(item.status)}</span>${action}</div></article>`;
}

function renderEquipment() {
  const query = ($('equipment-search')?.value || '').toLowerCase();
  const categoryId = $('equipment-category')?.value || '';
  const list = state.equipment.filter(item => {
    const matchesText = !query || item.name.toLowerCase().includes(query)
      || String(item.description || '').toLowerCase().includes(query);
    return matchesText && (!categoryId || item.category_id === categoryId);
  });
  $('equipment-list').innerHTML = list.length
    ? list.map(equipmentCard).join('')
    : '<div class="empty">No equipment found.</div>';
}

function renderBorrowings() {
  const status = $('borrowing-filter')?.value || '';
  const rows = state.borrowings.filter(b => !status || b.status === status);
  $('borrowing-heading').textContent = isAdmin() ? 'All borrowing requests' : 'My borrowings';
  $('borrowing-list').innerHTML = rows.length ? rows.map(b => {
    let actions = `<button class="btn btn-light" onclick="viewBorrowing('${esc(b.borrowing_id)}')">${icon('eye', 16)} View</button>`;
    if (isAdmin() && b.status === 'Pending') {
      actions += ` <button class="btn btn-success" onclick="updateBorrowing('${esc(b.borrowing_id)}','approve')">${icon('check', 16)} Approve</button> <button class="btn btn-danger" onclick="updateBorrowing('${esc(b.borrowing_id)}','reject')">${icon('x', 16)} Reject</button>`;
    } else if (isAdmin() && b.status === 'Approved') {
      actions += ` <button class="btn btn-light" onclick="updateBorrowing('${esc(b.borrowing_id)}','borrow')">${icon('box', 16)} Hand over</button>`;
    } else if (isAdmin() && b.status === 'Borrowed') {
      actions += ` <button class="btn btn-success" onclick="updateBorrowing('${esc(b.borrowing_id)}','return')">${icon('check', 16)} Record return</button>`;
    } else if (!isAdmin() && b.status === 'Pending') {
      actions += ` <button class="btn btn-danger" onclick="deleteBorrowing('${esc(b.borrowing_id)}')">${icon('trash', 16)} Cancel</button>`;
    }
    return `<tr><td class="mono">${esc(b.borrowing_id)}</td><td>${esc(userName(b.user_id))}</td><td>${esc(equipmentName(b.equipment_id))}</td><td class="mono">${esc(b.quantity)}</td><td class="mono">${esc(b.return_date)}</td><td>${statusText(b.status)}</td><td>${actions}</td></tr>`;
  }).join('') : '<tr><td colspan="7" class="empty">No borrowing records yet.</td></tr>';
}

function renderCategories() {
  $('category-list').innerHTML = state.categories.map(c =>
    `<tr><td class="mono">${esc(c.category_id)}</td><td>${esc(c.name)}</td><td>${esc(c.description)}</td><td><button class="btn btn-light" onclick="openCategoryModal('${esc(c.category_id)}')">${icon('pencil', 16)} Edit</button> <button class="btn btn-danger" onclick="deleteCategory('${esc(c.category_id)}')">${icon('trash', 16)} Delete</button></td></tr>`
  ).join('') || '<tr><td colspan="4" class="empty">No categories.</td></tr>';
}

function renderUsers() {
  if (!isAdmin()) return;
  const query = ($('user-search')?.value || '').toLowerCase();
  const users = state.users.filter(u => !query || u.name.toLowerCase().includes(query)
    || u.email.toLowerCase().includes(query));
  $('user-list').innerHTML = users.map(u =>
    `<tr><td><div class="person"><span class="avatar">${initials(u.name)}</span>${esc(u.name)}</div></td><td>${esc(u.email)}</td><td>${u.role === 'admin' ? 'Administrator' : 'Student'}</td><td><button class="btn btn-light" onclick="openUserModal('${esc(u.user_id)}')">${icon('pencil', 16)} Edit</button> <button class="btn btn-danger" onclick="deleteUser('${esc(u.user_id)}')">${icon('trash', 16)} Delete</button></td></tr>`
  ).join('') || '<tr><td colspan="4" class="empty">No users found.</td></tr>';
}

function renderDashboard() {
  const items = state.equipment.filter(borrowable).slice(0, 4);
  $('dashboard-equipment').innerHTML = items.length
    ? items.map(equipmentCard).join('')
    : '<div class="empty">No equipment available right now.</div>';

  const recent = state.borrowings.slice(-4).reverse();
  $('dashboard-borrowings').innerHTML = recent.map(b =>
    `<tr><td><div class="person"><span class="avatar">${initials(userName(b.user_id))}</span>${esc(userName(b.user_id))}</div></td><td>${esc(equipmentName(b.equipment_id))}</td><td class="mono">${esc(b.borrow_date)}</td><td>${statusText(b.status)}</td></tr>`
  ).join('') || '<tr><td colspan="4" class="empty">No borrowing requests yet.</td></tr>';

  $('activity-list').innerHTML = recent.map(b =>
    `<div class="activity"><div class="activity-icon">${icon(b.status === 'Returned' ? 'check' : 'swap', 16)}</div><div><strong>${esc(equipmentName(b.equipment_id))} · ${esc(b.status)}</strong><small class="mono">${esc(b.borrowing_id)} · due ${esc(b.return_date)}</small></div></div>`
  ).join('') || '<div class="empty">No recent activity.</div>';
}

function renderAll() {
  renderStats();
  renderDashboard();
  renderEquipment();
  renderBorrowings();
  renderCategories();
  renderUsers();
}

function openModal(title, html, onSubmit, submitLabel = 'Submit') {
  $('modal-title').textContent = title;
  $('modal-content').innerHTML = html;
  const submit = $('modal-submit');
  submit.textContent = onSubmit ? submitLabel : 'Close';
  submit.onclick = onSubmit || closeModal;
  $('modal-backdrop').classList.add('show');
}

function closeModal() {
  $('modal-backdrop').classList.remove('show');
}

async function runAction(action, successMessage) {
  try {
    await action();
    closeModal();
    toast(successMessage);
    await refresh();
  } catch (error) {
    toast(error.message);
  }
}

function openBorrowModal(equipmentId) {
  const options = state.equipment.filter(borrowable).map(item =>
    `<option value="${esc(item.equipment_id)}" ${item.equipment_id === equipmentId ? 'selected' : ''}>${esc(item.name)} (${available(item)} available)</option>`
  ).join('');
  if (!options) {
    toast('No equipment is currently available.');
    return;
  }
  const selected = state.equipment.find(e => e.equipment_id === equipmentId && borrowable(e));
  const item = selected || state.equipment.find(borrowable);
  openModal('Create borrowing request', `
    <div class="field"><label>Equipment</label><select id="f-equipment">${options}</select></div>
    <div class="field"><label>Quantity</label><input id="f-quantity" type="number" min="1" value="1" max="${available(item)}"></div>
    <div class="field"><label>Borrow date</label><input id="f-borrow" type="date" value="${today()}"></div>
    <div class="field"><label>Expected return date</label><input id="f-return" type="date" value="${today(3)}"></div>
    <div class="field"><label>Purpose</label><textarea id="f-purpose" placeholder="Why do you need this equipment?"></textarea></div>
  `, async () => {
    const id = $('f-equipment').value;
    const chosen = state.equipment.find(e => e.equipment_id === id);
    const quantity = Number($('f-quantity').value);
    const borrowDate = $('f-borrow').value;
    const returnDate = $('f-return').value;
    const purpose = $('f-purpose').value.trim();
    if (!chosen || !Number.isInteger(quantity) || quantity < 1 || quantity > available(chosen)
      || !borrowDate || !returnDate || returnDate < borrowDate || !purpose) {
      toast('Please check the form, dates and available quantity.');
      return;
    }
    await runAction(
      () => Api.post('/api/borrowings', {
        equipment_id: id, quantity, borrow_date: borrowDate, return_date: returnDate, purpose,
      }),
      'Borrowing request submitted.'
    );
  }, 'Submit request');
}

function openEquipmentModal(id) {
  const item = id ? state.equipment.find(e => e.equipment_id === id) : null;
  const categories = state.categories.map(c =>
    `<option value="${esc(c.category_id)}" ${item?.category_id === c.category_id ? 'selected' : ''}>${esc(c.name)}</option>`
  ).join('');
  const conditions = ['New', 'Good', 'Fair', 'Poor'].map(c =>
    `<option ${item?.condition === c ? 'selected' : ''}>${c}</option>`).join('');
  const statuses = ['Available', 'Unavailable'].map(s =>
    `<option ${item?.status === s || (!item && s === 'Available') ? 'selected' : ''}>${s}</option>`).join('');
  openModal(item ? 'Edit equipment' : 'Add equipment', `
    <div class="field"><label>Equipment name</label><input id="f-name" value="${esc(item?.name || '')}" placeholder="e.g. Epson Projector"></div>
    <div class="field"><label>Category</label><select id="f-category">${categories}</select></div>
    <div class="field"><label>Description</label><textarea id="f-description">${esc(item?.description || '')}</textarea></div>
    <div class="field"><label>Condition</label><select id="f-condition">${conditions}</select></div>
    <div class="field"><label>Status</label><select id="f-status">${statuses}</select></div>
    <div class="field"><label>Total quantity</label><input id="f-total" type="number" min="0" value="${item?.quantity ?? 1}"></div>
    <div class="field"><label>Available quantity</label><input id="f-available" type="number" min="0" value="${item?.available_quantity ?? 1}"></div>
    <div class="field"><label>Image path</label><input id="f-image" value="${esc(item?.image || '')}" placeholder="assets/images/equipment.png"></div>
  `, async () => {
    const name = $('f-name').value.trim();
    const quantity = Number($('f-total').value);
    const availableQuantity = Number($('f-available').value);
    if (!name || !Number.isInteger(quantity) || !Number.isInteger(availableQuantity)
      || quantity < 0 || availableQuantity < 0 || availableQuantity > quantity) {
      toast('Enter a valid name and quantity.');
      return;
    }
    const payload = {
      name,
      category_id: $('f-category').value,
      description: $('f-description').value.trim(),
      condition: $('f-condition').value,
      status: $('f-status').value,
      quantity,
      available_quantity: availableQuantity,
      image: $('f-image').value.trim() || item?.image || '',
    };
    await runAction(
      () => item
        ? Api.put('/api/equipment/' + encodeURIComponent(item.equipment_id), payload)
        : Api.post('/api/equipment', payload),
      item ? 'Equipment updated.' : 'Equipment added.'
    );
  });
}

function openCategoryModal(id) {
  const item = id ? state.categories.find(c => c.category_id === id) : null;
  openModal(item ? 'Edit category' : 'Add category', `
    <div class="field"><label>Category name</label><input id="f-name" value="${esc(item?.name || '')}"></div>
    <div class="field"><label>Description</label><textarea id="f-description">${esc(item?.description || '')}</textarea></div>
  `, async () => {
    const name = $('f-name').value.trim();
    if (name.length < 2) {
      toast('Category name must be at least 2 characters.');
      return;
    }
    const payload = { name, description: $('f-description').value.trim() };
    await runAction(
      () => item
        ? Api.put('/api/categories/' + encodeURIComponent(item.category_id), payload)
        : Api.post('/api/categories', payload),
      item ? 'Category updated.' : 'Category added.'
    );
  });
}

function openUserModal(id) {
  const item = id ? state.users.find(u => u.user_id === id) : null;
  openModal(item ? 'Edit user' : 'Add user', `
    <div class="field"><label>Full name</label><input id="f-name" value="${esc(item?.name || '')}"></div>
    <div class="field"><label>Email</label><input id="f-email" type="email" value="${esc(item?.email || '')}"></div>
    <div class="field"><label>Role</label><select id="f-role"><option value="student" ${item?.role === 'student' || !item ? 'selected' : ''}>Student</option><option value="admin" ${item?.role === 'admin' ? 'selected' : ''}>Administrator</option></select></div>
    <div class="field"><label>Password ${item ? '(leave blank to keep)' : ''}</label><input id="f-password" type="password" placeholder="${item ? 'Unchanged' : 'At least 8 characters'}"></div>
  `, async () => {
    const name = $('f-name').value.trim();
    const email = $('f-email').value.trim();
    const password = $('f-password').value;
    if (name.length < 2 || !email.includes('@') || (!item && password.length < 8)) {
      toast('Enter a valid name, email and password.');
      return;
    }
    const payload = { name, email, role: $('f-role').value };
    if (password) payload.password = password;
    await runAction(
      () => item
        ? Api.put('/api/users/' + encodeURIComponent(item.user_id), payload)
        : Api.post('/api/users', payload),
      item ? 'User updated.' : 'User created.'
    );
  });
}

function viewBorrowing(id) {
  const b = state.borrowings.find(record => record.borrowing_id === id);
  if (!b) return;
  const rejected = b.status === 'Rejected';
  const sequence = rejected ? ['Requested', 'Rejected'] : ['Requested', 'Approved', 'Handed over', 'Returned'];
  const positions = ['Pending', 'Approved', 'Borrowed', 'Returned'];
  const current = rejected ? 1 : positions.indexOf(b.status);
  const steps = sequence.map((label, index) =>
    `<div class="step ${index < current ? 'is-done' : index === current ? 'is-current' : ''}">${label}</div>`
  ).join('');

  openModal(`Request ${esc(b.borrowing_id)}`, `
    <div class="steps">${steps}</div>
    <div class="field"><label>Student</label><div>${esc(userName(b.user_id))}</div></div>
    <div class="field"><label>Equipment</label><div>${esc(equipmentName(b.equipment_id))}</div></div>
    <div class="field"><label>Quantity</label><div class="mono">${esc(b.quantity)}</div></div>
    <div class="field"><label>Borrow date</label><div class="mono">${esc(b.borrow_date)}</div></div>
    <div class="field"><label>Return date</label><div class="mono">${esc(b.return_date)}</div></div>
    <div class="field"><label>Actual return date</label><div class="mono">${esc(b.actual_return_date || '—')}</div></div>
    <div class="field"><label>Purpose</label><div>${esc(b.purpose || '—')}</div></div>
    <div class="field"><label>Status</label><div>${statusText(b.status)}</div></div>
  `, null, 'Close');
}

async function updateBorrowing(id, action) {
  try {
    const data = await Api.put(`/api/borrowings/${encodeURIComponent(id)}/${action}`, {});
    toast(data.message || `Request #${id} updated.`);
    await refresh();
  } catch (error) {
    toast(error.message);
  }
}

async function deleteBorrowing(id) {
  if (!confirm(`Cancel request #${id}?`)) return;
  try {
    await Api.delete('/api/borrowings/' + encodeURIComponent(id));
    toast('Request cancelled.');
    await refresh();
  } catch (error) {
    toast(error.message);
  }
}

async function deleteCategory(id) {
  if (!confirm('Delete this category?')) return;
  try {
    await Api.delete('/api/categories/' + encodeURIComponent(id));
    toast('Category deleted.');
    await refresh();
  } catch (error) {
    toast(error.message);
  }
}

async function deleteUser(id) {
  if (!confirm('Delete this user?')) return;
  try {
    await Api.delete('/api/users/' + encodeURIComponent(id));
    toast('User deleted.');
    await refresh();
  } catch (error) {
    toast(error.message);
  }
}

async function init() {
  const user = await Auth.requireAuth();
  if (!user) return;
  state.user = user;
  applyIdentity();

  $('navigation').addEventListener('click', event => {
    const button = event.target.closest('[data-page]');
    if (button) navigate(button.dataset.page);
  });
  $('sign-out').addEventListener('click', () => Auth.logout());
  $('modal-backdrop').addEventListener('click', event => {
    if (event.target === $('modal-backdrop')) closeModal();
  });

  try {
    await loadAll();
  } catch (error) {
    toast(error.message);
  }
  renderAll();

  const requested = new URLSearchParams(window.location.search).get('borrow');
  if (requested) {
    window.history.replaceState({}, '', window.location.pathname);
    openBorrowModal(requested);
  }
}

init();
