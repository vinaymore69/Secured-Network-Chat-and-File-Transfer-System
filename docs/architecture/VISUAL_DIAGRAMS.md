# 🎨 Visual System Diagrams

## 1. Complete System Architecture

```
┌────────────────────────────────────────────────────────────────────────────┐
│                         PHYSICAL NETWORK LAYER                              │
│                                                                              │
│    ┌──────────────────────────────────────────────────────────────┐        │
│    │            Wi-Fi Router / LAN Switch                          │        │
│    │            IP Range: 192.168.1.0/24                           │        │
│    │            Gateway: 192.168.1.1                               │        │
│    └─────────────────────────┬────────────────────────────────────┘        │
│                               │                                              │
└────────────────────────────────────────────────────────────────────────────┘
                                │
                ┌───────────────┼───────────────┐
                │               │               │
┌───────────────▼─────┐  ┌──────▼─────────┐  ┌▼──────────────────┐
│   SLAVE NODE 1      │  │  MASTER NODE   │  │  SLAVE NODE 2     │
│   (Client A)        │  │  (Authority)   │  │  (Client B)       │
│                     │  │                │  │                   │
│ 📱 User: Alice      │  │ 👑 Admin       │  │ 📱 User: Bob      │
│ 🆔 192.168.1.10     │  │ 🆔 192.168.1.1 │  │ 🆔 192.168.1.11   │
│                     │  │                │  │                   │
│ ┌─────────────────┐ │  │ ┌────────────┐ │  │ ┌─────────────┐  │
│ │  Chat Client    │ │  │ │ FastAPI    │ │  │ │ Chat Client │  │
│ │  File Viewer    │ │  │ │ Server     │ │  │ │ File Viewer │  │
│ │  File Uploader  │ │  │ │            │ │  │ │ File Upload │  │
│ └─────────────────┘ │  │ │ SQLite DB  │ │  │ └─────────────┘  │
│                     │  │ │ Encrypted  │ │  │                   │
│ 🔐 RSA-2048        │  │ │            │ │  │ 🔐 RSA-2048      │
│ 🔐 AES-256-GCM     │  │ │ CA Server  │ │  │ 🔐 AES-256-GCM   │
│                     │  │ │ Key Mgr    │ │  │                   │
│ 📜 Cert: alice.crt │  │ │ IDS Engine │ │  │ 📜 Cert: bob.crt │
│ 🔑 Session Key: K1 │  │ │            │ │  │ 🔑 Session Key: K2│
└─────────────────────┘  │ └────────────┘ │  └───────────────────┘
                          │                │
                          │ 📂 Encrypted   │
                          │    Files       │
                          │ 📝 Audit Logs  │
                          │ 🛡️ Firewall    │
                          └────────────────┘
```

## 2. Message Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    ENCRYPTED MESSAGE ROUTING                             │
└─────────────────────────────────────────────────────────────────────────┘

STEP 1: Alice types message
┌──────────┐
│ Alice    │  "Hello Bob!"
│ (Slave1) │
└─────┬────┘
      │
      │ [Client-side encryption]
      │ Plaintext → AES-256-GCM(K1)
      ▼
   Encrypted: "7x9Kp2mQ..."

STEP 2: Send to Master
      │
      │ WSS (WebSocket Secure)
      │ TLS 1.3 + Certificate Validation
      ▼
┌─────────────┐
│   MASTER    │
│   SERVER    │
└──────┬──────┘
       │
       │ [Master-side operations]
       │ 1. Decrypt with K1
       │ 2. Verify signature
       │ 3. Check permissions
       │ 4. Log to audit
       │ 5. Re-encrypt with K2
       ▼
   Encrypted: "5mL8Qr3n..."

STEP 3: Route to Bob
       │
       │ WSS + TLS 1.3
       │ Find Bob's session
       ▼
