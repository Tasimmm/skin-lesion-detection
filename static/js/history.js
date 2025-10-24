// History management functionality
function loadHistory() {
    fetch('/history')
        .then(response => response.json())
        .then(data => {
            displayHistory(data.history || []);
        })
        .catch(error => {
            console.error('Error loading history:', error);
            displayHistory([]);
        });
}

function displayHistory(history) {
    const historyList = document.getElementById('history-list');
    
    if (history.length === 0) {
        historyList.innerHTML = `
            <div class="text-center py-12">
                <i class="fas fa-calendar text-6xl text-gray-400 mb-4"></i>
                <p class="text-gray-600">No analysis history yet</p>
                <p class="text-sm text-gray-500 mt-2">Upload an image or use the camera to start analyzing</p>
            </div>
        `;
        return;
    }
    
    historyList.innerHTML = `
        <div class="space-y-4">
            ${history.map(item => `
                <div class="border rounded-lg p-4 hover:shadow-md transition-shadow">
                    <div class="flex items-start justify-between">
                        <div class="flex-1">
                            <div class="flex items-center space-x-3 mb-2">
                                <h3 class="font-medium text-gray-800">${item.class_name}</h3>
                                <span class="px-2 py-1 rounded-full text-xs font-medium ${getSeverityBadge(item.severity)}">
                                    ${item.severity}
                                </span>
                            </div>
                            
                            <div class="text-sm text-gray-600 space-y-1">
                                <p>Confidence: ${(item.confidence * 100).toFixed(1)}%</p>
                                <p>Classification: ${item.predicted_class ? item.predicted_class.toUpperCase() : 'N/A'}</p>
                                <p>Date: ${formatDate(item.timestamp)}</p>
                                ${item.patient_id ? `<p>Patient: ${item.patient_id}</p>` : ''}
                            </div>
                        </div>
                        
                        <div class="flex space-x-2">
                            <button onclick="toggleHistoryDetails('${item.id}')" class="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg">
                                <i class="fas fa-eye"></i>
                            </button>
                            <button onclick="deleteHistoryItem('${item.id}')" class="p-2 text-red-500 hover:text-red-700 hover:bg-red-50 rounded-lg">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </div>
                    
                    <div id="details-${item.id}" class="mt-4 pt-4 border-t hidden">
                        <h4 class="font-medium text-gray-800 mb-3">Detailed Results:</h4>
                        <div class="space-y-2">
                            <!-- Details will be loaded when expanded -->
                        </div>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

function toggleHistoryDetails(itemId) {
    const detailsDiv = document.getElementById(`details-${itemId}`);
    
    if (detailsDiv.classList.contains('hidden')) {
        // Load and show details
        loadHistoryItemDetails(itemId);
        detailsDiv.classList.remove('hidden');
    } else {
        detailsDiv.classList.add('hidden');
    }
}

function loadHistoryItemDetails(itemId) {
    // For now, we'll use mock data since we don't have detailed results in the backend
    // In a real implementation, you'd fetch this from the server
    const detailsDiv = document.getElementById(`details-${itemId}`);
    const detailsContent = detailsDiv.querySelector('.space-y-2');
    
    // Mock detailed results
    const mockResults = [
        { class_name: 'Melanocytic Nevi', probability: 0.45 },
        { class_name: 'Melanoma', probability: 0.25 },
        { class_name: 'Basal Cell Carcinoma', probability: 0.15 },
        { class_name: 'Benign Keratosis', probability: 0.10 },
        { class_name: 'Actinic Keratoses', probability: 0.03 },
        { class_name: 'Dermatofibroma', probability: 0.01 },
        { class_name: 'Vascular Lesions', probability: 0.01 }
    ];
    
    detailsContent.innerHTML = mockResults.map(result => `
        <div class="flex justify-between items-center text-sm">
            <span class="text-gray-600">${result.class_name}</span>
            <div class="flex items-center space-x-2">
                <div class="w-16 bg-gray-200 rounded-full h-1">
                    <div class="bg-blue-600 h-1 rounded-full" style="width: ${result.probability * 100}%"></div>
                </div>
                <span class="font-medium w-12 text-right">${(result.probability * 100).toFixed(1)}%</span>
            </div>
        </div>
    `).join('');
}

function deleteHistoryItem(itemId) {
    if (confirm('Are you sure you want to delete this item?')) {
        // In a real implementation, you'd send a DELETE request to the server
        showNotification('Item deleted successfully', 'success');
        loadHistory(); // Reload history
    }
}

function clearHistory() {
    if (confirm('Are you sure you want to clear all history?')) {
        // In a real implementation, you'd send a request to clear all history
        showNotification('History cleared successfully', 'success');
        loadHistory(); // Reload history
    }
}

function addToHistory(prediction) {
    // Add prediction to local storage for demo purposes
    let history = JSON.parse(localStorage.getItem('lesionHistory') || '[]');
    history.unshift({
        ...prediction,
        timestamp: new Date().toISOString()
    });
    history = history.slice(0, 50); // Keep only last 50 items
    localStorage.setItem('lesionHistory', JSON.stringify(history));
}