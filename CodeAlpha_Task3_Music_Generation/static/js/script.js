/**
 * Advanced Music Generator - JavaScript
 * Comprehensive error handling, validation, and user interaction
 */

class MusicGeneratorApp {
    constructor() {
        this.userId = this.generateUserId();
        this.apiBaseUrl = '/api';
        this.currentMidiData = null;
        this.initializeElements();
        this.attachEventListeners();
        this.loadHistory();
        this.setupSliders();
    }

    /**
     * Initialize DOM elements
     */
    initializeElements() {
        this.genreSelect = document.getElementById('genre');
        this.tempoSlider = document.getElementById('tempo');
        this.tempoValue = document.getElementById('tempo-value');
        this.durationSlider = document.getElementById('duration');
        this.durationValue = document.getElementById('duration-value');
        this.keySelect = document.getElementById('key');
        this.scaleSelect = document.getElementById('scale');
        this.complexitySlider = document.getElementById('complexity');
        this.complexityValue = document.getElementById('complexity-value');
        this.generateBtn = document.getElementById('generate-btn');
        this.downloadBtn = document.getElementById('download-btn');
        this.regenerateBtn = document.getElementById('regenerate-btn');
        this.statusMessage = document.getElementById('status-message');
        this.errorMessage = document.getElementById('error-message');
        this.loadingSpinner = document.getElementById('loading-spinner');
        this.playerContainer = document.getElementById('player-container');
        this.emptyState = document.getElementById('empty-state');
        this.audioPlayer = document.getElementById('audio-player');
        this.musicInfo = document.getElementById('music-info');
        this.historyContainer = document.getElementById('history-container');
    }

    /**
     * Attach event listeners
     */
    attachEventListeners() {
        this.generateBtn.addEventListener('click', () => this.handleGenerate());
        this.downloadBtn.addEventListener('click', () => this.handleDownload());
        this.regenerateBtn.addEventListener('click', () => this.handleGenerate());
    }

    /**
     * Setup slider listeners
     */
    setupSliders() {
        this.tempoSlider.addEventListener('input', () => {
            this.tempoValue.textContent = this.tempoSlider.value;
        });

        this.durationSlider.addEventListener('input', () => {
            this.durationValue.textContent = this.durationSlider.value;
        });

        this.complexitySlider.addEventListener('input', () => {
            this.complexityValue.textContent = this.complexitySlider.value;
        });
    }

    /**
     * Generate unique user ID
     */
    generateUserId() {
        let userId = localStorage.getItem('musicUserId');
        if (!userId) {
            userId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('musicUserId', userId);
        }
        return userId;
    }

    /**
     * Validate parameters
     */
    validateParameters() {
        const tempo = parseInt(this.tempoSlider.value);
        const duration = parseInt(this.durationSlider.value);
        const complexity = parseInt(this.complexitySlider.value);

        if (tempo < 40 || tempo > 300) {
            this.showError('Tempo must be between 40 and 300 BPM');
            return false;
        }

        if (duration < 5 || duration > 300) {
            this.showError('Duration must be between 5 and 300 seconds');
            return false;
        }

        if (complexity < 1 || complexity > 10) {
            this.showError('Complexity must be between 1 and 10');
            return false;
        }

        return true;
    }

