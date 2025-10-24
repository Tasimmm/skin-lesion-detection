// Results display functionality
function displayResults(prediction) {
    currentPrediction = prediction;
    
    const resultsPanel = document.getElementById('results-panel');
    const severityClass = getSeverityClass(prediction.severity);
    const severityBadge = getSeverityBadge(prediction.severity);
    
    const severityIcon = {
        HIGH: 'fas fa-exclamation-triangle',
        MEDIUM: 'fas fa-info-circle',
        LOW: 'fas fa-check-circle'
    }[prediction.severity] || 'fas fa-info-circle';
    
    const recommendationText = {
        HIGH: "This analysis suggests a potentially serious lesion. Please consult a dermatologist immediately.",
        MEDIUM: "This lesion shows moderate risk characteristics. Schedule a dermatological evaluation soon.",
        LOW: "This appears to be a benign lesion. Continue monitoring and consult if changes occur."
    }[prediction.severity];
    
    resultsPanel.innerHTML = `
        <div class="bg-white rounded-lg shadow-md p-6 fade-in">
            <h3 class="text-xl font-semibold text-gray-800 mb-6">Analysis Results</h3>

            <!-- Primary Result -->
            <div class="space-y-4 mb-6">
                <div class="${severityClass} rounded-lg p-4">
                    <div class="flex items-start space-x-3">
                        <i class="${severityIcon} text-xl"></i>
                        <div class="flex-1">
                            <h4 class="font-semibold text-lg">${prediction.class_name}</h4>
                            <p class="text-sm opacity-90">Classification: ${prediction.predicted_class.toUpperCase()}</p>
                            <div class="mt-2">
                                <div class="flex justify-between text-sm mb-1">
                                    <span>Confidence</span>
                                    <span>${(prediction.confidence * 100).toFixed(1)}%</span>
                                </div>
                                <div class="w-full bg-black/10 rounded-full h-2">
                                    <div class="bg-current h-2 rounded-full transition-all duration-1000 ease-out" 
                                         style="width: ${prediction.confidence * 100}%"></div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="${severityClass} rounded-lg p-4">
                    <h5 class="font-medium mb-2">Risk Assessment: ${prediction.severity}</h5>
                    <p class="text-sm">${recommendationText}</p>
                </div>
            </div>

            <!-- Detailed Probabilities -->
            <div class="space-y-3 mb-6">
                <h5 class="font-medium text-gray-800">All Classification Probabilities:</h5>
                ${prediction.all_results.map((result, index) => `
                    <div class="flex items-center justify-between py-2 border-b">
                        <div class="flex-1">
                            <span class="font-medium text-gray-800">${result.class_name}</span>
                            <span class="text-xs text-gray-500 ml-2">(${result.class_code})</span>
                        </div>
                        <div class="flex items-center space-x-3">
                            <div class="w-24 bg-gray-200 rounded-full h-2">
                                <div class="h-2 rounded-full transition-all duration-1000 ease-out ${
                                    index === 0 ? 'bg-blue-600' : 'bg-gray-400'
                                }" style="width: ${result.probability * 100}%; transition-delay: ${index * 100}ms"></div>
                            </div>
                            <span class="text-sm font-medium w-12 text-right">
                                ${(result.probability * 100).toFixed(1)}%
                            </span>
                        </div>
                    </div>
                `).join('')}
            </div>

            <!-- Actions -->
            <div class="space-y-3">
                <button onclick="downloadReport()" class="w-full flex items-center justify-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors">
                    <i class="fas fa-download"></i>
                    <span>Download PDF Report</span>
                </button>
                <div class="text-xs text-gray-500 text-center">
                    Report ID: ${prediction.id.slice(0, 8)}
                </div>
            </div>

            <!-- Disclaimer -->
            <div class="mt-6 p-3 bg-amber-50 border border-amber-200 rounded-lg">
                <p class="text-xs text-amber-800">
                    <strong>Medical Disclaimer:</strong> This AI analysis is for educational and screening purposes only. 
                    It should not replace professional medical diagnosis. Always consult with a qualified dermatologist 
                    for proper evaluation and treatment.
                </p>
            </div>
        </div>
    `;
    
    resultsPanel.classList.remove('hidden');
}

function downloadReport() {
    if (!currentPrediction) {
        showNotification('No prediction data available', 'error');
        return;
    }
    
    // Create download link
    const link = document.createElement('a');
    link.href = `/generate_report/${currentPrediction.id}`;
    link.download = `skin_lesion_report_${currentPrediction.id.slice(0, 8)}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showNotification('Report download started', 'success');
}