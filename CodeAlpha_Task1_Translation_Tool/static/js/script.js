/**
 * Advanced Translation Tool - JavaScript
 * Comprehensive error handling, validation, and user interaction
 */

class TranslationApp {
    constructor() {
        this.userId = this.generateUserId();
        this.maxTextLength = 5000;
        this.apiBaseUrl = '/api';
        this.initializeElements();
        this.attachEventListeners();
        this.loadHistory();
    }

    /**
     * Initialize DOM elements
     */
    initializeElements() {
        this.sourceText = document.getElementById('source-text');
        this.targetText = document.getElementById('target-text');
        this.sourceLang = document.getElementById('source-lang');
        this.targetLang = document.getElementById('target-lang');
        this.translateBtn = document.getElementById('translate-btn');
        this.swapBtn = document.getElementById('swap-btn');
        this.copyBtn = document.getElementById('copy-btn');
        this.clearBtn = document.getElementById('clear-btn');
        this.statusMessage = document.getElementById('status-message');
        this.errorMessage = document.getElementById('error-message');
        this.loadingSpinner = document.getElementById('loading-spinner');
        this.charCount = document.getElementById('char-count');
        this.historyContainer = document.getElementById('history-container');
    }

    /**
     * Attach event listeners to buttons and inputs
     */
    attachEventListeners() {
        this.translateBtn.addEventListener('click', () => this.handleTranslate());
        this.swapBtn.addEventListener('click', () => this.handleSwap());
        this.copyBtn.addEventListener('click', () => this.handleCopy());
        this.clearBtn.addEventListener('click', () => this.handleClear());
        this.sourceText.addEventListener('input', () => this.updateCharCount());
        this.sourceText.addEventListener('keydown', (e) => this.handleKeyPress(e));
    }

    /**
     * Generate unique user ID
     */
    generateUserId() {
        let userId = localStorage.getItem('translationUserId');
        if (!userId) {
            userId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('translationUserId', userId);
        }
        return userId;
    }

    /**
     * Update character count display
     */
    updateCharCount() {
        const count = this.sourceText.value.length;
        this.charCount.textContent = count;
        
        if (count >= this.maxTextLength) {
            this.charCount.style.color = '#ef4444';
        } else if (count >= this.maxTextLength * 0.8) {
            this.charCount.style.color = '#f59e0b';
        } else {
            this.charCount.style.color = '#6b7280';
        }
    }

    /**
     * Handle keyboard shortcuts
     */
    handleKeyPress(e) {
        // Ctrl+Enter or Cmd+Enter to translate
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            this.handleTranslate();
        }
    }

    /**
     * Validate input before translation
     */
    validateInput() {
        const text = this.sourceText.value.trim();
        const sourceLang = this.sourceLang.value;
        const targetLang = this.targetLang.value;

        // Check if text is empty
        if (!text) {
            this.showError('Please enter text to translate');
            return false;
        }

        // Check text length
        if (text.length > this.maxTextLength) {
            this.showError(`Text exceeds maximum length of ${this.maxTextLength} characters`);
            return false;
        }

        // Check if languages are different
        if (sourceLang === targetLang) {
            this.showError('Source and target languages must be different');
            return false;
        }

        return true;
    }

    /**
     * Handle translation request
     */
    async handleTranslate() {
        try {
            // Validate input
            if (!this.validateInput()) {
                return;
            }

            // Show loading state
            this.setLoading(true);
            this.clearMessages();

            // Prepare request data
            const data = {
                text: this.sourceText.value.trim(),
                source_lang: this.sourceLang.value,
                target_lang: this.targetLang.value,
                user_id: this.userId
            };

            // Make API request
            const response = await fetch(`${this.apiBaseUrl}/translate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            // Handle response
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
            }

            const result = await response.json();

            if (result.success) {
                this.targetText.value = result.translated_text;
                this.showStatus('Translation completed successfully');
                this.loadHistory();
            } else {
                throw new Error(result.error || 'Translation failed');
            }
        } catch (error) {
            console.error('Translation error:', error);
            this.showError(error.message || 'Translation failed. Please try again.');
        } finally {
            this.setLoading(false);
        }
    }

    /**
     * Handle language swap
     */
    handleSwap() {
        try {
            // Swap language selections
            const temp = this.sourceLang.value;
            this.sourceLang.value = this.targetLang.value;
            this.targetLang.value = temp;

            // Swap text
            const tempText = this.sourceText.value;
            this.sourceText.value = this.targetText.value;
            this.targetText.value = tempText;

            this.showStatus('Languages swapped');
            this.updateCharCount();
        } catch (error) {
            console.error('Swap error:', error);
            this.showError('Failed to swap languages');
        }
    }

    /**
     * Handle copy to clipboard
     */
    async handleCopy() {
        try {
            const text = this.targetText.value;

            if (!text) {
                this.showError('No text to copy');
                return;
            }

            // Copy to clipboard
            await navigator.clipboard.writeText(text);
            this.showStatus('Text copied to clipboard');
        } catch (error) {
            console.error('Copy error:', error);
            this.showError('Failed to copy text');
        }
    }

    /**
     * Handle clear all
     */
    handleClear() {
        try {
            this.sourceText.value = '';
            this.targetText.value = '';
            this.updateCharCount();
            this.clearMessages();
            this.showStatus('Cleared all text');
        } catch (error) {
            console.error('Clear error:', error);
            this.showError('Failed to clear text');
        }
    }

    /**
     * Load translation history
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
                this.historyContainer.innerHTML = '<p class="empty-message">No translations yet. Start translating to see history.</p>';
            }
        } catch (error) {
            console.error('History load error:', error);
            this.historyContainer.innerHTML = '<p class="empty-message">Failed to load history</p>';
        }
    }

    /**
     * Display translation history
     */
    displayHistory(history) {
        this.historyContainer.innerHTML = '';

        history.forEach((item, index) => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';
            historyItem.innerHTML = `
                <div class="history-item-header">
                    <span class="history-item-langs">${item.source_language.toUpperCase()} → ${item.target_language.toUpperCase()}</span>
                    <span class="history-item-date">${this.formatDate(item.created_at)}</span>
                </div>
                <div class="history-item-text">
                    <strong>Original:</strong> ${this.truncateText(item.source_text, 50)}
                </div>
                <div class="history-item-text">
                    <strong>Translation:</strong> ${this.truncateText(item.translated_text, 50)}
                </div>
            `;

            historyItem.addEventListener('click', () => {
                this.sourceText.value = item.source_text;
                this.targetText.value = item.translated_text;
                this.sourceLang.value = item.source_language;
                this.targetLang.value = item.target_language;
                this.updateCharCount();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            });

            this.historyContainer.appendChild(historyItem);
        });
    }

    /**
     * Truncate text to specified length
     */
    truncateText(text, maxLength) {
        if (text.length > maxLength) {
            return text.substring(0, maxLength) + '...';
        }
        return text;
    }

    /**
     * Format date for display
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
     * Clear all messages
     */
    clearMessages() {
        this.statusMessage.classList.remove('show');
        this.errorMessage.classList.remove('show');
    }

    /**
     * Set loading state
     */
    setLoading(isLoading) {
        if (isLoading) {
            this.loadingSpinner.style.display = 'flex';
            this.translateBtn.disabled = true;
        } else {
            this.loadingSpinner.style.display = 'none';
            this.translateBtn.disabled = false;
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    try {
        window.translationApp = new TranslationApp();
        console.log('Translation app initialized successfully');
    } catch (error) {
        console.error('Failed to initialize translation app:', error);
        alert('Failed to initialize the application. Please refresh the page.');
    }
});
