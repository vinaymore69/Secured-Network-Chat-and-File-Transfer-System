/**
 * Encryption utilities using Web Crypto API
 * Handles RSA and AES encryption on client-side
 */

class EncryptionManager {
    constructor() {
        this.publicKey = null;
        this.privateKey = null;
        this.sessionKey = null;
    }

    /**
     * Generate RSA key pair
     */
    async generateRSAKeyPair() {
        try {
            const keyPair = await window.crypto.subtle.generateKey(
                {
                    name: "RSA-OAEP",
                    modulusLength: 2048,
                    publicExponent: new Uint8Array([1, 0, 1]),
                    hash: "SHA-256"
                },
                true,
                ["encrypt", "decrypt"]
            );

            this.publicKey = keyPair.publicKey;
            this.privateKey = keyPair.privateKey;

            return keyPair;
        } catch (error) {
            console.error('[CRYPTO ERROR] RSA key generation failed:', error);
            throw error;
        }
    }

    /**
     * Export public key to PEM format
     */
    async exportPublicKey() {
        try {
            const exported = await window.crypto.subtle.exportKey(
                "spki",
                this.publicKey
            );
            
            const exportedAsString = this.arrayBufferToBase64(exported);
            const pemExported = `-----BEGIN PUBLIC KEY-----\n${exportedAsString}\n-----END PUBLIC KEY-----`;
            
            return pemExported;
        } catch (error) {
            console.error('[CRYPTO ERROR] Public key export failed:', error);
            throw error;
        }
    }

    /**
     * Import public key from PEM format
     */
    async importPublicKey(pem) {
        try {
            const pemHeader = "-----BEGIN PUBLIC KEY-----";
            const pemFooter = "-----END PUBLIC KEY-----";
            const pemContents = pem.substring(
                pemHeader.length,
                pem.length - pemFooter.length
            ).trim();
            
            const binaryDer = this.base64ToArrayBuffer(pemContents);
            
            this.publicKey = await window.crypto.subtle.importKey(
                "spki",
                binaryDer,
                {
                    name: "RSA-OAEP",
                    hash: "SHA-256"
                },
                true,
                ["encrypt"]
            );
            
            return this.publicKey;
        } catch (error) {
            console.error('[CRYPTO ERROR] Public key import failed:', error);
            throw error;
        }
    }

    /**
     * Generate AES session key
     */
    async generateSessionKey() {
        try {
            this.sessionKey = await window.crypto.subtle.generateKey(
                {
                    name: "AES-GCM",
                    length: 256
                },
                true,
                ["encrypt", "decrypt"]
            );
            
            return this.sessionKey;
        } catch (error) {
            console.error('[CRYPTO ERROR] Session key generation failed:', error);
            throw error;
        }
    }

    /**
     * Encrypt data with AES
     */
    async encryptAES(data, key = null) {
        try {
            const encryptionKey = key || this.sessionKey;
            const iv = window.crypto.getRandomValues(new Uint8Array(12));
            
            const encodedData = new TextEncoder().encode(JSON.stringify(data));
            
            const encrypted = await window.crypto.subtle.encrypt(
                {
                    name: "AES-GCM",
                    iv: iv
                },
                encryptionKey,
                encodedData
            );

            return {
                ciphertext: this.arrayBufferToBase64(encrypted),
                iv: this.arrayBufferToBase64(iv),
                timestamp: Date.now()
            };
        } catch (error) {
            console.error('[CRYPTO ERROR] AES encryption failed:', error);
            throw error;
        }
    }

    /**
     * Decrypt data with AES
     */
    async decryptAES(encryptedData, key = null) {
        try {
            const decryptionKey = key || this.sessionKey;
            
            const ciphertext = this.base64ToArrayBuffer(encryptedData.ciphertext);
            const iv = this.base64ToArrayBuffer(encryptedData.iv);
            
            const decrypted = await window.crypto.subtle.decrypt(
                {
                    name: "AES-GCM",
                    iv: iv
                },
                decryptionKey,
                ciphertext
            );

            const decoded = new TextDecoder().decode(decrypted);
            return JSON.parse(decoded);
        } catch (error) {
            console.error('[CRYPTO ERROR] AES decryption failed:', error);
            throw error;
        }
    }

    /**
     * Encrypt session key with RSA
     */
    async encryptSessionKey(publicKey) {
        try {
            const exported = await window.crypto.subtle.exportKey("raw", this.sessionKey);
            
            const encrypted = await window.crypto.subtle.encrypt(
                {
                    name: "RSA-OAEP"
                },
                publicKey,
                exported
            );

            return this.arrayBufferToBase64(encrypted);
        } catch (error) {
            console.error('[CRYPTO ERROR] Session key encryption failed:', error);
            throw error;
        }
    }

    /**
     * Decrypt session key with RSA
     */
    async decryptSessionKey(encryptedKey) {
        try {
            const encrypted = this.base64ToArrayBuffer(encryptedKey);
            
            const decrypted = await window.crypto.subtle.decrypt(
                {
                    name: "RSA-OAEP"
                },
                this.privateKey,
                encrypted
            );

            this.sessionKey = await window.crypto.subtle.importKey(
                "raw",
                decrypted,
                {
                    name: "AES-GCM",
                    length: 256
                },
                true,
                ["encrypt", "decrypt"]
            );

            return this.sessionKey;
        } catch (error) {
            console.error('[CRYPTO ERROR] Session key decryption failed:', error);
            throw error;
        }
    }

    /**
     * Utility: ArrayBuffer to Base64
     */
    arrayBufferToBase64(buffer) {
        const binary = String.fromCharCode(...new Uint8Array(buffer));
        return window.btoa(binary);
    }

    /**
     * Utility: Base64 to ArrayBuffer
     */
    base64ToArrayBuffer(base64) {
        const binary = window.atob(base64);
        const bytes = new Uint8Array(binary.length);
        for (let i = 0; i < binary.length; i++) {
            bytes[i] = binary.charCodeAt(i);
        }
        return bytes.buffer;
    }

    /**
     * Generate SHA-256 hash
     */
    async hash(data) {
        const encoded = new TextEncoder().encode(data);
        const hashBuffer = await window.crypto.subtle.digest('SHA-256', encoded);
        const hashArray = Array.from(new Uint8Array(hashBuffer));
        return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
    }
}

// Export for use
const encryption = new EncryptionManager();
