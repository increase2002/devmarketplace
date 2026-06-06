// Generate self-signed certificate for HTTPS dev server
const { generateKeyPairSync, createSign, createVerify, X509Certificate } = require('crypto');
const { writeFileSync, mkdirSync, existsSync } = require('fs');
const path = require('path');

const certDir = path.join(__dirname, 'cert');
const certPath = path.join(certDir, 'cert.pem');
const keyPath = path.join(certDir, 'key.pem');

if (existsSync(keyPath)) {
  console.log('Certificate already exists.');
  process.exit(0);
}

mkdirSync(certDir, { recursive: true });

// Generate key pair
const { privateKey, publicKey } = generateKeyPairSync('rsa', {
  modulusLength: 2048,
  publicKeyEncoding: { type: 'spki', format: 'pem' },
  privateKeyEncoding: { type: 'pkcs8', format: 'pem' },
});

// Create a simple self-signed cert
// For Node.js, we use the built-in capabilities
const forge = require('node-forge');