┌──────────┐
│   Bob    │
│ (Slave2) │
└─────┬────┘
      │
      │ [Client-side decryption]
      │ Decrypt with K2
      ▼
   "Hello Bob!"
   [Display in chat]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
KEY SECURITY FEATURES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ End-to-End Encryption     (Alice and Bob use different keys)
✓ Master Never Sees Plain   (Encrypted at rest in memory)
✓ Forward Secrecy           (Keys rotated every 10 min)
✓ Replay Protection         (Nonce + Timestamp)
✓ Integrity Verification    (HMAC-SHA256)
✓ Non-Repudiation           (RSA signatures)
```

## 3. File Upload & View Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    SECURE FILE SHARING PROCESS                           │
└─────────────────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════
UPLOAD PROCESS
═══════════════════════════════════════════════════════════════════════════

┌─────────┐                           ┌─────────┐
│  Alice  │                           │  MASTER │
│ (Slave) │                           │  SERVER │
└────┬────┘                           └────┬────┘
     │                                     │
     │ 1. Select file: "report.pdf"       │
     │    Size: 5 MB                      │
     │                                     │
     │ 2. Generate file key: Kf           │
     │    Chunk file: 1MB each            │
     │                                     │
     ├──[Chunk 1 + AES(K1)]──────────────►│
     │                                     │ Decrypt(K1)
     │                                     │ Store: /encrypted_files/
     │                                     │ Log: Audit trail
     │◄──────────[ACK Chunk 1]────────────┤
     │                                     │
     ├──[Chunk 2 + AES(K1)]──────────────►│
     │◄──────────[ACK Chunk 2]────────────┤
     │     ... (5 chunks total)            │
     │                                     │
     ├──[Final + SHA256 Hash]────────────►│
     │                                     │ Verify integrity
     │                                     │ Store metadata
     │                                     │ Generate File ID
     │◄──[File ID: file-abc-123]──────────┤
     │                                     │
     └─────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════
VIEW PROCESS (Secure Streaming - No Download)
═══════════════════════════════════════════════════════════════════════════

┌─────────┐                           ┌─────────┐
│   Bob   │                           │  MASTER │
│ (Slave) │                           │  SERVER │
└────┬────┘                           └────┬────┘
     │                                     │
     │ 1. Request: "View file-abc-123"    │
     ├──[File ID + JWT Token]────────────►│
     │                                     │ Verify token
     │                                     │ Check permissions
     │                                     │ Decrypt file
     │                                     │ Stream in chunks
     │◄──[Encrypted Stream Chunk 1]───────┤
     │                                     │
     │ Decrypt in memory                   │
     │ Render in HTML5 Canvas             │
     │ Add watermark: "Bob | 2026-01-15"  │
     │ Block: Screenshots, Print, Save    │
     │                                     │
     │◄──[Encrypted Stream Chunk 2]───────┤
     │    ... (streaming continues)        │
     │                                     │
     │ View complete ✓                    │
     │ (No file saved to disk)            │
     │                                     │
     └─────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FILE SECURITY FEATURES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ Files encrypted at rest           (AES-256-GCM)
✓ No direct download capability     (View-only streaming)
✓ Watermarking per device           (Forensic tracking)
✓ Screenshot blocking               (JavaScript + CSS)
✓ Chunk-based streaming             (Memory-only processing)
✓ Access control per file           (RBAC enforcement)
```

## 4. Authentication Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    DEVICE AUTHENTICATION PROTOCOL                        │
└─────────────────────────────────────────────────────────────────────────┘

INITIAL SETUP (One-time)
─────────────────────────

┌─────────┐                           ┌─────────┐
│  Device │                           │  MASTER │
│  (New)  │                           │   (CA)  │
└────┬────┘                           └────┬────┘
     │                                     │
     │ 1. Generate RSA key pair            │
     │    Private: device.key              │
     │    Public: device_pub.key           │
     │                                     │
     │ 2. Create CSR (Cert Sign Request)   │
     ├──[CSR + Device ID + User Info]────►│
     │                                     │ Verify identity
     │                                     │ Generate certificate
     │                                     │ Sign with CA key
     │◄──[Signed Certificate (.crt)]──────┤
     │   [CA Root Certificate]             │
     │                                     │
     │ 3. Store certificate                │
     │    device.crt (365 days valid)      │
     │                                     │
     └─────────────────────────────────────┘