    /**
     * Handle generate music
     */
    async handleGenerate() {
        try {
            // Validate parameters
            if (!this.validateParameters()) {
                return;
            }

            // Show loading state
            this.setLoading(true);
            this.clearMessages();

            // Prepare request data
            const data = {
                genre: this.genreSelect.value,
                tempo: parseInt(this.tempoSlider.value),
                duration: parseInt(this.durationSlider.value),
                key: this.keySelect.value,
                scale: this.scaleSelect.value,
                complexity: parseInt(this.complexitySlider.value),
                user_id: this.userId
            };

            // Make API request
            const response = await fetch(`${this.apiBaseUrl}/generate`, {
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
                this.currentMidiData = result.midi_data;
                this.displayMusic(result);
                this.showStatus('Music generated successfully!');
                this.loadHistory();
            } else {
                throw new Error(result.error || 'Generation failed');
            }
        } catch (error) {
            console.error('Generation error:', error);
            this.showError(error.message || 'Failed to generate music');
        } finally {
            this.setLoading(false);
        }
    }

    /**
     * Display generated music
     */
    displayMusic(result) {
        // Hide empty state
        this.emptyState.style.display = 'none';
        this.playerContainer.style.display = 'flex';

        // Update music info
        this.musicInfo.innerHTML = `
            <strong>Genre:</strong> ${result.genre}<br>
            <strong>Tempo:</strong> ${result.tempo} BPM<br>
            <strong>Duration:</strong> ${result.duration} seconds<br>
            <strong>Key:</strong> ${result.key}<br>
            <strong>Scale:</strong> ${result.scale}<br>
            <strong>Complexity:</strong> ${result.complexity}/10
        `;

        // Create audio blob from MIDI data
        this.createAudioFromMIDI(result.midi_data);
    }

    /**
     * Create audio from MIDI data
     */
    createAudioFromMIDI(midiBase64) {
        try {
            // Decode base64 MIDI data
            const binaryString = atob(midiBase64);
            const bytes = new Uint8Array(binaryString.length);
            for (let i = 0; i < binaryString.length; i++) {
                bytes[i] = binaryString.charCodeAt(i);
            }

            // Create blob from MIDI data
            const blob = new Blob([bytes], { type: 'audio/midi' });
            const url = URL.createObjectURL(blob);

            // Note: Direct MIDI playback in browser is limited
            // In production, you would convert MIDI to audio using a library like ToneJS or MusyngJS
            console.log('MIDI file created:', url);
            
            // For now, show a message about MIDI file
            this.showStatus('MIDI file generated. Use the download button to save it.');
        } catch (error) {
            console.error('Audio creation error:', error);
            this.showError('Failed to create audio file');
        }
    }

    /**
     * Handle download
     */
    handleDownload() {
        try {
            if (!this.currentMidiData) {
                this.showError('No music to download');
                return;
            }

            // Decode base64 MIDI data
            const binaryString = atob(this.currentMidiData);
            const bytes = new Uint8Array(binaryString.length);
            for (let i = 0; i < binaryString.length; i++) {
                bytes[i] = binaryString.charCodeAt(i);
            }

            // Create blob and download
            const blob = new Blob([bytes], { type: 'audio/midi' });
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `music_${Date.now()}.mid`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            URL.revokeObjectURL(url);

            this.showStatus('MIDI file downloaded successfully!');
        } catch (error) {
            console.error('Download error:', error);
            this.showError('Failed to download file');
        }
    }

    /**
     * Load music history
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
                this.historyContainer.innerHTML = '<p class="empty-message">No music generated yet.</p>';
            }
        } catch (error) {
            console.error('Load history error:', error);
            this.historyContainer.innerHTML = '<p class="empty-message">Failed to load history</p>';
        }
    }

    /**
     * Display music history
     */
    displayHistory(history) {
        this.historyContainer.innerHTML = '';

        history.forEach((item) => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';

            const headerDiv = document.createElement('div');
            headerDiv.className = 'history-item-header';

            const genreSpan = document.createElement('span');
            genreSpan.className = 'history-item-genre';
            genreSpan.textContent = item.genre.toUpperCase();

            const dateSpan = document.createElement('span');
            dateSpan.className = 'history-item-date';
            dateSpan.textContent = this.formatDate(item.created_at);

            headerDiv.appendChild(genreSpan);
            headerDiv.appendChild(dateSpan);

            const detailsDiv = document.createElement('div');
            detailsDiv.className = 'history-item-text';
            detailsDiv.innerHTML = `
                <strong>Tempo:</strong> ${item.tempo} BPM<br>
                <strong>Duration:</strong> ${item.duration}s<br>
                <strong>Key:</strong> ${item.key} ${item.scale}
            `;

            historyItem.appendChild(headerDiv);
            historyItem.appendChild(detailsDiv);

            historyItem.addEventListener('click', () => {
                this.genreSelect.value = item.genre;
                this.tempoSlider.value = item.tempo;
                this.tempoValue.textContent = item.tempo;
                this.durationSlider.value = item.duration;
                this.durationValue.textContent = item.duration;
                this.keySelect.value = item.key;
                this.scaleSelect.value = item.scale;
                this.complexitySlider.value = item.complexity;
                this.complexityValue.textContent = item.complexity;
                window.scrollTo({ top: 0, behavior: 'smooth' });
            });

            this.historyContainer.appendChild(historyItem);
        });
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
            this.generateBtn.disabled = true;
        } else {
            this.loadingSpinner.style.display = 'none';
            this.generateBtn.disabled = false;
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    try {
        window.musicGeneratorApp = new MusicGeneratorApp();
        console.log('Music generator app initialized successfully');
    } catch (error) {
        console.error('Failed to initialize music generator app:', error);
        alert('Failed to initialize the application. Please refresh the page.');
    }
});
