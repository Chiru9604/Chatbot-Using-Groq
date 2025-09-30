// Simple chatbot JavaScript
let isTyping = false;

// DOM elements
const messagesContainer = document.getElementById('messages');
const promptInput = document.getElementById('prompt');
const sendButton = document.getElementById('send');
const clearButton = document.getElementById('clear-chat');
const settingsButton = document.getElementById('settings-btn');
const settingsModal = document.getElementById('settings-modal');
const saveSettingsButton = document.getElementById('save-settings');
const closeSettingsButton = document.getElementById('close-settings');

// Settings elements
const memKInput = document.getElementById('mem-k');
const temperatureInput = document.getElementById('temperature');
const modelSelect = document.getElementById('model');

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    loadHistory();
    setupEventListeners();
    setupInputHandling();
});

function setupEventListeners() {
    // Send message
    sendButton.addEventListener('click', sendMessage);
    promptInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Clear chat
    clearButton.addEventListener('click', clearChat);

    // Settings
    settingsButton.addEventListener('click', openSettings);
    saveSettingsButton.addEventListener('click', saveSettings);
    closeSettingsButton.addEventListener('click', closeSettings);
    
    // Close modal when clicking outside
    settingsModal.addEventListener('click', function(e) {
        if (e.target === settingsModal) {
            closeSettings();
        }
    });
}

function setupInputHandling() {
    // Auto-resize textarea
    promptInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
        
        // Enable/disable send button based on content
        const hasContent = this.value.trim().length > 0;
        sendButton.disabled = !hasContent || isTyping;
        
        // Update status
        updateStatus(hasContent ? 'typing' : 'ready');
    });
}

function updateStatus(status) {
    const statusText = document.querySelector('.status-text');
    const statusDot = document.querySelector('.status-dot');
    
    if (statusText && statusDot) {
        switch(status) {
            case 'typing':
                statusText.textContent = 'Typing...';
                statusDot.style.background = '#f59e0b';
                break;
            case 'sending':
                statusText.textContent = 'Sending...';
                statusDot.style.background = '#3b82f6';
                break;
            case 'ready':
            default:
                statusText.textContent = 'Ready';
                statusDot.style.background = '#10b981';
                break;
        }
    }
}

function hideWelcomeSection() {
    const welcomeSection = document.querySelector('.welcome-section');
    if (welcomeSection) {
        welcomeSection.style.display = 'none';
    }
}

function showWelcomeSection() {
    const welcomeSection = document.querySelector('.welcome-section');
    if (welcomeSection) {
        welcomeSection.style.display = 'flex';
    }
}

// Quick action handler
function setPrompt(text) {
    promptInput.value = text;
    promptInput.focus();
    promptInput.dispatchEvent(new Event('input'));
}

async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        // Load settings
        memKInput.value = data.mem_k || 5;
        temperatureInput.value = data.temperature || 0.4;
        modelSelect.value = data.model || 'mixtral-8x7b-32768';
        
        // Load messages
        displayMessages(data.history || []);
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

function displayMessages(messages) {
    messagesContainer.innerHTML = '';
    
    if (messages.length === 0) {
        showWelcomeSection();
    } else {
        hideWelcomeSection();
        messages.forEach(message => {
            addMessage(message.content, message.role);
        });
    }
    scrollToBottom();
}

function addMessage(content, role) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.textContent = content;
    
    messageDiv.appendChild(bubble);
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

function addTypingIndicator() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant typing';
    messageDiv.id = 'typing-indicator';
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    
    for (let i = 0; i < 3; i++) {
        const dot = document.createElement('div');
        dot.className = 'typing-dot';
        typingDiv.appendChild(dot);
    }
    
    messageDiv.appendChild(typingDiv);
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

function removeTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

async function sendMessage() {
    const message = promptInput.value.trim();
    if (!message || isTyping) return;

    // Hide welcome section on first message
    hideWelcomeSection();

    // Add user message
    addMessage(message, 'user');
    promptInput.value = '';
    promptInput.style.height = 'auto';
    
    // Disable send button and show typing
    isTyping = true;
    sendButton.disabled = true;
    updateStatus('sending');
    addTypingIndicator();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }

        // Remove typing indicator and add assistant response
        removeTypingIndicator();
        const lastMessage = data.history[data.history.length - 1];
        if (lastMessage && lastMessage.role === 'assistant') {
            addMessage(lastMessage.content, 'assistant');
        }

    } catch (error) {
        console.error('Error sending message:', error);
        removeTypingIndicator();
        addMessage('Sorry, there was an error processing your message.', 'assistant');
    } finally {
        // Re-enable send button
        isTyping = false;
        sendButton.disabled = false;
        updateStatus('ready');
        promptInput.focus();
    }
}

async function clearChat() {
    if (!confirm('Are you sure you want to clear the chat?')) return;

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ clear: true })
        });

        const data = await response.json();
        displayMessages(data.history || []);
        showWelcomeSection();
    } catch (error) {
        console.error('Error clearing chat:', error);
    }
}

function openSettings() {
    settingsModal.classList.remove('hidden');
}

function closeSettings() {
    settingsModal.classList.add('hidden');
}

async function saveSettings() {
    const settings = {
        mem_k: parseInt(memKInput.value),
        temperature: parseFloat(temperatureInput.value),
        model: modelSelect.value
    };

    try {
        const response = await fetch('/api/settings', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(settings)
        });

        const data = await response.json();
        if (data.ok) {
            closeSettings();
        }
    } catch (error) {
        console.error('Error saving settings:', error);
    }
}

function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}