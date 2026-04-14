/**
 * RPA ROI Calculator — Main Application JS
 */

// HTMX event listeners
document.addEventListener('htmx:beforeRequest', function(evt) {
    // Could add loading indicators here
});

document.addEventListener('htmx:afterRequest', function(evt) {
    // Could handle post-request logic here
});

// Confirm delete actions
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('[data-confirm]').forEach(function(el) {
        el.addEventListener('click', function(e) {
            if (!confirm(el.dataset.confirm || 'Are you sure?')) {
                e.preventDefault();
            }
        });
    });
});
