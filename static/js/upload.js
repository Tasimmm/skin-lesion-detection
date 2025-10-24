// Image upload functionality
document.addEventListener('DOMContentLoaded', function() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const uploadForm = document.getElementById('upload-form');
    const uploadContent = document.getElementById('upload-content-area');
    const uploadProgress = document.getElementById('upload-progress');

    // Drag and drop handlers
    dropZone.addEventListener('dragover', function(e) {
        e.preventDefault();
        dropZone.classList.add('border-blue-500', 'bg-blue-50');
    });

    dropZone.addEventListener('dragleave', function(e) {
        e.preventDefault();
        dropZone.classList.remove('border-blue-500', 'bg-blue-50');
    });

    dropZone.addEventListener('drop', function(e) {
        e.preventDefault();
        dropZone.classList.remove('border-blue-500', 'bg-blue-50');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });

    // File input change handler
    fileInput.addEventListener('change', function(e) {
        if (e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });

    // Handle file upload
    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            showNotification('Please select an image file', 'error');
            return;
        }

        if (file.size > 10 * 1024 * 1024) {
            showNotification('File size must be less than 10MB', 'error');
            return;
        }

        // Show progress
        uploadContent.classList.add('hidden');
        uploadProgress.classList.remove('hidden');

        // Create FormData
        const formData = new FormData();
        formData.append('file', file);
        formData.append('patient_id', document.querySelector('input[name="patient_id"]').value);
        formData.append('notes', document.querySelector('input[name="notes"]').value);

        // Upload and predict
        fetch('/predict', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Show results
            displayResults(data);
            
            // Add to history
            addToHistory(data);
            
            showNotification('Analysis completed successfully!', 'success');
        })
        .catch(error => {
            console.error('Error:', error);
            showNotification('Error analyzing image: ' + error.message, 'error');
        })
        .finally(() => {
            // Reset upload area
            uploadContent.classList.remove('hidden');
            uploadProgress.classList.add('hidden');
            fileInput.value = '';
        });
    }

    // Display image preview
    function showImagePreview(file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            uploadContent.innerHTML = `
                <img src="${e.target.result}" alt="Selected" class="max-w-xs max-h-48 mx-auto rounded-lg shadow-md mb-4">
                <p class="text-gray-600">Image uploaded successfully</p>
            `;
        };
        reader.readAsDataURL(file);
    }
});