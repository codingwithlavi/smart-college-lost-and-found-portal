// ========== Smart College Lost & Found Portal - Global Script ==========
const API_BASE_URL = (() => {
    if (typeof window === 'undefined' || !window.location || !window.location.origin) {
        return 'http://127.0.0.1:5000/api';
    }
    const origin = window.location.origin;
    const isLocalHost = origin.startsWith('file') || origin.includes('127.0.0.1') || origin.includes('localhost');
    return (!isLocalHost || origin.includes(':5000')) ? `${origin}/api` : 'http://127.0.0.1:5000/api';
})();
const API_TIMEOUT = 10000;

console.log("Smart College Lost & Found Portal Loaded Successfully");

// ========== Utility & Notification Functions ==========

/**
 * Show a Bootstrap alert dynamically in the given or default container
 */
function showAlert(message, type = 'danger', containerId = null) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show shadow-sm`;
    alertDiv.setAttribute('role', 'alert');
    alertDiv.innerHTML = `
        <span>${message}</span>
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    let targetContainer = null;
    if (containerId) {
        targetContainer = document.getElementById(containerId);
    }
    if (!targetContainer) {
        targetContainer = document.getElementById('alertContainer') || document.querySelector('.card-body') || document.querySelector('.card') || document.querySelector('main') || document.body;
    }
    
    if (targetContainer) {
        targetContainer.prepend(alertDiv);
        setTimeout(() => {
            if (alertDiv && alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

/**
 * Show success message
 */
function showSuccess(message, containerId = null) {
    showAlert(`✓ ${message}`, 'success', containerId);
}

/**
 * Show error message
 */
function showError(message, containerId = null) {
    showAlert(`✗ ${message}`, 'danger', containerId);
}

/**
 * Format date for display (e.g. "Sep 1, 2026")
 */
function formatDateDisplay(dateString) {
    if (!dateString) return 'N/A';
    try {
        const options = { year: 'numeric', month: 'short', day: 'numeric' };
        return new Date(dateString).toLocaleDateString('en-US', options);
    } catch (e) {
        return dateString;
    }
}

/**
 * Escape HTML to prevent XSS attacks
 */
function escapeHtml(text) {
    if (!text) return '';
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return String(text).replace(/[&<>"']/g, m => map[m]);
}

/**
 * Check if user is logged in
 */
function getCurrentUser() {
    const userId = localStorage.getItem('userId');
    const userName = localStorage.getItem('userName');
    const userEmail = localStorage.getItem('userEmail');
    const token = localStorage.getItem('authToken');
    
    if (userId && token) {
        return {
            id: userId,
            name: userName || 'Student',
            email: userEmail || '',
            token: token
        };
    }
    return null;
}

/**
 * Logout student and redirect to login page
 */
function logoutUser() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userId');
    localStorage.removeItem('userName');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('userRole');
    window.location.href = 'login.html';
}

/**
 * Require authentication on protected pages
 */
function requireAuth() {
    const user = getCurrentUser();
    if (!user) {
        window.location.href = 'login.html';
    }
    return user;
}