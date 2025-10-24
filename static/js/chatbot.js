// Chatbot functionality
let chatMessages = [];

function toggleChatbot() {
    const modal = document.getElementById('chatbot-modal');
    modal.classList.toggle('hidden');
    modal.classList.toggle('flex');
    
    if (!modal.classList.contains('hidden')) {
        document.getElementById('chat-input').focus();
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const chatbotToggle = document.getElementById('chatbot-toggle');
    const chatbotClose = document.getElementById('chatbot-close');
    const chatInput = document.getElementById('chat-input');
    const chatSend = document.getElementById('chat-send');
    
    chatbotToggle.addEventListener('click', toggleChatbot);
    chatbotClose.addEventListener('click', toggleChatbot);
    chatSend.addEventListener('click', sendChatMessage);
    
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendChatMessage();
        }
    });
});

async function sendChatMessage() {
    const chatInput = document.getElementById('chat-input');
    const message = chatInput.value.trim();
    
    if (!message) return;
    
    // Add user message
    addChatMessage('user', message);
    chatInput.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        const response = await fetch('/chatbot', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Add bot response
        addChatMessage('bot', data.response);
        
    } catch (error) {
        removeTypingIndicator();
        addChatMessage('bot', 'Sorry, I encountered an error. Please try again.');
        console.error('Chatbot error:', error);
    }
}

function addChatMessage(type, content) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `flex ${type === 'user' ? 'justify-end' : 'justify-start'}`;
    
    const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    
    messageDiv.innerHTML = `
        <div class="flex items-start space-x-3 max-w-xs lg:max-w-md ${
            type === 'user' ? 'flex-row-reverse space-x-reverse' : ''
        }">
            <div class="p-2 rounded-lg ${
                type === 'user' ? 'bg-blue-600 text-white' : 'bg-gray-100'
            }">
                <i class="fas ${type === 'user' ? 'fa-user' : 'fa-robot'} text-sm"></i>
            </div>
            <div class="px-3 py-2 rounded-lg ${
                type === 'user' ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-800'
            }">
                <p class="text-sm whitespace-pre-wrap">${content}</p>
                <p class="text-xs opacity-70 mt-1">${timestamp}</p>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const typingDiv = document.createElement('div');
    typingDiv.id = 'typing-indicator';
    typingDiv.className = 'flex justify-start';
    
    typingDiv.innerHTML = `
        <div class="flex items-start space-x-3">
            <div class="p-2 rounded-lg bg-gray-100">
                <i class="fas fa-robot text-sm"></i>
            </div>
            <div class="px-3 py-2 rounded-lg bg-gray-100">
                <div class="flex space-x-1">
                    <div class="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                    <div class="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                    <div class="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                </div>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}