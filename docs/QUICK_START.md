# Quick Start Guide

## Secure LAN Master-Slave Encrypted Communication System

### Prerequisites Checklist

- [ ] Python 3.10 or higher installed
- [ ] Windows/Linux/MacOS system
- [ ] Access to a Local Area Network (LAN)
- [ ] Static IP addresses configured (recommended)
- [ ] Admin/sudo privileges (for network configuration)

---

## 🚀 Installation Steps

### Step 1: Navigate to Project Directory

```bash
cd c:\Projects\my_app_v9
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected installation time:** 2-3 minutes

### Step 4: Configure Environment

Copy and edit the environment files:

```bash
copy .env.example .env.master
copy .env.example .env.slave
```

**Edit `.env.master`:**
```bash
NODE_TYPE=master
NODE_ID=master-node-001
HOST=0.0.0.0
PORT=8443
SUBNET=192.168.1.0/24

# Change these for security!
SECRET_KEY=your-random-secret-key-here
JWT_SECRET_KEY=your-random-jwt-key-here
DATABASE_ENCRYPTION_KEY=your-random-db-key-here
```

**Edit `.env.slave`:**
```bash
NODE_TYPE=slave
NODE_ID=slave-node-001
MASTER_HOST=192.168.1.1
MASTER_PORT=8443
```

### Step 5: Generate SSL Certificates

Create the certificate generation script:

```bash
# You'll need to implement this next
python scripts/certificate_generation/generate_ca.py
```

For now, TLS can be disabled for testing:
```bash
# In .env.master and .env.slave
TLS_ENABLED=false
```

### Step 6: Initialize Database

```bash
# Navigate to master node directory
cd master_node

# Initialize database (to be implemented)
python app/database/init_db.py
```

---

## 🏃 Running the System

### Option 1: Development Mode (Recommended for Testing)

**Terminal 1 - Start Master Node:**
```bash
cd master_node
python main.py
```

Expected output:
```
============================================================
MASTER NODE - SECURE LAN COMMUNICATION SYSTEM
============================================================
✓ Directory verified: master_node/storage/encrypted_files
✓ Directory verified: master_node/storage/certificates
✓ Directory verified: master_node/logs
✓ Directory verified: database/master
✓ Node Type: MASTER
✓ Node ID: master-node-001
✓ Listening on: 0.0.0.0:8443
✓ Subnet: 192.168.1.0/24
============================================================
🚀 Starting Master Node Server...
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8443
```

**Terminal 2 - Start Slave Node:**
```bash
cd slave_node
python main.py
```

### Option 2: Production Mode

**Windows (PowerShell):**
```powershell
# Master Node
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd master_node; python main.py"

# Slave Node
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd slave_node; python main.py"
```

**Linux (systemd service):**
```bash
sudo systemctl start secure-lan-master
sudo systemctl start secure-lan-slave
```

---

## 🔍 Verification

### Check Master Node

Open browser or use curl:
```bash
curl http://localhost:8443/health
```

Expected response:
```json
{
  "status": "healthy",
  "node_type": "master",
  "node_id": "master-node-001",
  "version": "1.0.0"
}
```

### Check Network Connectivity

From slave machine:
```bash
ping 192.168.1.1
curl http://192.168.1.1:8443/health
```

---

## 📊 Testing the System

### Test Encryption Modules

```bash
# Test RSA encryption
python shared/crypto/rsa/rsa_manager.py

# Test AES encryption
python shared/crypto/aes/aes_manager.py

# Test hybrid encryption
python shared/crypto/hybrid_encryption.py
```

Expected output from hybrid encryption test:
```
============================================================
HYBRID ENCRYPTION DEMO - Master-Slave Architecture
============================================================

[1] Slave1 <-> Master Key Exchange
✓ Session keys exchanged

[2] Slave2 <-> Master Key Exchange
✓ Session keys exchanged

