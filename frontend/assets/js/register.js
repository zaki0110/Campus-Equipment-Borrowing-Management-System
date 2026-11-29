const LOGIN_URL = 'login.html';
const $ = id => document.getElementById(id);

function registerUser({ name, email, password }) {
  return Api.post('/api/auth/register', { name, email, password });
}

function setError(field, message) {
  $('field-' + field).classList.toggle('invalid', !!message);
  $('err-' + field).textContent = message || '';
}

function showAlert(message, type) {
  const el = $('alert');
  el.textContent = message || '';
  el.classList.toggle('show', !!message);
  el.classList.toggle('success', type === 'success');
}

function scorePassword(pw) {
  if (!pw) return 0;
  let s = 0;
  if (pw.length >= 8) s++;
  if (/[a-z]/.test(pw) && /[A-Z]/.test(pw)) s++;
  if (/\d/.test(pw)) s++;
  if (/[^A-Za-z0-9]/.test(pw) || pw.length >= 12) s++;
  return Math.max(1, s);
}

document.querySelectorAll('.toggle-pw').forEach(btn => btn.addEventListener('click', () => {
  const input = $(btn.dataset.target), show = input.type === 'password';
  input.type = show ? 'text' : 'password';
  btn.textContent = show ? 'Hide' : 'Show';
  btn.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
}));

$('password').addEventListener('input', () => {
  const level = scorePassword($('password').value);
  $('strength').dataset.level = level;
  $('strength-label').textContent = level ? ['', 'Weak', 'Fair', 'Good', 'Strong'][level] : '';
});

['name', 'email', 'password', 'confirm'].forEach(f => $(f).addEventListener('input', () => {
  setError(f, '');
  showAlert('');
}));
$('terms').addEventListener('change', () => setError('terms', ''));

$('register-form').addEventListener('submit', async e => {
  e.preventDefault();
  showAlert('');
  const name = $('name').value.trim(), email = $('email').value.trim();
  const password = $('password').value, confirm = $('confirm').value;
  let ok = true;

  if (name.length < 2) { setError('name', 'Please enter your full name.'); ok = false; }
  if (!email) { setError('email', 'Email is required.'); ok = false; }
  else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { setError('email', 'Enter a valid email address.'); ok = false; }
  if (password.length < 8) { setError('password', 'Password must be at least 8 characters.'); ok = false; }
  else if (!/\d/.test(password) || !/[A-Za-z]/.test(password)) { setError('password', 'Use a mix of letters and numbers.'); ok = false; }
  if (!confirm) { setError('confirm', 'Please confirm your password.'); ok = false; }
  else if (confirm !== password) { setError('confirm', 'Passwords do not match.'); ok = false; }
  if (!$('terms').checked) { setError('terms', 'You must accept the rules to continue.'); ok = false; }
  if (!ok) return;

  const btn = $('submit');
  btn.disabled = true;
  btn.textContent = 'Creating account…';
  try {
    await registerUser({ name, email, password });
    showAlert('Account created! Redirecting to sign in…', 'success');
    btn.textContent = 'Account created';
    setTimeout(() => { window.location.href = LOGIN_URL; }, 1200);
  } catch (err) {
    showAlert(err.message);
    btn.disabled = false;
    btn.textContent = 'Create account';
  }
});
