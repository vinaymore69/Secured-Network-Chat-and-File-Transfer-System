/**
 * Dashboard JavaScript - SecureLAN Chat & File Sharing
 * Handles real-time messaging, encryption, and file management
 */

// Backend API URL
const API_BASE_URL = 'http://localhost:8443';

// State management
const state = {
    user: null,
    currentChat: null,
    chatType: null, // 'user' or 'group'
    messages: {},
    users: [],
    groups: [],
    files: [],
    socket: null,
    sessionToken: null,
    encryptionManager: null
};

// Initialize application
document.addEventListener('DOMContentLoaded', async () => {
    console.log('[Dashboard] Initializing...');
    
    // Check if user is logged in
    const sessionToken = sessionStorage.getItem('sessionToken');
    const userId = parseInt(sessionStorage.getItem('userId'));
    const username = sessionStorage.getItem('username');
    const deviceId = sessionStorage.getItem('deviceId');
    
    if (!sessionToken || !username || !userId) {
        console.log('[Dashboard] No session, redirecting to login');
        window.location.href = './login.html';
        return;
    }
    
    state.sessionToken = sessionToken;
    state.user = { id: userId, username, deviceId };
    
    // Initialize encryption
    state.encryptionManager = new EncryptionManager();
    
    // Update UI
    document.getElementById('currentUser').textContent = username;
    document.getElementById('footerUsername').textContent = username;
    
    // Set up event listeners
    setupEventListeners();
    
    // Load data
    await loadUsers();
    await loadGroups();
    await loadFiles();
    
    // Connect to WebSocket (when implemented)
    connectWebSocket();
    
    // Start auto-refresh for messages
    startMessageRefresh();
    
    // Update connection status
    updateConnectionStatus(true);
});

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // Chat input
    const messageInput = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey && messageInput.value.trim()) {
            sendMessage();
        }
    });
    
    sendBtn.addEventListener('click', sendMessage);
    
    // Logout
    document.getElementById('logoutBtn').addEventListener('click', logout);
    
    // Create Group
    document.getElementById('createGroupBtn').addEventListener('click', showCreateGroupModal);
    
    // File upload
    document.getElementById('uploadFileBtn').addEventListener('click', () => {
        document.getElementById('uploadModal').classList.remove('hidden');
    });
    
    // File drop zone
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    
    dropZone.addEventListener('click', () => fileInput.click());
    
    fileInput.addEventListener('change', (e) => {
        const files = Array.from(e.target.files);
        displayFilePreview(files);
    });
    
    // Drag and drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.opacity = '0.8';
    });
    
    dropZone.addEventListener('dragleave', () => {
        dropZone.style.opacity = '1';
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.opacity = '1';
        const files = Array.from(e.dataTransfer.files);
        displayFilePreview(files);
    });
    
    // Upload confirm
    document.getElementById('uploadConfirmBtn').addEventListener('click', uploadFiles);
}

/**
 * Load users from server
 */
async function loadUsers() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/users`, {
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to load users: ${response.status}`);
        }
        
        const data = await response.json();
        state.users = data.users || [];
        
        displayUsers();
    } catch (error) {
        console.error('[Dashboard] Error loading users:', error);
        showError('Failed to load users');
    }
}

/**
 * Display users in sidebar
 */
function displayUsers() {
    const usersList = document.getElementById('usersList');
    
    if (state.users.length === 0) {
        usersList.innerHTML = '<div class="loading">No users available</div>';
        return;
    }
    
    usersList.innerHTML = state.users
        .filter(u => u.username !== state.user.username)
        .map(user => `
            <div class="user-item" onclick="selectUser('${user.username}', ${user.id})">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>${user.username}</span>
                    <span class="user-status ${user.is_active ? 'online' : ''}"></span>
                </div>
                <div style="font-size: 10px; color: #888; margin-top: 5px;">
                    ID: ${user.device_id.substring(0, 8)}...
                </div>
            </div>
        `)
        .join('');
}

/**
 * Select a user to chat with
 */
