/**
 * Advanced FAQ Chatbot - JavaScript
 * Comprehensive error handling, validation, and user interaction
 */

class ChatbotApp {
    constructor() {
        this.userId = this.generateUserId();
        this.maxMessageLength = 1000;
        this.apiBaseUrl = '/api';
        this.initializeElements();
        this.attachEventListeners();
        this.loadFAQs();
    }

    /**
     * Initialize DOM elements
     */
    initializeElements() {
        this.userInput = document.getElementById('user-input');
        this.sendBtn = document.getElementById('send-btn');
        this.chatMessages = document.getElementById('chat-messages');
        this.statusMessage = document.getElementById('status-message');
        this.errorMessage = document.getElementById('error-message');
        this.charCount = document.getElementById('char-count');
        this.faqList = document.getElementById('faq-list');
        this.historyContainer = document.getElementById('history-container');
        this.clearHistoryBtn = document.getElementById('clear-history-btn');
    }

    /**
     * Attach event listeners
     */
    attachEventListeners() {
        this.sendBtn.addEventListener('click', () => this.handleSendMessage());
        this.userInput.addEventListener('keypress', (e) => this.handleKeyPress(e));
        this.userInput.addEventListener('input', () => this.updateCharCount());
        this.clearHistoryBtn.addEventListener('click', () => this.handleClearHistory());
    }

    /**
     * Generate unique user ID
     */
    generateUserId() {
        let userId = localStorage.getItem('chatbotUserId');
        if (!userId) {
            userId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('chatbotUserId', userId);
        }
        return userId;
    }

    /**
     * Update character count
     */
    updateCharCount() {
        const count = this.userInput.value.length;
        this.charCount.textContent = count;

        if (count >= this.maxMessageLength) {
            this.charCount.style.color = '#ef4444';
        } else if (count >= this.maxMessageLength * 0.8) {
            this.charCount.style.color = '#f59e0b';
        } else {
            this.charCount.style.color = '#6b7280';
        }
    }

