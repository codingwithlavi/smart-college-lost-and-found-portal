// ========== Search & Filter Script ==========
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

function getCategoryIcon(category) {
    switch (category) {
        case 'Wallet': return 'fa-wallet';
        case 'Mobile Phone': return 'fa-mobile-screen-button';
        case 'Laptop': return 'fa-laptop';
        case 'ID Card': return 'fa-id-card';
        case 'Bag': return 'fa-bag-shopping';
        case 'Books': return 'fa-book';
        case 'Keys': return 'fa-key';
        case 'Electronics': return 'fa-plug';
        case 'Clothing': return 'fa-shirt';
        default: return 'fa-box';
    }
}

async function performSearch() {
    const searchInput = document.getElementById("searchQuery");
    const typeSelect = document.getElementById("typeFilter");
    const categorySelect = document.getElementById("categoryFilter");
    const locationInput = document.getElementById("locationFilter");
    const resultsContainer = document.getElementById("searchResults");
    const resultsCount = document.getElementById("resultsCount");
    const loadingSpinner = document.getElementById("loadingSpinner");

    const query = searchInput ? searchInput.value.trim() : "";
    const type = typeSelect ? typeSelect.value : "all";
    const category = categorySelect ? categorySelect.value : "";
    const location = locationInput ? locationInput.value.trim() : "";

    try {
        if (loadingSpinner) loadingSpinner.classList.remove("d-none");
        if (resultsContainer) resultsContainer.innerHTML = "";

        const params = new URLSearchParams();
        if (query) params.append("q", query);
        if (type) params.append("type", type);
        if (category) params.append("category", category);
        if (location) params.append("location", location);

        const response = await fetch(`${API_BASE_URL}/items/search?${params.toString()}`);
        const data = await response.json();

        if (loadingSpinner) loadingSpinner.classList.add("d-none");

        if (response.ok) {
            const items = data.items || [];
            if (resultsCount) {
                resultsCount.textContent = `Found ${items.length} item${items.length === 1 ? '' : 's'}`;
            }

            if (items.length === 0) {
                resultsContainer.innerHTML = `
                    <div class="col-12 text-center py-5">
                        <div class="card p-5 shadow-sm text-center">
                            <div class="fs-1 text-muted mb-3"><i class="fa-solid fa-magnifying-glass"></i></div>
                            <h4 class="fw-bold">No matching campus items found</h4>
                            <p class="text-secondary small">Try changing your filters or searching for different keywords.</p>
                        </div>
                    </div>
                `;
                return;
            }

            resultsContainer.innerHTML = items.map(item => {
                const isLost = item.type === "lost";
                const badgeClass = isLost ? "badge-lost" : "badge-found";
                const badgeIcon = isLost ? "fa-triangle-exclamation" : "fa-hand-holding-heart";
                const badgeText = isLost ? "LOST ITEM" : "FOUND ITEM";
                const dateLabel = isLost ? "Lost on" : "Found on";
                const catIcon = getCategoryIcon(item.category);
                const isResolved = item.status === "recovered" || item.status === "returned";
                const statusBadge = isResolved 
                    ? '<span class="badge bg-secondary ms-1"><i class="fa-solid fa-check-double me-1"></i> RESOLVED</span>' 
                    : '<span class="badge bg-warning text-dark ms-1"><i class="fa-solid fa-clock me-1"></i> ACTIVE</span>';

                return `
                    <div class="col-md-6 col-lg-4 mb-3">
                        <div class="item-card shadow-sm h-100">
                            <div class="card-top">
                                <div>
                                    <span class="badge ${badgeClass}"><i class="fa-solid ${badgeIcon} me-1"></i> ${badgeText}</span>
                                    ${statusBadge}
                                </div>
                                <span class="badge bg-light text-dark border">
                                    <i class="fa-solid ${catIcon} me-1 text-primary"></i> ${escapeHtml(item.category || 'General')}
                                </span>
                            </div>
                            <div class="card-body">
                                <h5 class="fw-bold text-primary mb-2">${escapeHtml(item.item_name)}</h5>
                                <p class="text-secondary small mb-3">${escapeHtml(item.description)}</p>
                                
                                <ul class="item-info-list">
                                    <li><i class="fa-solid fa-location-dot text-danger"></i> <span><strong>Location:</strong> ${escapeHtml(item.location || 'Campus')}</span></li>
                                    ${item.storage_location ? `<li><i class="fa-solid fa-building-shield text-success"></i> <span><strong>Kept at:</strong> ${escapeHtml(item.storage_location)}</span></li>` : ''}
                                    <li><i class="fa-solid fa-calendar-day text-primary"></i> <span><strong>${dateLabel}:</strong> ${formatDate(item.item_date)}</span></li>
                                </ul>

                                ${item.contact_phone ? `
                                    <div class="mt-3 pt-2 border-top">
                                        <a href="tel:${escapeHtml(item.contact_phone)}" class="btn btn-outline-primary btn-sm w-100">
                                            <i class="fa-solid fa-phone me-1"></i> Contact: ${escapeHtml(item.contact_phone)}
                                        </a>
                                    </div>
                                ` : ''}
                            </div>
                            <div class="card-footer d-flex justify-content-between align-items-center">
                                <small class="text-muted"><i class="fa-regular fa-clock me-1"></i> Posted: ${formatDate(item.date_posted)}</small>
                            </div>
                        </div>
                    </div>
                `;
            }).join("");

        } else {
            resultsContainer.innerHTML = `
                <div class="col-12 alert alert-danger">
                    Failed to fetch search results: ${data.error || 'Server error'}
                </div>
            `;
        }

    } catch (error) {
        console.error("Search error:", error);
        if (loadingSpinner) loadingSpinner.classList.add("d-none");
        if (resultsContainer) {
            resultsContainer.innerHTML = `
                <div class="col-12 alert alert-danger">
                    Cannot connect to backend server. Make sure Flask is running on http://127.0.0.1:5000.
                </div>
            `;
        }
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const urlParams = new URLSearchParams(window.location.search);
    const initialType = urlParams.get("type");
    const initialQuery = urlParams.get("q");

    if (initialType && document.getElementById("typeFilter")) {
        document.getElementById("typeFilter").value = initialType;
    }
    if (initialQuery && document.getElementById("searchQuery")) {
        document.getElementById("searchQuery").value = initialQuery;
    }

    const searchForm = document.getElementById("searchForm");
    if (searchForm) {
        searchForm.addEventListener("submit", (e) => {
            e.preventDefault();
            performSearch();
        });
    }

    const typeFilter = document.getElementById("typeFilter");
    if (typeFilter) typeFilter.addEventListener("change", performSearch);

    const categoryFilter = document.getElementById("categoryFilter");
    if (categoryFilter) categoryFilter.addEventListener("change", performSearch);

    const resetBtn = document.getElementById("resetBtn");
    if (resetBtn) {
        resetBtn.addEventListener("click", () => {
            if (searchForm) searchForm.reset();
            performSearch();
        });
    }

    performSearch();
});