function selectUser(username, userId) {
    console.log('[Dashboard] Selected user:', username, 'ID:', userId);
    state.currentChat = { username, userId };
    state.chatType = 'user';
    
    // Update UI
    const messageInput = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    
    messageInput.disabled = false;
    sendBtn.disabled = false;
    
    document.getElementById('chatTitle').textContent = `Chat with ${username}`;
    
    // Clear active states
    document.querySelectorAll('.user-item, .group-item').forEach(el => {
        el.classList.remove('active');
    });
    event.target.closest('.user-item').classList.add('active');
    
    // Load messages
    loadMessages(userId);
}

/**
 * Load messages for selected user
 */
async function loadMessages(userId) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/messages/${userId}`, {
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to load messages: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('[Dashboard] Messages loaded:', data);
        state.messages[userId] = data.messages || [];
        console.log('[Dashboard] Stored messages:', state.messages[userId]);
        
        displayMessages(userId);
    } catch (error) {
        console.error('[Dashboard] Error loading messages:', error);
        showError('Failed to load messages');
    }
}

/**
 * Display messages in chat area
 */
function displayMessages(userId) {
    const chatMessages = document.getElementById('chatMessages');
    const messages = state.messages[userId] || [];
    
    console.log('[Dashboard] Displaying', messages.length, 'messages for user', userId);
    
    if (messages.length === 0) {
        chatMessages.innerHTML = `
            <div class="system-message">
                <span class="timestamp">SYSTEM</span>
                <span class="message-text">No messages yet. Start the conversation!</span>
            </div>
        `;
        return;
    }
    
    chatMessages.innerHTML = messages
        .map(msg => {
            const isOwn = msg.sender_id === state.user.id;
            const timestamp = msg.timestamp || msg.created_at;
            const time = timestamp ? new Date(timestamp).toLocaleTimeString() : 'Unknown time';
            const sender = msg.sender_username || 'Unknown';
            
            console.log('[DEBUG] Full Message:', msg);
            console.log('[DEBUG] Parsed:', { id: msg.id, sender_id: msg.sender_id, sender_username: msg.sender_username, timestamp, time, isOwn });
            
            return `
                <div class="message ${isOwn ? 'own' : 'other'}">
                    <div class="message-header">
                        <span class="message-sender">${sender}</span>
                        <span class="message-time">${time}</span>
                    </div>
                    <div class="message-text">${escapeHtml(msg.content)}</div>
                </div>
            `;
        })
        .join('');
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Send encrypted message
 */
async function sendMessage() {
    if (!state.currentChat) {
        showError('Select a user or group to chat with');
        return;
    }
    
    const messageInput = document.getElementById('messageInput');
    const content = messageInput.value.trim();
    
    if (!content) {
        return;
    }
    
    try {
        if (state.chatType === 'group') {
            await sendGroupMessage(content);
        } else {
            await sendUserMessage(content);
        }
        
        // Clear input
        messageInput.value = '';
    } catch (error) {
        console.error('[Dashboard] Error sending message:', error);
        showError('Failed to send message');
    }
}

/**
 * Send message to user
 */
async function sendUserMessage(content) {
    // Create message payload
    const payload = {
        recipient_id: state.currentChat.userId,
        content: content,
        timestamp: new Date().toISOString()
    };
    
    // TODO: Encrypt message with recipient's public key
    // For now, send unencrypted
    
    const response = await fetch(`${API_BASE_URL}/api/messages`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${state.sessionToken}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });
    
    if (!response.ok) {
        throw new Error(`Failed to send message: ${response.status}`);
    }
    
    // Reload messages
    await loadMessages(state.currentChat.userId);
}

/**
 * Send message to group
 */
async function sendGroupMessage(content) {
    const payload = {
        group_id: state.currentChat.groupId,
        content: content
    };
    
    const response = await fetch(`${API_BASE_URL}/api/messages/group`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${state.sessionToken}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });
    
    if (!response.ok) {
        throw new Error(`Failed to send group message: ${response.status}`);
    }
    
    // Reload messages
    await loadGroupMessages(state.currentChat.groupId);
}

/**
 * Load groups from server
 */
async function loadGroups() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/groups`, {
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to load groups: ${response.status}`);
        }
        
        const data = await response.json();
        state.groups = data.groups || [];
        
        displayGroups();
    } catch (error) {
        console.error('[Dashboard] Error loading groups:', error);
        const groupsList = document.getElementById('groupsList');
        groupsList.innerHTML = '<div class="loading error">Failed to load groups</div>';
    }
}

/**
 * Display groups in sidebar
 */
function displayGroups() {
    const groupsList = document.getElementById('groupsList');
    
    if (!state.groups || state.groups.length === 0) {
        groupsList.innerHTML = '<div class="loading">No groups yet</div>';
        return;
    }
    
    groupsList.innerHTML = state.groups
        .map(group => `
            <div class="group-item" onclick="selectGroup('${group.name}', ${group.id})">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>${group.name}</span>
                    <span style="font-size: 10px; color: #888;">${group.member_count || 0} members</span>
                </div>
                <div style="font-size: 10px; color: #888; margin-top: 5px;">
                    ${group.description || 'No description'}
                </div>
            </div>
        `)
        .join('');
}

/**
 * Select a group to chat with
 */
function selectGroup(groupName, groupId) {
    state.currentChat = { groupName, groupId };
    state.chatType = 'group';
    
    // Update UI
    const messageInput = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    
    messageInput.disabled = false;
    sendBtn.disabled = false;
    
    document.getElementById('chatTitle').textContent = `Group: ${groupName}`;
    
    // Clear active states
    document.querySelectorAll('.user-item, .group-item').forEach(el => {
        el.classList.remove('active');
    });
    event.target.closest('.group-item').classList.add('active');
    
    // Load messages
    loadGroupMessages(groupId);
}

/**
 * Load group messages
 */
async function loadGroupMessages(groupId) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/groups/${groupId}/messages`, {
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to load group messages: ${response.status}`);
        }
        
        const data = await response.json();
        const messages = data.messages || [];
        
        displayGroupMessages(messages);
    } catch (error) {
        console.error('[Dashboard] Error loading group messages:', error);
        showError('Failed to load group messages');
    }
}

/**
 * Display group messages
 */
function displayGroupMessages(messages) {
    const chatMessages = document.getElementById('chatMessages');
    
    if (messages.length === 0) {
        chatMessages.innerHTML = `
            <div class="system-message">
                <span class="timestamp">SYSTEM</span>
                <span class="message-text">No messages yet. Start the conversation!</span>
            </div>
        `;
        return;
    }
    
    chatMessages.innerHTML = messages
        .map(msg => {
            const isOwn = msg.sender_username === state.user.username;
            const time = new Date(msg.timestamp).toLocaleTimeString();
            
            return `
                <div class="message ${isOwn ? 'own' : 'other'}">
                    <div class="message-header">
                        <span class="message-sender">${msg.sender_username}</span>
                        <span class="message-time">${time}</span>
                    </div>
                    <div class="message-text">${escapeHtml(msg.content)}</div>
                </div>
            `;
        })
        .join('');
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Show create group modal
 */
function showCreateGroupModal() {
    const modal = prompt('Create New Group\n\nEnter group name:');
    if (!modal || !modal.trim()) return;
    
    const description = prompt('Enter group description (optional):');
    
    createGroup(modal.trim(), description ? description.trim() : '');
}

/**
 * Create a new group
 */
async function createGroup(name, description) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/groups`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name: name,
                description: description,
                member_ids: [] // Start with just creator
            })
        });
        
        if (!response.ok) {
            throw new Error(`Failed to create group: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('[Dashboard] Group created:', data);
        
        // Reload groups
        await loadGroups();
        
        showSuccess('Group created successfully!');
    } catch (error) {
        console.error('[Dashboard] Error creating group:', error);
        showError('Failed to create group');
    }
}

/**
 * Load files from server
 */
async function loadFiles() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/files`, {
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to load files: ${response.status}`);
        }
        
        const data = await response.json();
        state.files = data.files || [];
        
        displayFiles();
    } catch (error) {
        console.error('[Dashboard] Error loading files:', error);
        showError('Failed to load files');
    }
}

/**
 * Display files in sidebar
 */
function displayFiles() {
    const filesList = document.getElementById('filesList');
    
    if (state.files.length === 0) {
        filesList.innerHTML = '<div class="loading">No files shared</div>';
        return;
    }
    
    filesList.innerHTML = state.files
        .map(file => `
            <div class="file-item">
                <div style="display: flex; justify-content: space-between;">
                    <span>${file.filename}</span>
                </div>
                <div style="font-size: 10px; color: #888; margin-top: 5px;">
                    ${formatFileSize(file.size)} • ${new Date(file.uploaded_at).toLocaleDateString()}
                </div>
                <div style="margin-top: 8px;">
                    <button class="btn-action" style="padding: 5px 10px; font-size: 10px;" onclick="downloadFile(${file.id})">
                        ▼ DOWNLOAD
                    </button>
                </div>
            </div>
        `)
        .join('');
}

/**
 * Display file preview
 */
function displayFilePreview(files) {
    const filePreview = document.getElementById('filePreview');
    
    filePreview.innerHTML = files
        .map(file => `
            <div class="file-preview-item">
                <span>${file.name} (${formatFileSize(file.size)})</span>
                <button onclick="this.parentElement.remove()">✕</button>
            </div>
        `)
        .join('');
}

/**
 * Upload files
 */
async function uploadFiles() {
    const fileInput = document.getElementById('fileInput');
    const files = fileInput.files;
    
    if (files.length === 0) {
        showError('Select files to upload');
        return;
    }
    
    try {
        const formData = new FormData();
        
        for (let file of files) {
            formData.append('files', file);
        }
        
        const response = await fetch(`${API_BASE_URL}/api/files/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`
            },
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Failed to upload files: ${response.status}`);
        }
        
        showSuccess('Files uploaded successfully');
        closeUploadModal();
        
        // Reload files
        await loadFiles();
    } catch (error) {
        console.error('[Dashboard] Error uploading files:', error);
        showError('Failed to upload files');
    }
}

