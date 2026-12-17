// ========== Student Dashboard Script ==========
const API_BASE_URL = (() => {
    if (typeof window === 'undefined' || !window.location || !window.location.origin) {
        return 'http://127.0.0.1:5000/api';
    }
    const origin = window.location.origin;
    const isLocalHost = origin.startsWith('file') || origin.includes('127.0.0.1') || origin.includes('localhost');
    return (!isLocalHost || origin.includes(':5000')) ? `${origin}/api` : 'http://127.0.0.1:5000/api';
})();

function escapeHtml(text) {
    if (!text) return '';
    const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
    return String(text).replace(/[&<>"']/g, m => map[m]);
}

function formatDate(dateString) {
    if (!dateString) return 'N/A';
    try {
        const options = { year: 'numeric', month: 'short', day: 'numeric' };
        return new Date(dateString).toLocaleDateString('en-US', options);
    } catch (e) {
        return dateString;
    }
}

async function loadDashboardStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/dashboard/stats`);
        if (response.ok) {
            const data = await response.json();
            const totalLostEl = document.getElementById("statTotalLost");
            const totalFoundEl = document.getElementById("statTotalFound");
            const totalResolvedEl = document.getElementById("statTotalResolved");

            if (totalLostEl) totalLostEl.textContent = data.total_lost || 0;
            if (totalFoundEl) totalFoundEl.textContent = data.total_found || 0;
            if (totalResolvedEl) totalResolvedEl.textContent = data.total_resolved || 0;
        }
    } catch (error) {
        console.error("Error loading dashboard stats:", error);
    }
}

async function loadUserReports(userId) {
    const reportsContainer = document.getElementById("userReportsList");
    if (!reportsContainer) return;

    try {
        const response = await fetch(`${API_BASE_URL}/user/${userId}/reports`);
        if (response.ok) {
            const data = await response.json();
            const allReports = [...(data.lost_items || []), ...(data.found_items || [])];

            allReports.sort((a, b) => new Date(b.date_posted) - new Date(a.date_posted));

            if (allReports.length === 0) {
                reportsContainer.innerHTML = `
                    <div class="text-center py-5">
                        <div class="fs-1 text-muted mb-2"><i class="fa-regular fa-folder-open"></i></div>
                        <h5 class="fw-bold">No reports submitted yet</h5>
                        <p class="text-secondary small">Items you report as lost or found will appear here for tracking.</p>
                        <div class="d-flex justify-content-center gap-2 mt-3">
                            <a href="lost-item.html" class="btn btn-danger btn-sm"><i class="fa-solid fa-bullhorn me-1"></i> Report Lost</a>
                            <a href="found-item.html" class="btn btn-success btn-sm"><i class="fa-solid fa-hand-holding-heart me-1"></i> Report Found</a>
                        </div>
                    </div>
                `;
                return;
            }

            reportsContainer.innerHTML = `
                <div class="table-responsive">
                    <table class="table table-hover align-middle">
                        <thead class="table-light">
                            <tr>
                                <th>Type</th>
                                <th>Item Details</th>
                                <th>Category</th>
                                <th>Location</th>
                                <th>Date</th>
                                <th>Status</th>
                                <th class="text-end">Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${allReports.map(item => {
                                const isLost = item.report_type === 'lost';
                                const typeBadge = isLost 
                                    ? '<span class="badge badge-lost"><i class="fa-solid fa-bullhorn me-1"></i> Lost</span>' 
                                    : '<span class="badge badge-found"><i class="fa-solid fa-hand-holding-heart me-1"></i> Found</span>';
                                const itemDate = isLost ? item.date_lost : item.date_found;
                                const isResolved = item.status === 'recovered' || item.status === 'returned';
                                const statusBadge = isResolved 
                                    ? '<span class="badge bg-secondary"><i class="fa-solid fa-circle-check me-1"></i> Resolved</span>' 
                                    : '<span class="badge bg-warning text-dark"><i class="fa-solid fa-clock me-1"></i> Active</span>';

                                return `
                                    <tr>
                                        <td>${typeBadge}</td>
                                        <td>
                                            <strong class="text-primary">${escapeHtml(item.item_name)}</strong>
                                            <p class="text-muted small mb-0">${escapeHtml(item.description)}</p>
                                        </td>
                                        <td><span class="badge bg-light text-dark border">${escapeHtml(item.category || 'Other')}</span></td>
                                        <td><small><i class="fa-solid fa-location-dot text-danger me-1"></i> ${escapeHtml(item.location)}</small></td>
                                        <td><small><i class="fa-regular fa-calendar me-1"></i> ${formatDate(itemDate)}</small></td>
                                        <td>${statusBadge}</td>
                                        <td class="text-end">
                                            ${!isResolved ? `
                                                <button class="btn btn-sm btn-outline-success shadow-sm" onclick="markResolved('${item.report_type}', ${item.id})">
                                                    <i class="fa-solid fa-check me-1"></i> Mark Resolved
                                                </button>
                                            ` : '<span class="text-success small fw-bold"><i class="fa-solid fa-check-double me-1"></i> Completed</span>'}
                                        </td>
                                    </tr>
                                `;
                            }).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        }
    } catch (error) {
        console.error("Error loading user reports:", error);
        reportsContainer.innerHTML = `<p class="text-danger">Unable to load reports.</p>`;
    }
}

async function markResolved(type, itemId) {
    const targetStatus = type === 'lost' ? 'recovered' : 'returned';
    try {
        const response = await fetch(`${API_BASE_URL}/items/${type}/${itemId}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: targetStatus })
        });
        if (response.ok) {
            const userId = localStorage.getItem("userId");
            if (userId) loadUserReports(userId);
            loadDashboardStats();
        }
    } catch (error) {
        console.error("Error updating status:", error);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const userId = localStorage.getItem("userId");
    const userName = localStorage.getItem("userName");

    const studentNameEl = document.getElementById("studentName");
    if (studentNameEl) {
        studentNameEl.textContent = userName ? userName : "Student";
    }

    const logoutBtn = document.getElementById("logoutBtn");
    if (logoutBtn) {
        logoutBtn.addEventListener("click", () => {
            localStorage.clear();
            window.location.href = "login.html";
        });
    }

    loadDashboardStats();

    if (userId) {
        loadUserReports(userId);
    }
});
