---
name: pqc-audit
description:
  Audit the codebase for quantum-vulnerable cryptography and weak algorithms.
  Finds every use of RSA, ECC/ECDSA/ECDH, DH/DHE, SHA-1, MD5, and AES-128,
  reports each one's location and purpose, and recommends a post-quantum or
  stronger replacement (ML-KEM, ML-DSA, SLH-DSA, AES-256, SHA-256/SHA-3).
  Results are priority-ranked with highest-risk findings first. Use when the
  user asks to find quantum-vulnerable crypto, audit cryptographic usage, check
  for weak algorithms, assess post-quantum readiness, or any variation of
  "find crypto that needs upgrading."
---

# Post-Quantum Cryptography Audit

Scan the codebase for quantum-vulnerable and weak cryptographic primitives,
report every occurrence with its location and purpose, and recommend
post-quantum or stronger replacements — highest priority first.

---

## Step 1: Scan the codebase

Run these searches in parallel across ALL file types (Python, Go, YAML, JSON,
Dockerfile, shell scripts, config files, Helm templates, etc.). Exclude
vendored dependencies, `node_modules/`, `.git/`, and binary files.

### 1a: Key exchange and key encapsulation (quantum-critical)

Search for patterns indicating RSA, ECC, DH, and ECDH usage:

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.toml' --include='*.cfg' --include='*.ini' \
  --include='*.sh' --include='*.ts' --include='*.js' --include='*.java' \
  --include='*.xml' --include='*.conf' --include='*.tf' \
  -iE '(rsa[^a-z]|RSA_|generate_rsa|rsa_key|RSAKey|PKCS1|PKCS8|rsa\.Generate)' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.toml' --include='*.cfg' --include='*.ini' \
  --include='*.sh' --include='*.ts' --include='*.js' --include='*.java' \
  --include='*.xml' --include='*.conf' --include='*.tf' \
  -iE '(ecdsa|ecdh|ec\.(generate|SECP|NIST)|elliptic\.P[0-9]|ECDHE|secp256|secp384|prime256|P-256|P-384|P-521|curve25519|ed25519)' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.toml' --include='*.cfg' --include='*.ini' \
  --include='*.sh' --include='*.ts' --include='*.js' --include='*.java' \
  --include='*.xml' --include='*.conf' --include='*.tf' \
  -iE '(diffie.?hellman|DH_|DHE_|dh_param|dh\.Generate|ffdhe[0-9])' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

### 1b: Digital signatures (quantum-critical)

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.toml' --include='*.cfg' --include='*.ini' \
  --include='*.sh' --include='*.ts' --include='*.js' --include='*.java' \
  --include='*.xml' --include='*.conf' --include='*.tf' \
  -iE '(dsa[^a-z_-]|DSA_|SignPSS|SignPKCS|RSASSA|PSS|pkcs1v15)' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

### 1c: Weak hash algorithms

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.toml' --include='*.cfg' --include='*.ini' \
  --include='*.sh' --include='*.ts' --include='*.js' --include='*.java' \
  --include='*.xml' --include='*.conf' --include='*.tf' \
  -iE '(md5|MD5|sha1[^a-z0-9]|SHA1[^a-z0-9]|sha-1|SHA-1|hashlib\.md5|hashlib\.sha1|crypto/md5|crypto/sha1|MessageDigest.*MD5|MessageDigest.*SHA-1)' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

### 1d: Insufficient symmetric key length

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.toml' --include='*.cfg' --include='*.ini' \
  --include='*.sh' --include='*.ts' --include='*.js' --include='*.java' \
  --include='*.xml' --include='*.conf' --include='*.tf' \
  -iE '(aes.?128|AES128|aes_128|AES_128|key_?size.*128|128.*key_?size|3des|triple.?des|DES3|desede|blowfish|rc4|RC4|arcfour)' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

### 1e: TLS configuration (cipher suites and protocol versions)

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.toml' --include='*.cfg' --include='*.ini' \
  --include='*.sh' --include='*.ts' --include='*.js' --include='*.java' \
  --include='*.xml' --include='*.conf' --include='*.tf' \
  -iE '(TLS_RSA|TLS_ECDHE|ssl_ciphers|cipher_?suites|min_?tls|TLSv1\.[01]|SSLv3|ssl\.PROTOCOL_TLS)' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

### 1f: Certificate and key file references

```bash
find . -type f \( -name '*.pem' -o -name '*.key' -o -name '*.crt' -o -name '*.p12' \
  -o -name '*.pfx' -o -name '*.jks' -o -name '*.keystore' \) \
  ! -path './.git/*' ! -path '*/node_modules/*' ! -path '*/vendor/*' 2>/dev/null
```

Also search for hardcoded references to these file types:

```bash
grep -rn --include='*.py' --include='*.go' --include='*.yaml' --include='*.yml' \
  --include='*.json' --include='*.sh' --include='*.tf' \
  -iE '\.(pem|key|crt|p12|pfx|jks|keystore)\b' \
  --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=.git .
```

---

## Step 2: Classify and deduplicate

For each match from Step 1:

1. **Read the surrounding context** (10-20 lines around the match) to understand
   what the crypto is being used for.
2. **Classify** the match into one of these categories:
   - **Active code** — the algorithm is used in runtime code paths
   - **Configuration** — TLS/cipher suite settings, Helm values, etc.
   - **Test/mock** — only used in test code
   - **Comment/documentation** — referenced but not executed
   - **Dependency reference** — appears in a lockfile or import, not direct usage
   - **False positive** — variable name collision, not actual crypto usage
3. **Deduplicate** — if the same usage appears in multiple lines of the same
   function or config block, group them into a single finding.
