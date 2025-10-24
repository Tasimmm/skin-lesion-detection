// Main JavaScript functionality
let currentTab = 'upload';
let currentPrediction = null;

// Tab switching
function showTab(tabName) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.add('hidden');
    });
    
    // Remove active class from all tabs
    document.querySelectorAll('[id$="-tab"]').forEach(tab => {
        tab.classList.remove('bg-blue-600', 'text-white', 'shadow-md');
        tab.classList.add('text-gray-600', 'hover:bg-gray-100');
    });
    
    // Show selected tab content
    document.getElementById(`${tabName}-content`).classList.remove('hidden');
    
    // Add active class to selected tab
    const activeTab = document.getElementById(`${tabName}-tab`);
    activeTab.classList.add('bg-blue-600', 'text-white', 'shadow-md');
    activeTab.classList.remove('text-gray-600', 'hover:bg-gray-100');
    
    currentTab = tabName;
    
    // Load history if history tab is selected
    if (tabName === 'history') {
        loadHistory();
    }
}

// Utility functions
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 p-4 rounded-lg shadow-lg z-50 ${
        type === 'error' ? 'bg-red-500 text-white' : 
        type === 'success' ? 'bg-green-500 text-white' : 
        'bg-blue-500 text-white'
    }`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' at ' + date.toLocaleTimeString();
}

function getSeverityBadge(severity) {
    const colors = {
        HIGH: 'bg-red-100 text-red-800',
        MEDIUM: 'bg-orange-100 text-orange-800',
        LOW: 'bg-green-100 text-green-800'
    };
    return colors[severity] || 'bg-gray-100 text-gray-800';
}

function getSeverityClass(severity) {
    const classes = {
        HIGH: 'severity-high',
        MEDIUM: 'severity-medium',
        LOW: 'severity-low'
    };
    return classes[severity] || 'bg-gray-50 border-gray-200';
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    showTab('upload');
    loadHistory();
});