/**
 * Download file
 */
async function downloadFile(fileId) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/files/${fileId}/download`, {
            headers: {
                'Authorization': `Bearer ${state.sessionToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to download file: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'file';
        a.click();
        window.URL.revokeObjectURL(url);
        
        showSuccess('File downloaded');
    } catch (error) {
        console.error('[Dashboard] Error downloading file:', error);
        showError('Failed to download file');
    }
}

/**
 * Connect to WebSocket for real-time updates
 */
function connectWebSocket() {
    // TODO: Implement WebSocket connection
    console.log('[Dashboard] WebSocket connection not yet implemented');
}

/**
 * Update connection status
 */
function updateConnectionStatus(connected) {
    const statusIndicator = document.querySelector('.status-indicator');
    const connectionStatus = document.getElementById('connectionStatus');
    
    if (connected) {
        statusIndicator.classList.add('online');
        connectionStatus.textContent = 'Connected';
    } else {
        statusIndicator.classList.remove('online');
        connectionStatus.textContent = 'Disconnected';
    }
}

/**
 * Close upload modal
 */
function closeUploadModal() {
    document.getElementById('uploadModal').classList.add('hidden');
    document.getElementById('fileInput').value = '';
    document.getElementById('filePreview').innerHTML = '';
}

/**
 * Logout
 */