4. **Discard false positives** — do not report matches that are clearly not
   crypto usage (e.g., variable named `md5` that holds a checksum comparison
   for caching, `rsa` as a person's initials, etc.). Use judgment — when in
   doubt, include with a note.

---

## Step 3: Determine purpose and risk

For each real finding, determine:

- **Purpose**: What is this crypto being used for? (authentication, data
  encryption, signing, integrity check, TLS transport, key derivation, etc.)
- **Data sensitivity**: What data does this protect? (user credentials, ML
  models, API tokens, internal metadata, etc.)
- **Exposure**: Is this internet-facing, internal-only, or test-only?

---

## Step 4: Assign priority

Assign each finding a priority tier:

### P0 — Critical (quantum-critical, internet-facing)
- RSA, ECC, or DH used for key exchange or signatures on internet-facing
  endpoints or stored secrets
- Harvest-now-decrypt-later risk for long-lived secrets

### P1 — High (quantum-critical, internal)
- RSA, ECC, or DH used for internal service-to-service auth, signing, or
  key exchange
- TLS cipher suites that rely exclusively on quantum-vulnerable key exchange

### P2 — Medium (weak algorithms in active code)
- SHA-1 or MD5 used for integrity checks or authentication (not just caching)
- AES-128 for encryption of sensitive data
- 3DES, Blowfish, RC4 anywhere in active code

### P3 — Low (weak algorithms in non-critical paths)
- SHA-1/MD5 used only for non-security checksums (cache keys, ETags,
  deduplication)
- AES-128 in test code only
- Weak algorithms in comments or documentation

### P4 — Informational
- Dependency references that may pull in vulnerable algorithms
- TLS configs that are already set to strong settings but reference legacy
  options in comments

---

## Step 5: Recommend replacements

For each finding, recommend the specific replacement:

| Vulnerable Primitive | Replacement | NIST Standard | Notes |
|---------------------|-------------|---------------|-------|
| RSA (key exchange) | ML-KEM (Kyber) | FIPS 203 | Use ML-KEM-768 (128-bit PQ security) or ML-KEM-1024 (192-bit) |
| RSA (signatures) | ML-DSA (Dilithium) | FIPS 204 | Use ML-DSA-65 (128-bit) or ML-DSA-87 (192-bit) |
| ECDSA / EdDSA (signatures) | ML-DSA (Dilithium) | FIPS 204 | Or SLH-DSA (SPHINCS+) FIPS 205 for hash-based |
| ECDH / DH (key exchange) | ML-KEM (Kyber) | FIPS 203 | Hybrid ML-KEM + X25519 during transition |
| SHA-1 | SHA-256 or SHA-3-256 | FIPS 180-4 / 202 | Drop-in for most uses |
| MD5 | SHA-256 or SHA-3-256 | FIPS 180-4 / 202 | For non-security checksums, BLAKE3 is fast |
| AES-128 | AES-256 | FIPS 197 | Grover's algorithm halves effective key length |
| 3DES / DES | AES-256 | FIPS 197 | Immediate replacement needed |
| RC4 / Blowfish | AES-256-GCM | FIPS 197 | Immediate replacement needed |
| TLS 1.0/1.1 | TLS 1.3 | RFC 8446 | Has built-in PQ-ready cipher suite negotiation |
| RSA-based TLS ciphers | TLS 1.3 w/ ML-KEM hybrid | — | Chrome/BoringSSL already supports hybrid PQ |

**For each finding, explain:**
- What specific code change is needed
- Whether this can be a drop-in replacement or requires architectural changes
- Whether a hybrid (classical + PQ) approach is recommended during transition
- Any library or framework support needed

---

## Step 6: Generate the report

Present findings as a structured report, sorted by priority (P0 first):

```
## Post-Quantum Cryptography Audit Report

### Summary
- Total findings: X
- P0 (Critical): X
- P1 (High): X
- P2 (Medium): X
- P3 (Low): X
- P4 (Informational): X

### Findings

#### [P0-1] RSA key exchange in TLS configuration
- **File:** `path/to/file.py:42`
- **Category:** Configuration (Active)
- **Current:** RSA-2048 for TLS key exchange
- **Purpose:** Secures API endpoint authentication
- **Risk:** Vulnerable to Shor's algorithm; harvest-now-decrypt-later risk
  for long-lived tokens
- **Replacement:** ML-KEM-768 (FIPS 203) hybrid key exchange
- **Migration:** Replace cipher suite configuration with TLS 1.3 + hybrid
  PQ key exchange. Library support: [specific library recommendation].
- **Effort:** [Low/Medium/High] — [brief explanation]

...
```

After the findings, add:

```
### Migration Roadmap

1. **Immediate** (P0): [specific actions]
2. **Next quarter** (P1): [specific actions]
3. **Plan** (P2-P3): [specific actions]
4. **Monitor** (P4): [specific actions]

### Notes
- Library/framework PQ readiness status for this stack
- Any blockers (e.g., upstream dependencies that don't support PQ yet)
```

---

## Important Caveats

- **Read every match in context.** A grep hit is not a finding — verify that
  the crypto is actually being used, not just referenced in a comment or
  variable name.
- **Check for FIPS mode.** This codebase has FIPS mode support (checked in
  `app.py`). Note whether FIPS mode affects the finding or replacement.
- **Don't miss indirect usage.** Libraries like `requests`, `urllib3`,
  `kubernetes`, or `grpc` use TLS/crypto internally. Check configuration that
  controls their behavior even if the raw algorithm name doesn't appear.
- **Note test-only findings separately.** They are lower priority but still
  worth documenting since tests should use the same crypto as production.
- **Be honest about PQ readiness.** If the Python/Go ecosystem doesn't yet
  have production-ready PQ libraries for a specific use case, say so. Don't
  recommend a library that doesn't exist yet.
