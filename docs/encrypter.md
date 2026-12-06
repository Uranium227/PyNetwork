# Encrypter

A basic custom encryption module to keep messages safe.

## Current Progress

- [x] Initial basic cipher implemented (for learning/testing; easy to decrypt and planned for replacement).
- [ ] Replace with standard encryption libraries in a future update to strengthen security.

## How It Works

The server sets an initial numeric seed (any integer). Each time the cipher is used, the value increments by 1 so the same message does not produce the same output twice.