DAILY LOGIN
───────────

┌─────────┐                           ┌─────────┐
│  Slave  │                           │  MASTER │
└────┬────┘                           └────┬────┘
     │                                     │
     │ 1. TLS Handshake                   │
     ├──[Client Hello + Certificate]─────►│
     │                                     │ Verify certificate
     │                                     │ Check not revoked
     │                                     │ Validate chain
     │◄──[Server Hello + CA Cert]─────────┤
     │                                     │
     │ 2. Login request                    │
     ├──[Username + Password Hash]────────►│
     │   [Device ID]                       │
     │                                     │ Check credentials
     │                                     │ Verify device
     │                                     │ Generate session
     │◄──[JWT Token]──────────────────────┤
     │   [Session Expires: 60min]          │
     │                                     │
     │ 3. Key exchange                     │
     ├──[Generate AES Session Key]────────►│
     │   [Encrypted with Master's RSA]     │
     │                                     │ Decrypt session key
     │                                     │ Store: Session DB
     │◄──[Master's Session Key for this]──┤
     │   [Encrypted with Client's RSA]     │
     │                                     │
     │ ✓ Authenticated & Encrypted         │
     │   Session active                    │
     │                                     │
     └─────────────────────────────────────┘
```

## 5. Security Layer Stack

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    MULTI-LAYER SECURITY ARCHITECTURE                     │
└─────────────────────────────────────────────────────────────────────────┘

╔═══════════════════════════════════════════════════════════════════════╗
║ LAYER 7: APPLICATION SECURITY                                        ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │ • Role-Based Access Control (RBAC)                          │    ║
║  │ • Input Validation & Sanitization                           │    ║
║  │ • Business Logic Security                                   │    ║
║  │ • Session Management                                        │    ║
║  │ • Rate Limiting (60 req/min)                                │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝
                              ▼
╔═══════════════════════════════════════════════════════════════════════╗
║ LAYER 6: PRESENTATION & ENCRYPTION                                   ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │ • AES-256-GCM (Message Encryption)                          │    ║
║  │ • RSA-2048 (Key Exchange)                                   │    ║
║  │ • HMAC-SHA256 (Integrity Check)                             │    ║
║  │ • Diffie-Hellman (Perfect Forward Secrecy)                  │    ║
║  │ • Nonce + Timestamp (Replay Protection)                     │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝
                              ▼
╔═══════════════════════════════════════════════════════════════════════╗
║ LAYER 5: SESSION & AUTHENTICATION                                    ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │ • JWT with Expiration (60 minutes)                          │    ║
║  │ • Certificate-Based Authentication (PKI)                    │    ║
║  │ • Device Binding (MAC-IP pairs)                             │    ║
║  │ • Session Token Validation                                  │    ║
║  │ • WebSocket Secure (WSS)                                    │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝
                              ▼
╔═══════════════════════════════════════════════════════════════════════╗
║ LAYER 4: TRANSPORT SECURITY                                          ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │ • TLS 1.3 (Transport Layer Security)                        │    ║
║  │ • Certificate Pinning                                       │    ║
║  │ • TCP Connection Security                                   │    ║
║  │ • MITM Detection                                            │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝
                              ▼
╔═══════════════════════════════════════════════════════════════════════╗
║ LAYER 3: NETWORK SECURITY                                            ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │ • IP Whitelisting (192.168.1.0/24)                          │    ║
║  │ • Subnet Validation                                         │    ║
║  │ • Firewall Rules (Block WAN)                                │    ║
║  │ • Intrusion Detection System (IDS)                          │    ║
║  │ • Traffic Monitoring & Analysis                             │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝
                              ▼
╔═══════════════════════════════════════════════════════════════════════╗
║ LAYER 2: DATA LINK SECURITY                                          ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │ • MAC Address Binding                                       │    ║
║  │ • ARP Spoofing Detection                                    │    ║
║  │ • Switch Port Security                                      │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝
                              ▼
╔═══════════════════════════════════════════════════════════════════════╗
║ LAYER 1: PHYSICAL SECURITY                                           ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │ • LAN-Only Access (No Internet)                             │    ║
║  │ • Physical Network Isolation                                │    ║
║  │ • Ethernet/Wi-Fi 802.11 Security                            │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝
```

## 6. Database Schema Visualization

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    ENCRYPTED DATABASE SCHEMA                             │
└─────────────────────────────────────────────────────────────────────────┘

╔═══════════════════════╗
║       USERS           ║
╠═══════════════════════╣
║ • id (PK)             ║
║ • username (UNIQUE)   ║
║ • password_hash       ║
║ • role (master/slave) ║
║ • device_id (UNIQUE)  ║
║ • public_key          ║
║ • created_at          ║
║ • last_login          ║
║ • is_active           ║
╚═══════════════════════╝
         │
         │ 1:N
         ▼
╔═══════════════════════╗         ╔═══════════════════════╗
║     SESSIONS          ║         ║      MESSAGES         ║
╠═══════════════════════╣         ╠═══════════════════════╣
║ • id (PK)             ║         ║ • id (PK)             ║
║ • user_id (FK) ───────┼────┐    ║ • sender_id (FK) ─────┼────┐
║ • session_token       ║    │    ║ • recipient_id (FK)   ║    │
║ • aes_key_encrypted   ║    │    ║ • encrypted_content   ║    │
║ • created_at          ║    │    ║ • message_hash        ║    │
║ • expires_at          ║    │    ║ • timestamp           ║    │
║ • ip_address          ║    │    ║ • delivered           ║    │
╚═══════════════════════╝    │    ╚═══════════════════════╝    │
                              │                                 │
         ┌────────────────────┘                                 │
         │                                                       │
         ▼                                                       │
╔═══════════════════════╗         ╔═══════════════════════╗    │
║       FILES           ║         ║    AUDIT_LOGS         ║    │
╠═══════════════════════╣         ╠═══════════════════════╣    │
║ • id (PK)             ║         ║ • id (PK)             ║    │
║ • file_id (UNIQUE)    ║         ║ • user_id (FK) ───────┼────┘
║ • filename            ║         ║ • action              ║
║ • encrypted_path      ║         ║ • resource            ║
║ • file_size           ║         ║ • ip_address          ║
║ • file_hash           ║         ║ • timestamp           ║
║ • encryption_key_hash ║         ║ • details             ║
║ • uploader_id (FK) ───┼─────┐   ╚═══════════════════════╝
║ • uploaded_at         ║     │
╚═══════════════════════╝     │   ╔═══════════════════════╗
                               │   ║   SECURITY_EVENTS     ║
                               └──►╠═══════════════════════╣
                                   ║ • id (PK)             ║
                                   ║ • event_type          ║
                                   ║ • severity            ║
                                   ║ • source_ip           ║
                                   ║ • details             ║
                                   ║ • timestamp           ║
                                   ╚═══════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DATABASE ENCRYPTION:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Entire database encrypted at rest (SQLCipher / AES-256)
• Password hashes: bcrypt with salt
• AES keys stored encrypted with master key
• File contents never stored in DB (only encrypted paths)
• All timestamps in UTC
• Foreign key constraints enforced
• Indexes on frequently queried columns
```

---

**These diagrams provide visual clarity for:**
- Project presentations
- Documentation
- Academic reports
- Viva demonstrations
- Technical discussions

**Created with ASCII art for easy inclusion in any document format!**
