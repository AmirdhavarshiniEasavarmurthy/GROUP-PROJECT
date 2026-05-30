// Common utility functions
const RationSystem = {
    // Format date
    formatDate: function(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-IN', {
            day: '2-digit',
            month: 'short',
            year: 'numeric'
        });
    },
    
    // Format currency
    formatCurrency: function(amount) {
        return '₹' + parseFloat(amount).toFixed(2);
    },
    
    // Show notification
    showNotification: function(message, type = 'info') {
        const alertClass = {
            'success': 'alert-success',
            'error': 'alert-danger',
            'warning': 'alert-warning',
            'info': 'alert-info'
        }[type] || 'alert-info';
        
        const alertHtml = `
            <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        // Insert at the beginning of container
        $('.container').prepend(alertHtml);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            $('.alert').first().alert('close');
        }, 5000);
    },
    
    // Validate ration card number
    validateCardNumber: function(cardNumber) {
        const pattern = /^[A-Z]{2}[0-9]{10}$/;
        return pattern.test(cardNumber);
    },
    
    // Calculate remaining quota
    calculateRemainingQuota: function(purchases, quota) {
        const remaining = {
            rice: quota.rice_quota,
            wheat: quota.wheat_quota,
            sugar: quota.sugar_quota,
            kerosene: quota.kerosene_quota
        };
        
        purchases.forEach(purchase => {
            const item = purchase.item_name.toLowerCase();
            if (remaining.hasOwnProperty(item)) {
                remaining[item] -= purchase.quantity;
            }
        });
        
        return remaining;
    },
    
    // Check stock status
    getStockStatus: function(quantity) {
        if (quantity > 100) return { text: 'In Stock', class: 'success' };
        if (quantity > 0) return { text: 'Low Stock', class: 'warning' };
        return { text: 'Out of Stock', class: 'danger' };
    }
};

// Initialize when document is ready
$(document).ready(function() {
    console.log('Ration Card System initialized');
    
    // Add active class to current page in navbar
    const currentPath = window.location.pathname;
    $('.nav-link').each(function() {
        const linkPath = $(this).attr('href');
        if (currentPath === linkPath || 
           (currentPath.includes(linkPath) && linkPath !== '/')) {
            $(this).addClass('active');
        }
    });
    
    // Auto-hide alerts after 5 seconds
    setTimeout(() => {
        $('.alert').alert('close');
    }, 5000);
    
    // Form validation
    $('form').on('submit', function(e) {
        const requiredFields = $(this).find('[required]');
        let isValid = true;
        
        requiredFields.each(function() {
            if (!$(this).val().trim()) {
                isValid = false;
                $(this).addClass('is-invalid');
            } else {
                $(this).removeClass('is-invalid');
            }
        });
        
        if (!isValid) {
            e.preventDefault();
            RationSystem.showNotification('Please fill all required fields', 'warning');
        }
    });
    
    // Remove invalid class when user starts typing
    $('input, select, textarea').on('input', function() {
        $(this).removeClass('is-invalid');
    });
});