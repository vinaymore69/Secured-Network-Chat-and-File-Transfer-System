# System Architecture Documentation

## Secure LAN Master-Slave Encrypted Communication System

### Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Network Layer Design](#network-layer-design)
3. [Security Architecture](#security-architecture)
4. [Component Details](#component-details)
5. [Data Flow](#data-flow)
6. [Encryption Protocol](#encryption-protocol)
7. [Database Schema](#database-schema)
8. [API Specifications](#api-specifications)

---

## 1. Architecture Overview

### 1.1 System Type
- **Architecture Pattern**: Master-Slave (Centralized Authority)
- **Network Topology**: Star Topology
- **Security Model**: Zero-Trust with Trusted Relay
- **Encryption**: Hybrid Cryptosystem (RSA-2048 + AES-256-GCM)

### 1.2 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PHYSICAL LAYER                           │
│  Wi-Fi Router / LAN Switch (192.168.1.0/24)                │
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼────────┐ ┌────▼─────┐ ┌────────▼───────┐
│   Slave Node   │ │  Master  │ │   Slave Node   │
│   (Client A)   │ │   Node   │ │   (Client B)   │
│  192.168.1.10  │ │ (Server) │ │  192.168.1.11  │
│                │ │192.168.1.1│ │                │
└────────────────┘ └──────────┘ └────────────────┘
```

### 1.3 Node Responsibilities

#### Master Node (Central Authority)
- ✅ Authentication & Authorization
- ✅ Certificate Authority (CA)
- ✅ Key Management & Distribution
- ✅ Message Routing & Re-encryption
- ✅ Encrypted File Storage
- ✅ Audit Logging
- ✅ Intrusion Detection
- ✅ User Management

#### Slave Node (Client)
- ✅ Secure Authentication
- ✅ End-to-End Encrypted Chat
- ✅ View-Only Document Streaming
- ✅ File Upload (Encrypted)
- ✅ Certificate Management
- ❌ No Direct Slave-to-Slave Communication
- ❌ No Raw File Downloads

---

## 2. Network Layer Design

### 2.1 OSI Model Implementation

```
┌────────────────────────────────────────────────────────┐
│ Layer 7: APPLICATION                                  │
│ - Secure Chat, File Sharing, Admin Panel              │
├────────────────────────────────────────────────────────┤
│ Layer 6: PRESENTATION                                 │
│ - AES-256-GCM Encryption, RSA Key Exchange            │
├────────────────────────────────────────────────────────┤
│ Layer 5: SESSION                                      │
│ - WebSocket Secure (WSS), JWT Sessions                │
├────────────────────────────────────────────────────────┤
│ Layer 4: TRANSPORT                                    │
│ - TCP, TLS 1.3                                        │
├────────────────────────────────────────────────────────┤
│ Layer 3: NETWORK                                      │
│ - IPv4, Subnet Validation, IP Whitelisting            │
├────────────────────────────────────────────────────────┤
│ Layer 2: DATA LINK                                    │
│ - Ethernet, MAC Binding, ARP Guard                    │
├────────────────────────────────────────────────────────┤
│ Layer 1: PHYSICAL                                     │
│ - Ethernet Cable / Wi-Fi (802.11)                     │
└────────────────────────────────────────────────────────┘
```

### 2.2 Network Security Controls

| Control | Implementation |
|---------|----------------|
| **Subnet Restriction** | Only 192.168.1.0/24 allowed |
| **IP Whitelisting** | MAC-IP binding per client |
| **Firewall Rules** | Block all WAN traffic |
| **ARP Spoofing Detection** | Real-time monitoring |
| **MITM Prevention** | Certificate pinning + TLS |
| **Replay Attack Prevention** | Nonce + Timestamp validation |

---

## 3. Security Architecture

### 3.1 Multi-Layer Security Model

```
┌─────────────────────────────────────────────────────────┐
│              SECURITY LAYER STACK                       │
├─────────────────────────────────────────────────────────┤
│ L5: Access Control (RBAC)                               │
│     - Master: Full Access                               │
│     - Slave: Read + Upload                              │
├─────────────────────────────────────────────────────────┤
│ L4: Application Security                                │
│     - JWT Authentication                                │
│     - Session Management                                │
│     - Rate Limiting                                     │
├─────────────────────────────────────────────────────────┤
│ L3: Encryption Layer                                    │
│     - AES-256-GCM (Messages)                            │
│     - RSA-2048 (Key Exchange)                           │
│     - HMAC-SHA256 (Integrity)                           │
├─────────────────────────────────────────────────────────┤
│ L2: Transport Security                                  │
│     - TLS 1.3                                           │
│     - Certificate Validation                            │
│     - Perfect Forward Secrecy                           │
├─────────────────────────────────────────────────────────┤
│ L1: Network Security                                    │
│     - Subnet Isolation                                  │
│     - Intrusion Detection System                        │
│     - Traffic Monitoring                                │
└─────────────────────────────────────────────────────────┘
```

### 3.2 Encryption Protocol Flow

#### Phase 1: Initial Handshake
```
Slave                           Master
  │                               │
  ├─────[Certificate Request]────►│
  │                               │
  │◄────[CA Certificate]──────────┤
  │                               │
  ├─────[Public Key + ID]────────►│
  │                               │
  │◄────[Session Token]───────────┤
```

#### Phase 2: Key Exchange (Diffie-Hellman + RSA)
```
Slave                           Master
  │                               │
  ├─────[DH Parameters]──────────►│
  │                               │
  │◄────[DH Response]─────────────┤
  │                               │
  ├─[AES Key (RSA Encrypted)]────►│
  │                               │
  │◄[Master AES Key (Encrypted)]──┤
```

#### Phase 3: Message Encryption (Multi-Layer)
```
Slave1                    Master                    Slave2
  │                         │                         │
  ├──[Msg+AES(K1)]─────────►│                         │
  │                         │                         │
  │                         ├──[Decrypt(K1)]          │
  │                         │                         │
  │                         ├──[Re-encrypt(K2)]       │
  │                         │                         │
  │                         ├──[Msg+AES(K2)]─────────►│
  │                         │                         │
  │                         │          [Decrypt(K2)]──┤
```

---

## 4. Component Details

### 4.1 Master Node Components

```
master_node/
├── app/
│   ├── api/                    # REST API Endpoints
│   │   ├── routes/
│   │   │   ├── auth.py         # Login, Register, Logout
│   │   │   ├── chat.py         # Chat endpoints
│   │   │   ├── files.py        # File upload/view
│   │   │   └── admin.py        # Admin panel
│   │   └── middleware/
│   │       ├── auth_middleware.py
│   │       ├── rate_limiter.py
│   │       └── subnet_validator.py
│   ├── core/
│   │   ├── security/
│   │   │   ├── jwt_manager.py
│   │   │   ├── password_hasher.py
│   │   │   └── session_manager.py
│   │   ├── encryption/
│   │   │   ├── key_manager.py
│   │   │   └── certificate_manager.py
│   │   └── authentication/
│   │       ├── authenticator.py
│   │       └── rbac.py
│   ├── services/
│   │   ├── chat/
│   │   │   ├── message_service.py
│   │   │   └── chat_room.py
│   │   ├── file_manager/
│   │   │   ├── file_service.py
│   │   │   ├── encryption_service.py
│   │   │   └── streaming_service.py
│   │   ├── key_manager/
│   │   │   ├── key_rotation.py
│   │   │   └── key_distribution.py
│   │   └── intrusion_detection/
│   │       ├── arp_monitor.py
│   │       ├── mitm_detector.py
│   │       └── replay_detector.py
│   └── websocket/
│       ├── connection_manager.py
│       └── handlers/
│           ├── chat_handler.py
│           └── file_handler.py
```

### 4.2 Slave Node Components

```
slave_node/
├── app/
│   ├── core/
│   │   ├── security/
│   │   ├── encryption/
│   │   └── authentication/
│   └── services/
│       ├── chat/
│       ├── file_viewer/
│       └── file_uploader/
└── frontend/
    ├── components/
    │   ├── chat/
    │   │   ├── ChatWindow.js
    │   │   ├── MessageInput.js
    │   │   └── UserList.js
    │   ├── file_viewer/
    │   │   ├── SecureViewer.js
    │   │   ├── Watermark.js
    │   │   └── ScreenshotBlocker.js
    │   └── upload/
    │       └── FileUploader.js
    └── pages/
        ├── login.html
        ├── dashboard.html
        └── chat.html
```

### 4.3 Shared Libraries

```
shared/
├── crypto/
│   ├── rsa/
│   │   └── rsa_manager.py
│   ├── aes/
│   │   └── aes_manager.py
│   ├── hmac/
│   │   └── hmac_manager.py
│   ├── diffie_hellman/
│   │   └── dh_manager.py
│   └── hybrid_encryption.py
├── protocols/
│   ├── message_format/
│   │   └── protocol.py
│   └── handshake/
│       └── handshake_protocol.py
└── network/
    ├── discovery/
    │   └── lan_discovery.py
    └── validation/
        └── subnet_validator.py
```

---

## 5. Data Flow Diagrams

### 5.1 Chat Message Flow

```
┌──────────┐                ┌──────────┐                ┌──────────┐
│ Slave 1  │                │  Master  │                │ Slave 2  │
└────┬─────┘                └────┬─────┘                └────┬─────┘
     │                           │                           │
     │ 1. Type Message            │                           │
     │ "Hello Slave2"             │                           │
     ├───────────────────────────►│                           │
     │ 2. Encrypt(AES-K1)         │                           │
     │                            │ 3. Decrypt(K1)            │
     │                            │ 4. Verify Sender          │
     │                            │ 5. Log to Audit           │
     │                            │ 6. Re-encrypt(AES-K2)     │
     │                            ├──────────────────────────►│
     │                            │                           │ 7. Decrypt(K2)
     │                            │                           │ 8. Display Msg
     │                            │◄─────────────────────────┤
     │                            │ 9. Delivery ACK           │
     │◄───────────────────────────┤                           │
     │ 10. Sent Confirmation       │                           │
```

### 5.2 File Upload Flow

```
┌──────────┐                ┌──────────┐
│  Slave   │                │  Master  │
└────┬─────┘                └────┬─────┘
     │                           │
     │ 1. Select File             │
     │ "document.pdf"             │
     │                            │
     │ 2. Chunk File (1MB each)   │
     │                            │
     ├────[Chunk 1 + AES]────────►│
     │                            │ 3. Decrypt Chunk
     │                            │ 4. Store Encrypted
     │◄───────[ACK]───────────────┤
     │                            │
     ├────[Chunk 2 + AES]────────►│
     │◄───────[ACK]───────────────┤
     │                            │
     ├────[Final + Hash]─────────►│
     │                            │ 5. Verify Integrity
     │                            │ 6. Generate File ID
     │                            │ 7. Store Metadata
     │◄───[File ID + Hash]────────┤
     │                            │
```

### 5.3 File View (Secure Streaming) Flow

```
┌──────────┐                ┌──────────┐
│  Slave   │                │  Master  │
└────┬─────┘                └────┬─────┘
     │                           │
     │ 1. Request File View       │
     ├────[File ID + Token]──────►│
     │                            │ 2. Verify Token
     │                            │ 3. Check Permissions
     │                            │ 4. Decrypt File
     │◄───[Encrypted Stream]──────┤ 5. Stream Chunks
     │                            │
     │ 6. Decrypt in Memory        │
     │ 7. Render in Canvas         │
     │ 8. Add Watermark            │
     │ 9. Block Screenshots        │
```

---

## 6. Database Schema

### 6.1 Master Node Database (SQLite Encrypted)

```sql
-- Users Table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('master', 'slave') NOT NULL,
    device_id VARCHAR(100) UNIQUE NOT NULL,
    public_key TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT 1
);

-- Sessions Table
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    aes_key_encrypted TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    ip_address VARCHAR(45),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Messages Table
CREATE TABLE messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,
    encrypted_content TEXT NOT NULL,
    message_hash VARCHAR(64) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    delivered BOOLEAN DEFAULT 0,
    FOREIGN KEY (sender_id) REFERENCES users(id),
    FOREIGN KEY (recipient_id) REFERENCES users(id)
);

-- Files Table
CREATE TABLE files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_id VARCHAR(100) UNIQUE NOT NULL,
    filename VARCHAR(255) NOT NULL,
    encrypted_path TEXT NOT NULL,
    file_size BIGINT NOT NULL,
    file_hash VARCHAR(64) NOT NULL,
    encryption_key_hash VARCHAR(64) NOT NULL,
    uploader_id INTEGER NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (uploader_id) REFERENCES users(id)
);

-- Audit Logs Table
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action VARCHAR(50) NOT NULL,
    resource VARCHAR(100),
    ip_address VARCHAR(45),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    details TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Security Events Table
CREATE TABLE security_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type VARCHAR(50) NOT NULL,
    severity ENUM('low', 'medium', 'high', 'critical'),
    source_ip VARCHAR(45),
    details TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 7. API Specifications

### 7.1 Authentication Endpoints

#### POST /api/auth/login
```json
Request:
{
  "username": "slave001",
  "password": "encrypted_password",
  "device_id": "device-uuid",
  "public_key": "base64_encoded_public_key"
}

Response:
{
  "success": true,
  "session_token": "jwt_token",
  "node_id": "slave-001",
  "master_public_key": "base64_encoded_key",
  "session_key_encrypted": "base64_encrypted_aes_key"
}
```

### 7.2 Chat Endpoints

#### WebSocket /ws/chat
```json
// Send Message
{
  "type": "message",
  "recipient": "slave-002",
  "encrypted_content": "base64_encrypted_data",
  "timestamp": "2026-01-15T10:30:00Z",
  "signature": "base64_signature"
}

// Receive Message
{
  "type": "message",
  "sender": "slave-001",
  "encrypted_content": "base64_encrypted_data",
  "timestamp": "2026-01-15T10:30:00Z",
  "relayed": true
}
```

### 7.3 File Endpoints

#### POST /api/files/upload
```json
Request (multipart/form-data):
{
  "file": binary_data,
  "filename": "document.pdf",
  "encrypted": true,
  "chunk_index": 0,
  "total_chunks": 10
}

Response:
{
  "success": true,
  "file_id": "file-uuid-123",
  "chunk_received": 0,
  "hash": "sha256_hash"
}
```

#### GET /api/files/view/{file_id}
```json
Request Headers:
{
  "Authorization": "Bearer jwt_token"
}

Response (streaming):
{
  "file_id": "file-uuid-123",
  "encrypted_stream": "binary_stream_data",
  "watermark": "{device_id} - {timestamp}"
}
```

---

## 8. Security Protocols

### 8.1 Certificate Authority (CA) Protocol

1. Master generates self-signed CA certificate
2. Slaves generate key pairs
3. Slaves send CSR (Certificate Signing Request) to Master
4. Master signs slave certificates
5. Certificates valid for 365 days
6. Auto-renewal 30 days before expiry

### 8.2 Key Rotation Protocol

- **Frequency**: Every 10 minutes (configurable)
- **Method**: Diffie-Hellman + RSA hybrid
- **Backward Compatibility**: Old keys valid for 5 minutes after rotation
- **Emergency Rotation**: Triggered on security event

### 8.3 Intrusion Detection Rules

| Attack Type | Detection Method | Response |
|-------------|------------------|----------|
| ARP Spoofing | MAC-IP validation | Block + Alert |
| MITM | Certificate mismatch | Terminate session |
| Replay Attack | Nonce + timestamp | Reject message |
| Brute Force | Failed login tracking | Rate limit + ban |
| Port Scanning | Connection patterns | Firewall block |

---

**Last Updated**: January 15, 2026
**Document Version**: 1.0
**Classification**: Academic Project - Educational Use Only