async function logout() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/auth/logout`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_token: state.sessionToken
            })
        });
        
        if (response.ok) {
            console.log('[Dashboard] Logged out successfully');
        }
    } catch (error) {
        console.error('[Dashboard] Error logging out:', error);
    } finally {
        // Clear session and redirect regardless of API response
        sessionStorage.clear();
        localStorage.clear();
        window.location.href = './login.html';
    }
}

/**
 * Utility functions
 */

function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showError(message) {
    const toast = document.getElementById('errorToast');
    toast.textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

function showSuccess(message) {
    const toast = document.getElementById('successToast');
    toast.textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

/**
 * Auto-refresh messages every 3 seconds
 */
let messageRefreshInterval = null;

function startMessageRefresh() {
    // Refresh messages every 3 seconds if a chat is active
    messageRefreshInterval = setInterval(() => {
        if (state.currentChat && state.currentChat.userId) {
            console.log('[Dashboard] Auto-refresh: Loading messages for user', state.currentChat.userId);
            loadMessages(state.currentChat.userId);
        } else {
            console.log('[Dashboard] Auto-refresh: No active chat');
        }
    }, 3000);
    
    console.log('[Dashboard] Auto-refresh started (every 3 seconds)');
}

function stopMessageRefresh() {
    if (messageRefreshInterval) {
        clearInterval(messageRefreshInterval);
        messageRefreshInterval = null;
        console.log('[Dashboard] Auto-refresh stopped');
    }
}
