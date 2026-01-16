/**
 * Login page functionality
 */

document.addEventListener('DOMContentLoaded', async () => {
    console.log('[SYSTEM] Login page initialized');
    
    // Generate device ID
    const deviceId = generateDeviceId();
    document.getElementById('deviceId').value = deviceId;
    
    // Generate RSA key pair
    console.log('[CRYPTO] Generating RSA key pair...');
    try {
        await encryption.generateRSAKeyPair();
        console.log('[CRYPTO] RSA key pair generated successfully');
    } catch (error) {
        showStatus('Failed to generate encryption keys', 'error');
    }
    
    // Certificate file input
    const certInput = document.getElementById('certificate');
    const certFileName = document.getElementById('certFileName');
    
    certInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            certFileName.textContent = e.target.files[0].name;
            certFileName.style.color = 'var(--success-color)';
        } else {
            certFileName.textContent = 'No file selected';
            certFileName.style.color = 'var(--text-muted)';
        }
    });
    
    // Form submission
    const loginForm = document.getElementById('loginForm');
    console.log('[DEBUG] Login form element:', loginForm);
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
        console.log('[DEBUG] Submit event listener attached');
        
        // Also add click handler to button for debugging
        const submitBtn = loginForm.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.addEventListener('click', (e) => {
                console.log('[DEBUG] Submit button clicked');
                const username = document.getElementById('username').value;
                const password = document.getElementById('password').value;
                console.log('[DEBUG] Username filled:', username ? 'YES' : 'NO');
                console.log('[DEBUG] Password filled:', password ? 'YES' : 'NO');
            });
        }
    } else {
        console.error('[ERROR] Login form not found!');
    }
    
    // Get master node info
    getMasterNodeInfo();
});

/**
 * Handle login form submission
 */
async function handleLogin(e) {
    e.preventDefault();
    console.log('[AUTH] ===== FORM SUBMITTED =====');
    console.log('[AUTH] Event:', e);
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const deviceId = document.getElementById('deviceId').value;
    const certFile = document.getElementById('certificate').files[0];
    
    console.log('[AUTH] Username:', username);
    console.log('[AUTH] Password:', password ? '***' : 'EMPTY');
    console.log('[AUTH] Device ID:', deviceId);
    
    if (!username || !password) {
        console.error('[AUTH] Missing credentials!');
        showStatus('Username and password required', 'error');
        return;
    }
    
    console.log('[AUTH] Initiating authentication...');
    showStatus('Authenticating...', 'info');
    
    try {
        // Export public key
        const publicKey = await encryption.exportPublicKey();
        
        // Read certificate if provided
        let certificate = null;
        if (certFile) {
            certificate = await readFileAsText(certFile);
        }
        
        // Prepare login data (send plain password, backend will verify)
        const loginData = {
            username: username,
            password_hash: password,  // Send plain password, backend verifies with bcrypt
            device_id: deviceId,
            public_key: publicKey,
            certificate: certificate,
            timestamp: Date.now()
        };
        
        console.log('[AUTH] Sending authentication request...');
        
        // Send to master server
        const response = await fetch('http://localhost:8443/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(loginData)
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('[AUTH] ===== AUTHENTICATION SUCCESSFUL =====');
            console.log('[AUTH] Response data:', data);
            
            // Store session token in both localStorage and sessionStorage
            localStorage.setItem('session_token', data.session_token);
            localStorage.setItem('node_id', data.node_id);
            localStorage.setItem('device_id', deviceId);
            
            sessionStorage.setItem('sessionToken', data.session_token);
            sessionStorage.setItem('userId', data.user_id);
            sessionStorage.setItem('username', username);
            sessionStorage.setItem('deviceId', deviceId);
            console.log('[AUTH] Session data stored');
            
            // Import master's public key
            if (data.master_public_key) {
                await encryption.importPublicKey(data.master_public_key);
                console.log('[CRYPTO] Master public key imported');
            }
            
            // Decrypt session key
            if (data.session_key_encrypted) {
                await encryption.decryptSessionKey(data.session_key_encrypted);
                console.log('[CRYPTO] Session key established');
            }
            
            showStatus('Authentication successful! Redirecting...', 'success');
            console.log('[AUTH] Redirecting to dashboard...');
            
            // Immediate redirect
            window.location.href = 'dashboard.html';
            console.log('[AUTH] Redirect command executed');
            
        } else {
            const error = await response.json();
            console.error('[AUTH] Authentication failed:', error);
            showStatus(error.message || 'Authentication failed', 'error');
        }
        
    } catch (error) {
        console.error('[AUTH] Error during authentication:', error);
        showStatus('Connection error. Please check master node.', 'error');
    }
}

/**
 * Generate unique device ID
 */
function generateDeviceId() {
    const timestamp = Date.now().toString(36);
    const random = Math.random().toString(36).substring(2, 15);
    return `device-${timestamp}-${random}`;
}

/**
 * Read file as text
 */
function readFileAsText(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = reject;
        reader.readAsText(file);
    });
}

/**
 * Show status message
 */
function showStatus(message, type = 'info') {
    const statusDiv = document.getElementById('statusMessage');
    statusDiv.textContent = message;
    statusDiv.className = `status-message ${type}`;
    statusDiv.style.display = 'block';
    
    // Add to terminal output
    const output = document.querySelector('.terminal-output');
    const statusLine = document.createElement('p');
    
    let icon = '[i]';
    let colorClass = 'info';
    
    if (type === 'success') {
        icon = '[✓]';
        colorClass = 'success';
    } else if (type === 'error') {
        icon = '[✗]';
        colorClass = 'error';
    } else if (type === 'warning') {
        icon = '[!]';
        colorClass = 'warning';
    }
    
    statusLine.innerHTML = `<span class="${colorClass}">${icon}</span> ${message}`;
    output.appendChild(statusLine);
    
    // Scroll to bottom
    output.scrollTop = output.scrollHeight;
}

/**
 * Get master node information
 */
async function getMasterNodeInfo() {
    try {
        const response = await fetch('http://localhost:8443/health');
        if (response.ok) {
            const data = await response.json();
            console.log('[SYSTEM] Master node info:', data);
            // Update display if needed
        }
    } catch (error) {
        console.warn('[SYSTEM] Could not reach master node');
    }
}
