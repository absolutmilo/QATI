// QATI Web Interface - Main Application Logic
const API_BASE = window.location.origin;
const AGENT_ID = 'QATI';

class QATIApp {
    constructor() {
        this.currentSessionId = this.generateSessionId();
        this.sessions = [];
        this.currentMode = 'general';
        this.totalTokensSaved = 0;

        this.initializeElements();
        this.attachEventListeners();
        this.loadSessions();
    }

    initializeElements() {
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.messagesContainer = document.getElementById('messagesContainer');
        this.sessionsList = document.getElementById('sessionsList');
        this.panelContent = document.getElementById('panelContent');
        this.currentModeEl = document.getElementById('currentMode');
        this.tokensSavedEl = document.getElementById('tokensSaved');
    }

    attachEventListeners() {
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        document.getElementById('newSessionBtn').addEventListener('click', () => this.createNewSession());
        document.getElementById('clearChatBtn').addEventListener('click', () => this.clearChat());
        document.getElementById('healthCheckBtn').addEventListener('click', () => this.checkHealth());

        // Auto-resize textarea
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = this.messageInput.scrollHeight + 'px';
        });
    }

    generateSessionId() {
        return 'session-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);
    }

    loadSessions() {
        const savedSessions = localStorage.getItem('qati_sessions');
        if (savedSessions) {
            this.sessions = JSON.parse(savedSessions);
            this.renderSessions();
        } else {
            this.createNewSession();
        }
    }

    saveSessions() {
        localStorage.setItem('qati_sessions', JSON.stringify(this.sessions));
    }

    createNewSession() {
        const session = {
            id: this.generateSessionId(),
            name: `Sesión ${this.sessions.length + 1}`,
            createdAt: new Date().toISOString(),
            messages: []
        };

        this.sessions.unshift(session);
        this.currentSessionId = session.id;
        this.saveSessions();
        this.renderSessions();
        this.clearChat();
    }

    renderSessions() {
        this.sessionsList.innerHTML = this.sessions.map(session => `
            <div class="session-item ${session.id === this.currentSessionId ? 'active' : ''}" 
                 data-session-id="${session.id}">
                <div style="font-size: 0.875rem; font-weight: 500;">${session.name}</div>
                <div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 0.25rem;">
                    ${new Date(session.createdAt).toLocaleDateString()}
                </div>
            </div>
        `).join('');

        // Attach click handlers
        document.querySelectorAll('.session-item').forEach(item => {
            item.addEventListener('click', () => {
                this.currentSessionId = item.dataset.sessionId;
                this.renderSessions();
                this.loadSessionMessages();
            });
        });
    }

    loadSessionMessages() {
        const session = this.sessions.find(s => s.id === this.currentSessionId);
        if (session && session.messages) {
            this.clearChat();
            session.messages.forEach(msg => {
                this.addMessage(msg.role, msg.content, msg.metadata);
            });
        }
    }

    clearChat() {
        this.messagesContainer.innerHTML = '';
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // Add user message
        this.addMessage('user', message);
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';

        // Disable input
        this.sendBtn.disabled = true;
        this.messageInput.disabled = true;

        // Add loading message
        const loadingId = this.addMessage('agent', '', { loading: true });

        try {
            const modeSelect = document.getElementById('modeSelect');
            const selectedMode = modeSelect ? modeSelect.value : null;

            const response = await fetch(`${API_BASE}/api/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: message,
                    mode: selectedMode === 'auto' ? null : selectedMode,
                    session_id: this.currentSessionId
                })
            });

            if (!response.ok) throw new Error('API request failed');

            const data = await response.json();

            // Remove loading message
            document.getElementById(loadingId)?.remove();

            // Add agent response
            const content = data.content || 'No response';
            const metadata = {
                mode: data.mode,
                tokensSaved: data.tokens_saved,
                kbUsed: data.kb_used,
                session_id: data.session_id,
                //en evaluacion
                tools: data.tools_used
            };

            this.addMessage('agent', content, metadata);

            // Update stats
            if (data.mode) {
                this.currentMode = data.mode;
                this.currentModeEl.textContent = data.mode;
            }
            if (data.tokens_saved) {
                this.totalTokensSaved += data.tokens_saved;
                this.tokensSavedEl.textContent = this.totalTokensSaved;
            }

            // Show tool calls in right panel
            if (data.tools_used && data.tools_used.length > 0) {
                this.showToolCalls(data.tools_used);
            }

            // Save to session
            this.saveMessageToSession('user', message);
            this.saveMessageToSession('agent', content, metadata);

        } catch (error) {
            document.getElementById(loadingId)?.remove();
            this.addMessage('agent', `Error: ${error.message}`, { error: true });
        } finally {
            this.sendBtn.disabled = false;
            this.messageInput.disabled = false;
            this.messageInput.focus();
        }
    }

    addMessage(role, content, metadata = {}) {
        const messageId = 'msg-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);
        const time = new Date().toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        messageDiv.id = messageId;

        let contentHTML = '';
        if (metadata.loading) {
            contentHTML = '<div class="loading"></div>';
        } else {
            contentHTML = this.formatContent(content);
        }

        messageDiv.innerHTML = `
            <div class="message-avatar">${role === 'user' ? 'U' : 'Q'}</div>
            <div class="message-content">
                <div class="message-header">
                    <span class="message-author">${role === 'user' ? 'Tú' : 'QATI'}</span>
                    <span class="message-time">${time}</span>
                    ${metadata.mode ? `<span class="badge">${metadata.mode}</span>` : ''}
                </div>
                <div class="message-text">${contentHTML}</div>
                ${metadata.kbUsed ? '<div class="kb-badge">📚 Knowledge Base utilizada</div>' : ''}
            </div>
        `;

        this.messagesContainer.appendChild(messageDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

        return messageId;
    }

    formatContent(content) {
        // Simple markdown-like formatting
        let formatted = content
            .replace(/```(\w+)?\n([\s\S]+?)```/g, '<pre><code>$2</code></pre>')
            .replace(/`([^`]+)`/g, '<code>$1</code>')
            .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
            .replace(/\*([^*]+)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');

        return formatted;
    }

    showToolCalls(tools) {
        this.panelContent.innerHTML = tools.map(tool => `
            <div class="tool-call">
                <div class="tool-call-header">
                    <span>🔧</span>
                    <span class="tool-call-name">${tool.name}</span>
                </div>
                <div class="tool-call-result">${JSON.stringify(tool.result, null, 2)}</div>
            </div>
        `).join('');
    }

    saveMessageToSession(role, content, metadata = {}) {
        const session = this.sessions.find(s => s.id === this.currentSessionId);
        if (session) {
            session.messages = session.messages || [];
            session.messages.push({ role, content, metadata, timestamp: new Date().toISOString() });
            this.saveSessions();
        }
    }

    async checkHealth() {
        try {
            const response = await fetch(`${API_BASE}/api/v1/health`);
            const data = await response.json();

            this.addMessage('agent', `
                **Estado del Sistema**
                
                - Estado general: ${data.status}
                - Base de datos: ${data.database}
                - Ollama: ${data.ollama}
            `, { system: true });
        } catch (error) {
            this.addMessage('agent', `Error al verificar salud: ${error.message}`, { error: true });
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.qatiApp = new QATIApp();
});
