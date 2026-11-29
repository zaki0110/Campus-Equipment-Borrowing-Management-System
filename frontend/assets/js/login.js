const DASHBOARD_URL = Auth.dashboardUrl();
const $ = id => document.getElementById(id);

function setError(field, message) {
  $('field-' + field).classList.toggle('invalid', !!message);
  $('err-' + field).textContent = message || '';
}

function showAlert(message) {
  $('alert').textContent = message || '';
  $('alert').classList.toggle('show', !!message);
}

$('toggle-pw').addEventListener('click', () => {
  const input = $('password'), show = input.type === 'password';
  input.type = show ? 'text' : 'password';
  $('toggle-pw').textContent = show ? 'Hide' : 'Show';
  $('toggle-pw').setAttribute('aria-label', show ? 'Hide password' : 'Show password');
});

$('forgot').addEventListener('click', e => {
  e.preventDefault();
  showAlert('Password reset is not available yet. Please contact the campus administrator.');
});

['email', 'password'].forEach(f => $(f).addEventListener('input', () => {
  setError(f, '');
  showAlert('');
}));

$('login-form').addEventListener('submit', async e => {
  e.preventDefault();
  showAlert('');
  const email = $('email').value.trim(), password = $('password').value;
  let ok = true;
  if (!email) { setError('email', 'Email is required.'); ok = false; }
  else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { setError('email', 'Enter a valid email address.'); ok = false; }
  if (!password) { setError('password', 'Password is required.'); ok = false; }
  if (!ok) return;

  const btn = $('submit');
  btn.disabled = true;
  btn.textContent = 'Signing in…';
  try {
    await Api.post('/api/auth/login', {
      email,
      password,
      remember: $('remember').checked,
    });
    btn.textContent = 'Success! Redirecting…';
    setTimeout(() => { window.location.href = DASHBOARD_URL; }, 400);
  } catch (err) {
    showAlert(err.message);
    btn.disabled = false;
    btn.textContent = 'Sign in';
  }
});
