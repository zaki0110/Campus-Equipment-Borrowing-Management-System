const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(
  /[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])
);
const badge = status => `<span class="badge ${String(status).toLowerCase()}">${esc(status)}</span>`;

const data = { user: null, borrowings: [], equipment: [], users: [] };
const equipmentName = id => data.equipment.find(e => e.equipment_id === id)?.name || 'Deleted equipment';
const userName = id => data.users.find(u => u.user_id === id)?.name
  || (id === data.user?.user_id ? data.user.name : 'Unknown');

function showError(message) {
  $('alert').textContent = message;
  $('alert').classList.add('show');
}

function closeModal() {
  $('modal-backdrop').classList.remove('show');
}

function viewDetails(id) {
  const record = data.borrowings.find(b => b.borrowing_id === id);
  if (!record) return;
  $('modal-content').innerHTML = `
    <div class="field"><label>Student</label><div>${esc(userName(record.user_id))}</div></div>
    <div class="field"><label>Equipment</label><div>${esc(equipmentName(record.equipment_id))}</div></div>
    <div class="field"><label>Quantity</label><div>${esc(record.quantity)}</div></div>
    <div class="field"><label>Borrow date</label><div>${esc(record.borrow_date)}</div></div>
    <div class="field"><label>Return date</label><div>${esc(record.return_date)}</div></div>
    <div class="field"><label>Actual return date</label><div>${esc(record.actual_return_date || '—')}</div></div>
    <div class="field"><label>Purpose</label><div>${esc(record.purpose || '—')}</div></div>
    <div class="field"><label>Status</label><div>${badge(record.status)}</div></div>
  `;
  $('modal-backdrop').classList.add('show');
}

function render() {
  const status = $('status-filter').value;
  const rows = data.borrowings.filter(b => !status || b.status === status);
  $('history-list').innerHTML = rows.map(b =>
    `<tr><td>#${esc(b.borrowing_id)}</td><td>${esc(userName(b.user_id))}</td><td>${esc(equipmentName(b.equipment_id))}</td><td>${esc(b.borrow_date)}</td><td>${esc(b.return_date)}</td><td>${esc(b.quantity)}</td><td>${badge(b.status)}</td><td><button class="btn btn-light" onclick="viewDetails('${esc(b.borrowing_id)}')">View</button></td></tr>`
  ).join('') || '<tr><td colspan="8" class="empty">No borrowing records found.</td></tr>';
}

async function init() {
  const user = await Auth.requireAuth();
  if (!user) return;
  data.user = user;
  const isAdmin = user.role === 'admin';
  $('heading').textContent = isAdmin ? 'All borrowing requests' : 'My borrowing records';
  $('subtitle').textContent = isAdmin ? 'Every request submitted by students' : 'Requests you have submitted';

  try {
    const requests = [
      Api.get('/api/borrowings'),
      Api.get('/api/equipment'),
    ];
    if (isAdmin) requests.push(Api.get('/api/users'));
    const [borrowings, equipment, users] = await Promise.all(requests);
    data.borrowings = borrowings.borrowings || [];
    data.equipment = equipment.equipment || [];
    data.users = users ? users.users || [] : [];
    render();
  } catch (error) {
    showError(error.message);
  }

  $('status-filter').addEventListener('change', render);
  $('modal-backdrop').addEventListener('click', event => {
    if (event.target === $('modal-backdrop')) closeModal();
  });
}

init();