    /**
     * Handle keyboard shortcuts
     */
    handleKeyPress(e) {
        // Enter to send message
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.handleSendMessage();
        }
    }

    /**
     * Validate message
     */
    validateMessage(message) {
        if (!message || !message.trim()) {
            this.showError('Please enter a message');
            return false;
        }

        if (message.length > this.maxMessageLength) {
            this.showError(`Message exceeds maximum length of ${this.maxMessageLength} characters`);
            return false;
        }

        return true;
    }

    /**
     * Handle send message
     */
    async handleSendMessage() {
        try {
            const message = this.userInput.value.trim();

            if (!this.validateMessage(message)) {
                return;
            }

            // Add user message to chat
            this.addMessageToChat(message, 'user');
            this.userInput.value = '';
            this.updateCharCount();
            this.setSendButtonState(true);

            // Send message to server
            const response = await fetch(`${this.apiBaseUrl}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    user_id: this.userId
                })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
            }

            const result = await response.json();

            if (result.success) {
                this.addMessageToChat(result.response, 'bot', result.confidence);
                this.loadHistory();
            } else {
                throw new Error(result.error || 'Failed to get response');
            }
        } catch (error) {
            console.error('Send message error:', error);
            this.showError(error.message || 'Failed to send message');
            this.addMessageToChat('Sorry, an error occurred. Please try again.', 'bot');
        } finally {
            this.setSendButtonState(false);
        }
    }

    /**
     * Add message to chat display
     */
    addMessageToChat(message, sender, confidence = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = message;

        const timeSpan = document.createElement('span');
        timeSpan.className = 'message-time';
        timeSpan.textContent = this.getCurrentTime();

        messageDiv.appendChild(contentDiv);

        if (confidence !== null) {
            const confidenceSpan = document.createElement('span');
            confidenceSpan.className = 'message-time';
            confidenceSpan.textContent = `Confidence: ${confidence}%`;
            messageDiv.appendChild(confidenceSpan);
        }

        messageDiv.appendChild(timeSpan);
        this.chatMessages.appendChild(messageDiv);

        // Scroll to bottom
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    /**
     * Get current time formatted
     */
    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    }

    /**
     * Load FAQs
     */
    async loadFAQs() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/faqs`);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();

            if (result.success && result.faqs.length > 0) {
                this.displayFAQs(result.faqs);
            } else {
                this.faqList.innerHTML = '<p class="empty-message">No FAQs available</p>';
            }
        } catch (error) {
            console.error('Load FAQs error:', error);
            this.faqList.innerHTML = '<p class="empty-message">Failed to load FAQs</p>';
        }
    }

    /**
     * Display FAQs
     */
    displayFAQs(faqs) {
        this.faqList.innerHTML = '';

        faqs.forEach((faq) => {
            const faqItem = document.createElement('div');
            faqItem.className = 'faq-item';
            faqItem.textContent = faq.question;
            faqItem.title = faq.question;

            faqItem.addEventListener('click', () => {
                this.userInput.value = faq.question;
                this.updateCharCount();
                this.handleSendMessage();
            });

            this.faqList.appendChild(faqItem);
        });
    }

    /**
     * Load chat history
     */
    async loadHistory() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/history?user_id=${this.userId}`);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();

            if (result.success && result.history.length > 0) {
                this.displayHistory(result.history);
            } else {
                this.historyContainer.innerHTML = '<p class="empty-message">No conversation history yet.</p>';
            }
        } catch (error) {
            console.error('Load history error:', error);
            this.historyContainer.innerHTML = '<p class="empty-message">Failed to load history</p>';
        }
    }

    /**
     * Display chat history
     */
    displayHistory(history) {
        this.historyContainer.innerHTML = '';

        history.forEach((item) => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';

            const headerDiv = document.createElement('div');
            headerDiv.className = 'history-item-header';

            const confidenceSpan = document.createElement('span');
            confidenceSpan.className = 'history-item-confidence';
            confidenceSpan.textContent = `${Math.round(item.confidence * 100)}% match`;

            const dateSpan = document.createElement('span');
            dateSpan.className = 'history-item-date';
            dateSpan.textContent = this.formatDate(item.created_at);

            headerDiv.appendChild(confidenceSpan);
            headerDiv.appendChild(dateSpan);

            const userMsgDiv = document.createElement('div');
            userMsgDiv.className = 'history-item-text';
            userMsgDiv.innerHTML = `<strong>You:</strong> ${this.truncateText(item.user_message, 60)}`;

            const botMsgDiv = document.createElement('div');
            botMsgDiv.className = 'history-item-text';
            botMsgDiv.innerHTML = `<strong>Bot:</strong> ${this.truncateText(item.bot_response, 60)}`;

            historyItem.appendChild(headerDiv);
            historyItem.appendChild(userMsgDiv);
            historyItem.appendChild(botMsgDiv);

            historyItem.addEventListener('click', () => {
                this.userInput.value = item.user_message;
                this.updateCharCount();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            });

            this.historyContainer.appendChild(historyItem);
        });
    }

    /**
     * Handle clear history
     */
    handleClearHistory() {
        if (confirm('Are you sure you want to clear the conversation history?')) {
            localStorage.removeItem('chatbotUserId');
            this.userId = this.generateUserId();
            this.chatMessages.innerHTML = `
                <div class="message bot-message">
                    <div class="message-content">
                        <p>Hello! 👋 I'm your FAQ assistant. Ask me anything about CodeAlpha, and I'll help you find the answer!</p>
                    </div>
                    <span class="message-time">Just now</span>
                </div>
            `;
            this.historyContainer.innerHTML = '<p class="empty-message">No conversation history yet.</p>';
            this.showStatus('History cleared');
        }
    }

    /**
     * Truncate text
     */
    truncateText(text, maxLength) {
        if (text.length > maxLength) {
            return text.substring(0, maxLength) + '...';
        }
        return text;
    }

    /**
     * Format date
     */
    formatDate(dateString) {
        const date = new Date(dateString);
        const today = new Date();
        const yesterday = new Date(today);
        yesterday.setDate(yesterday.getDate() - 1);

        if (date.toDateString() === today.toDateString()) {
            return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
        } else if (date.toDateString() === yesterday.toDateString()) {
            return 'Yesterday';
        } else {
            return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        }
    }

    /**
     * Show status message
     */
    showStatus(message) {
        this.statusMessage.textContent = message;
        this.statusMessage.classList.add('show');
        this.errorMessage.classList.remove('show');

        setTimeout(() => {
            this.statusMessage.classList.remove('show');
        }, 3000);
    }

    /**
     * Show error message
     */
    showError(message) {
        this.errorMessage.textContent = message;
        this.errorMessage.classList.add('show');
        this.statusMessage.classList.remove('show');

        setTimeout(() => {
            this.errorMessage.classList.remove('show');
        }, 5000);
    }

    /**
     * Set send button state
     */
    setSendButtonState(isLoading) {
        if (isLoading) {
            this.sendBtn.disabled = true;
            this.sendBtn.textContent = 'Sending...';
        } else {
            this.sendBtn.disabled = false;
            this.sendBtn.textContent = 'Send';
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    try {
        window.chatbotApp = new ChatbotApp();
        console.log('Chatbot app initialized successfully');
    } catch (error) {
        console.error('Failed to initialize chatbot app:', error);
        alert('Failed to initialize the application. Please refresh the page.');
    }
});
