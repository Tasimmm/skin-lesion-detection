// Camera functionality
let cameraStream = null;
let cameraVideo = null;
let cameraCanvas = null;

document.addEventListener('DOMContentLoaded', function() {
    cameraVideo = document.getElementById('camera-video');
    cameraCanvas = document.getElementById('camera-canvas');
    
    const startCameraBtn = document.getElementById('start-camera');
    const captureBtn = document.getElementById('capture-image');
    const stopCameraBtn = document.getElementById('stop-camera');
    const retakeBtn = document.getElementById('retake-photo');
    
    startCameraBtn.addEventListener('click', startCamera);
    captureBtn.addEventListener('click', captureImage);
    stopCameraBtn.addEventListener('click', stopCamera);
    retakeBtn.addEventListener('click', retakePhoto);
});

async function startCamera() {
    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: 640 },
                height: { ideal: 480 },
                facingMode: 'environment'
            }
        });

        cameraVideo.srcObject = cameraStream;
        
        // Show video and controls
        document.getElementById('camera-placeholder').classList.add('hidden');
        cameraVideo.classList.remove('hidden');
        document.getElementById('camera-overlay').classList.remove('hidden');
        
        document.getElementById('start-camera').classList.add('hidden');
        document.getElementById('capture-image').classList.remove('hidden');
        document.getElementById('stop-camera').classList.remove('hidden');
        
    } catch (error) {
        console.error('Camera access error:', error);
        showNotification('Unable to access camera. Please check permissions.', 'error');
    }
}

function stopCamera() {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
    
    // Reset UI
    cameraVideo.classList.add('hidden');
    cameraCanvas.classList.add('hidden');
    document.getElementById('camera-overlay').classList.add('hidden');
    document.getElementById('camera-placeholder').classList.remove('hidden');
    document.getElementById('camera-analyzing').classList.add('hidden');
    
    document.getElementById('start-camera').classList.remove('hidden');
    document.getElementById('capture-image').classList.add('hidden');
    document.getElementById('stop-camera').classList.add('hidden');
    document.getElementById('retake-photo').classList.add('hidden');
}

async function captureImage() {
    if (!cameraVideo || !cameraCanvas) return;

    const canvas = cameraCanvas;
    const video = cameraVideo;
    const ctx = canvas.getContext('2d');

    // Set canvas dimensions
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    // Draw video frame to canvas
    ctx.drawImage(video, 0, 0);

    // Show captured image
    video.classList.add('hidden');
    canvas.classList.remove('hidden');
    document.getElementById('camera-overlay').classList.add('hidden');
    document.getElementById('camera-analyzing').classList.remove('hidden');

    // Update controls
    document.getElementById('capture-image').classList.add('hidden');
    document.getElementById('stop-camera').classList.add('hidden');
    document.getElementById('retake-photo').classList.remove('hidden');

    // Stop camera
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    // Convert to blob and send for analysis
    canvas.toBlob(async (blob) => {
        try {
            const formData = new FormData();
            formData.append('file', blob, 'camera_capture.jpg');
            
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Show results
            displayResults(data);
            
            // Add to history
            addToHistory(data);
            
            showNotification('Camera analysis completed!', 'success');
            
        } catch (error) {
            console.error('Error:', error);
            showNotification('Error analyzing image: ' + error.message, 'error');
        } finally {
            document.getElementById('camera-analyzing').classList.add('hidden');
        }
    }, 'image/jpeg', 0.8);
}

function retakePhoto() {
    // Reset canvas
    cameraCanvas.classList.add('hidden');
    
    // Restart camera
    startCamera();
}