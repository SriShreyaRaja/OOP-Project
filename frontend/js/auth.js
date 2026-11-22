/* Shared sign-in and employee self-registration. The API is the source of truth. */
(function () {
  'use strict';

  document.querySelectorAll('[data-toggle-password]').forEach(button => {
    button.addEventListener('click', () => {
      const input = document.getElementById(button.dataset.togglePassword);
      const visible = input.type === 'password';
      input.type = visible ? 'text' : 'password';
      button.textContent = visible ? 'Hide' : 'Show';
      button.setAttribute('aria-label', (visible ? 'Hide' : 'Show') + ' password');
    });
  });

  function errorMessage(error) {
    if (Array.isArray(error.detail)) return 'Please check the information and try again.';
    return error.message || 'Something went wrong. Please try again.';
  }
  function showError(id, text) {
    const box = document.getElementById(id);
    box.textContent = text;
    box.hidden = false;
  }
  function rememberAndRedirect(data, mockRole) {
    sessionStorage.setItem('token', data.token);
    sessionStorage.setItem('role', mockRole || data.user.role);
    sessionStorage.setItem('userName', data.user.name || '');
    sessionStorage.setItem('userEmail', data.user.email || '');
    const role = mockRole || data.user.role;
    location.assign(role === 'EMPLOYEE' ? 'employee/home.html' : role === 'TECHNICIAN' || role === 'TEAM_LEAD' ? 'technician/queue.html' : 'admin/dashboard.html');
  }
  function submitState(button, busy, label) {
    button.disabled = busy;
    button.textContent = busy ? 'Just a moment...' : label;
  }
  if (typeof USE_MOCK !== 'undefined' && USE_MOCK && document.getElementById('mockRoleWrap')) {
    document.getElementById('mockRoleWrap').hidden = false;
  }
  const loginForm = document.getElementById('loginForm');
  if (loginForm) loginForm.addEventListener('submit', async event => {
    event.preventDefault();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    if (!email || !password) { showError('loginError', 'Enter your email and password.'); return; }
    const button = document.getElementById('loginSubmit');
    document.getElementById('loginError').hidden = true;
    submitState(button, true, 'Sign in');
    try {
      const data = await apiPost('/auth/login', { email, password }, 'mock/login.json');
      rememberAndRedirect(data, USE_MOCK ? document.getElementById('mockRole').value : null);
    } catch (error) { showError('loginError', errorMessage(error)); }
    finally { submitState(button, false, 'Sign in'); }
  });

  const signupForm = document.getElementById('signupForm');
  if (signupForm) signupForm.addEventListener('submit', async event => {
    event.preventDefault();
    const name = document.getElementById('fullName').value.trim();
    const emailField = document.getElementById('email');
    const email = emailField.value.trim();
    const password = document.getElementById('password').value;
    const confirm = document.getElementById('confirmPassword').value;
    if (name.length < 2) { showError('signupError', 'Please enter your name (at least 2 characters).'); return; }
    if (!emailField.checkValidity()) { showError('signupError', 'Please enter a valid email address.'); return; }
    if (password.length < 8 || !/[A-Za-z]/.test(password) || !/[0-9]/.test(password)) {
      showError('signupError', 'Use at least 8 characters, including a letter and a number.'); return;
    }
    if (password !== confirm) { showError('signupError', 'The passwords do not match.'); return; }
    const button = document.getElementById('signupSubmit');
    document.getElementById('signupError').hidden = true;
    submitState(button, true, 'Create account');
    try {
      if (USE_MOCK) throw { message: 'Account creation needs the real server. Turn mock mode off to register.' };
      const data = await apiPost('/auth/register', { name, email, password });
      rememberAndRedirect(data);
    } catch (error) { showError('signupError', errorMessage(error)); }
    finally { submitState(button, false, 'Create account'); }
  });
})();
