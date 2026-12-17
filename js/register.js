// ========== Student Registration Script ==========
const API_BASE_URL = (() => {
    if (typeof window === 'undefined' || !window.location || !window.location.origin) {
        return 'http://127.0.0.1:5000/api';
    }
    const origin = window.location.origin;
    const isLocalHost = origin.startsWith('file') || origin.includes('127.0.0.1') || origin.includes('localhost');
    return (!isLocalHost || origin.includes(':5000')) ? `${origin}/api` : 'http://127.0.0.1:5000/api';
})();

function showAlert(message, type = 'danger') {
    const alertContainer = document.getElementById('alertContainer');
    if (!alertContainer) return;
    
    alertContainer.innerHTML = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
    `;
}

document.addEventListener('DOMContentLoaded', () => {
    const registerForm = document.getElementById('registerForm');
    const registerBtn = document.getElementById('registerBtn') || document.querySelector("button[type='submit']");

    if (registerForm) {
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            const name = document.getElementById('name').value.trim();
            const email = document.getElementById('email').value.trim();
            const studentId = document.getElementById('studentId').value.trim();
            const mobile = document.getElementById('mobile').value.trim();
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirmPassword').value;

            if (password !== confirmPassword) {
                showAlert('Passwords do not match! Please verify your password.', 'warning');
                return;
            }

            if (password.length < 6) {
                showAlert('Password must be at least 6 characters long.', 'warning');
                return;
            }

            try {
                if (registerBtn) {
                    registerBtn.disabled = true;
                    registerBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Registering...';
                }

                const response = await fetch(`${API_BASE_URL}/register`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        name: name,
                        email: email,
                        student_id: studentId,
                        mobile: mobile,
                        password: password
                    })
                });

                const data = await response.json();

                if (response.ok) {
                    showAlert('✓ Registration successful! Redirecting to login...', 'success');
                    registerForm.reset();

                    setTimeout(() => {
                        window.location.href = 'login.html';
                    }, 1500);
                } else {
                    showAlert(data.error || 'Registration failed.', 'danger');
                }
            } catch (error) {
                console.error('Registration error:', error);
                showAlert('Cannot connect to Python Flask backend. Please ensure Flask is running on http://127.0.0.1:5000.', 'danger');
            } finally {
                if (registerBtn) {
                    registerBtn.disabled = false;
                    registerBtn.innerHTML = 'Register';
                }
            }
        });
    }
});
