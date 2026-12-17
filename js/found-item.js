// ========== Report Found Item Script ==========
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
        <div class="alert alert-${type} alert-dismissible fade show shadow-sm" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
    `;
    alertContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById("foundItemForm");
    const submitBtn = document.getElementById("submitBtn") || (form ? form.querySelector("button[type='submit']") : null);

    const userId = localStorage.getItem("userId");
    const userEmail = localStorage.getItem("userEmail");

    if (form) {
        form.addEventListener("submit", async function(event) {
            event.preventDefault();

            const itemName = document.getElementById("itemName").value.trim();
            const category = document.getElementById("category").value;
            const description = document.getElementById("description").value.trim();
            const foundDate = document.getElementById("foundDate").value;
            const location = document.getElementById("location").value.trim();
            const storageLocation = document.getElementById("storageLocation").value.trim();
            const mobileInput = document.getElementById("mobile");
            const mobile = mobileInput ? mobileInput.value.trim() : "";

            if (!itemName || !category || !description || !foundDate || !location) {
                showAlert("Please fill in all required fields.", "warning");
                return;
            }

            try {
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Submitting...';
                }

                const payload = {
                    item_name: itemName,
                    category: category,
                    description: description,
                    date_found: foundDate,
                    location: location,
                    storage_location: storageLocation || "Campus Security Desk",
                    contact_phone: mobile,
                    contact_email: userEmail || "",
                    user_id: userId ? parseInt(userId) : null
                };

                const response = await fetch(`${API_BASE_URL}/found-items`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(payload)
                });

                const data = await response.json();

                if (response.ok) {
                    showAlert("✓ Found item report submitted successfully! Thank you for helping return the item.", "success");
                    form.reset();

                    setTimeout(() => {
                        window.location.href = "search.html?type=found";
                    }, 1800);
                } else {
                    showAlert("Submission failed: " + (data.error || "Unknown server error"), "danger");
                }

            } catch (error) {
                console.error("Error posting found item:", error);
                showAlert("Cannot connect to Python Flask backend. Please make sure Flask is running on http://127.0.0.1:5000.", "danger");
            } finally {
                if (submitBtn) {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = "Submit Found Item";
                }
            }
        });
    }
});