[3] Slave1 -> Master -> Slave2 Message Flow
Original: {'text': 'Hello Slave2 from Slave1!', 'type': 'chat'}
Encrypted by Slave1: eyJjaXBoZXJ0ZXh0IjogIm...
Re-encrypted by Master: eyJjaXBoZXJ0ZXh0IjogIm...
Decrypted by Slave2: {'text': 'Hello Slave2 from Slave1!', 'type': 'chat'}

============================================================
✅ Multi-layer encryption successful!
============================================================
```

---

## 🌐 Accessing the System

### Master Node Dashboard
```
http://192.168.1.1:8443/
http://192.168.1.1:8443/api/docs  (API documentation - if DEBUG=true)
```

### Slave Node Interface
```
http://localhost:8080/  (when slave frontend is implemented)
```

---

## 🔧 Common Issues & Solutions

### Issue 1: Port Already in Use
```
Error: Address already in use
```

**Solution:**
```bash
# Windows
netstat -ano | findstr :8443
taskkill /PID <PID> /F

# Linux
lsof -i :8443
kill -9 <PID>
```

### Issue 2: Module Not Found
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Issue 3: Permission Denied (Linux/Mac)
```
PermissionError: [Errno 13] Permission denied
```

**Solution:**
```bash
# Don't run as root unless necessary
# For ports < 1024, use higher port or:
sudo setcap 'cap_net_bind_service=+ep' $(which python3)
```

### Issue 4: Cannot Connect from Another Machine
```
Connection refused
```

**Checklist:**
- [ ] Master node is running
- [ ] Firewall allows port 8443
- [ ] Both machines on same subnet
- [ ] Correct IP address in slave config

**Windows Firewall:**
```powershell
New-NetFirewallRule -DisplayName "Secure LAN Master" -Direction Inbound -LocalPort 8443 -Protocol TCP -Action Allow
```

**Linux Firewall:**
```bash
sudo ufw allow 8443/tcp
```

---

## 📝 Next Steps

Once basic system is running:

1. **Implement Database Models**
   ```bash
   # Edit: master_node/app/models/*.py
   ```

2. **Create API Routes**
   ```bash
   # Edit: master_node/app/api/routes/*.py
   ```

3. **Build Frontend UI**
   ```bash
   # Edit: slave_node/frontend/**
   ```

4. **Add Chat Functionality**
   ```bash
   # Implement WebSocket handlers
   ```

5. **Implement File Upload/Viewing**
   ```bash
   # File encryption and streaming
   ```

6. **Set Up Certificate Authority**
   ```bash
   # Generate and distribute certificates
   ```

7. **Enable Intrusion Detection**
   ```bash
   # Implement IDS modules
   ```

---

## 🧪 Development Workflow

### Daily Development Cycle

1. **Start Development Servers**
   ```bash
   # Terminal 1
   cd master_node
   python main.py

   # Terminal 2
   cd slave_node
   python main.py
   ```

2. **Make Code Changes**
   - Edit files in `master_node/` or `slave_node/`
   - Changes auto-reload if `RELOAD=true` in .env

3. **Run Tests**
   ```bash
   pytest tests/unit/
   pytest tests/integration/
   ```

4. **Check Logs**
   ```bash
   tail -f master_node/logs/system/app.log
   tail -f master_node/logs/security/security.log
   ```

---

## 📞 Support

For issues or questions:

1. Check documentation in `docs/`
2. Review logs in `master_node/logs/`
3. Run diagnostic tests
4. Check GitHub issues (if applicable)

---

## ✅ Verification Checklist

Before proceeding to implementation:

- [ ] Project structure created (all folders exist)
- [ ] Virtual environment activated
- [ ] All dependencies installed successfully
- [ ] Environment files configured
- [ ] Master node starts without errors
- [ ] Health endpoint returns success
- [ ] Encryption tests pass
- [ ] Network connectivity verified
- [ ] Firewall rules configured

---

**Estimated Setup Time:** 15-20 minutes  
**Difficulty Level:** Intermediate  
**Prerequisites Knowledge:** Python, Networking basics, Command Line

**Ready to build something amazing! 🚀**
