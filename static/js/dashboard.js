// Dashboard JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard loaded successfully');
    
    // Add any dashboard-specific functionality here
    // For example, auto-refresh statistics every 5 minutes
    
    // Animate statistics cards on load
    animateStatistics();
    
    // Auto-refresh functionality (optional)
    // setInterval(refreshStatistics, 300000); // 5 minutes
});

function animateStatistics() {
    // Simple animation for statistics cards
    const cards = document.querySelectorAll('.card.bg-primary, .card.bg-success, .card.bg-info, .card.bg-warning');
    
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

function refreshStatistics() {
    // This would make an AJAX call to refresh statistics
    // For now, just log that it would refresh
    console.log('Would refresh statistics...');
    
    // Implementation example:
    /*
    fetch('/api/dashboard-stats')
        .then(response => response.json())
        .then(data => {
            updateStatisticsCards(data);
        })
        .catch(error => {
            console.error('Error refreshing statistics:', error);
        });
    */
}

function updateStatisticsCards(data) {
    // Update the statistics cards with new data
    // This would be implemented if we had the refresh endpoint
    console.log('Updating statistics with:', data);
}

// Utility function to format currency
function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(value);
}

// Utility function to format numbers
function formatNumber(value) {
    return new Intl.NumberFormat('pt-BR').format(value);
}
