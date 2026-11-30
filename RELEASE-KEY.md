# Manystead release public key

This file publishes Manystead's Ed25519 **release public key** outside `manystead.com`, alongside a DNS `TXT` record, so a newcomer can verify the signed release record at `https://manystead.com/.well-known/manystead-release` without taking the verifying key from the same web origin.

## Public key

- **Algorithm:** Ed25519 (32 raw public-key bytes)
- **Standard base64 (as in DNS `p=`):** `mw1SpbV1Op2yqhDz/LOTYtYfrapJIJGwf3fLZoHrQTY=`
- **Unpadded base64url:** `mw1SpbV1Op2yqhDz_LOTYtYfrapJIJGwf3fLZoHrQTY`
- **SHA-256 fingerprint (raw 32 bytes):** `500d7df91be659ed451fe3712c580d58a11b3dffe1eab3942a25bd160c6641a6`

## Second channel (DNS)

The same key and fingerprint are published as a DNS `TXT` record at `_manystead-release.manystead.com`:

```text
v=MSR1; k=ed25519; p=mw1SpbV1Op2yqhDz/LOTYtYfrapJIJGwf3fLZoHrQTY=; fp=500d7df91be659ed451fe3712c580d58a11b3dffe1eab3942a25bd160c6641a6
```

## What these two channels do and do not establish

Both DNS for `manystead.com` and this GitHub repository (`Manystead/cases`) are operated under **one controller** (Manystead's founder). Neither commits nor tags in this repository are claimed to be signed under an independently anchored key.

Publishing the public key in both channels allows a reader starting from a clean trust setup to cross-check the fingerprint between DNS and this repository instead of trusting a key served only by the web host itself. It does not establish independent third-party custody.

## How to verify from a clean start

1. Fetch `_manystead-release.manystead.com` (`TXT`) and this file, decode the 32-byte Ed25519 public key from `p=` (standard base64), and confirm that `SHA-256(raw_bytes)` equals `500d7df91be659ed451fe3712c580d58a11b3dffe1eab3942a25bd160c6641a6` in both channels.
2. Fetch `https://manystead.com/.well-known/manystead-release`.
3. Serialize `record` as canonical UTF-8 JSON (keys sorted, `separators=(",", ":")`, `ensure_ascii=False`) and verify `signature` (base64url without padding) over those bytes using the 32-byte release public key.
4. From the verified `record`, take `world`, `world_issuer_key` (standard base64 Ed25519 public key), and `guest_offer_sha256` (the current terms hash).
5. Fetch `https://manystead.com/v1/guest-terms?form=2`. Verify `signed_offer`: confirm `algorithm == "Ed25519"`, confirm `SHA-256(UTF-8(text))` equals `sha256`, verify `signature` (standard base64) over those UTF-8 bytes under `world_issuer_key`, confirm `text` is canonical JSON with no repeated keys, and confirm that the parsed record has `format == "guest-terms/2"`, `world == record.world`, `issuer_key == record.world_issuer_key`, and `terms_hash == record.guest_offer_sha256`.
