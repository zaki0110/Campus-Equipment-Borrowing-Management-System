const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(
  /[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])
);
const icon = (name, size = '') => `<span class="icon i-${name}${size ? ' icon--' + size : ''}"></span>`;
const statusText = status => `<span class="status"><span class="dot dot--${String(status).toLowerCase()}"></span>${esc(status)}</span>`;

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
  const b = data.borrowings.find(record => record.borrowing_id === id);
  if (!b) return;

  const rejected = b.status === 'Rejected';
  const sequence = rejected ? ['Requested', 'Rejected'] : ['Requested', 'Approved', 'Handed over', 'Returned'];
  const positions = ['Pending', 'Approved', 'Borrowed', 'Returned'];
  const current = rejected ? 1 : positions.indexOf(b.status);
  const steps = sequence.map((label, index) =>
    `<div class="step ${index < current ? 'is-done' : index === current ? 'is-current' : ''}">${label}</div>`
  ).join('');

  $('modal-content').innerHTML = `
    <div class="steps">${steps}</div>
    <div class="field"><label>Student</label><div>${esc(userName(b.user_id))}</div></div>
    <div class="field"><label>Equipment</label><div>${esc(equipmentName(b.equipment_id))}</div></div>
    <div class="field"><label>Quantity</label><div class="mono">${esc(b.quantity)}</div></div>
    <div class="field"><label>Borrow date</label><div class="mono">${esc(b.borrow_date)}</div></div>
    <div class="field"><label>Return date</label><div class="mono">${esc(b.return_date)}</div></div>
    <div class="field"><label>Actual return date</label><div class="mono">${esc(b.actual_return_date || '—')}</div></div>
    <div class="field"><label>Purpose</label><div>${esc(b.purpose || '—')}</div></div>
    <div class="field"><label>Status</label><div>${statusText(b.status)}</div></div>
  `;
  $('modal-backdrop').classList.add('show');
}

function render() {
  const status = $('status-filter').value;
  const rows = data.borrowings.filter(b => !status || b.status === status);
  $('history-list').innerHTML = rows.map(b =>
    `<tr><td class="mono">${esc(b.borrowing_id)}</td><td>${esc(userName(b.user_id))}</td><td>${esc(equipmentName(b.equipment_id))}</td><td class="mono">${esc(b.borrow_date)}</td><td class="mono">${esc(b.return_date)}</td><td class="mono">${esc(b.quantity)}</td><td>${statusText(b.status)}</td><td><button class="btn btn-light" onclick="viewDetails('${esc(b.borrowing_id)}')">${icon('eye', 16)} View</button></td></tr>`
  ).join('') || '<tr><td colspan="8" class="empty">No borrowing records found</td></tr>';
}

async function init() {
  const user = await Auth.requireAuth();
  if (!user) return;
  data.user = user;
  const isAdmin = user.role === 'admin';
  $('heading').textContent = isAdmin ? 'All borrowing requests' : 'My borrowing records';
  $('subtitle').textContent = isAdmin ? 'Requests submitted across campus' : 'Requests you have submitted';

  try {
    const requests = [Api.get('/api/borrowings'), Api.get('/api/equipment')];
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
