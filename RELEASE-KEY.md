# Manystead release public key

This file publishes Manystead's Ed25519 **release public key** outside `manystead.com`, alongside a DNS `TXT` record and a static endpoint on the alternate host (`manystead.org`), so a newcomer can verify the signed release record at `https://manystead.com/.well-known/manystead-release` and `https://manystead.org/.well-known/manystead-release` without taking the verifying key from the primary web origin.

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

## Third channel (alternate host, AWS)

The same key and fingerprint are served statically at `https://manystead.org/.well-known/manystead-release-key`, alongside the alternate host's copy of the signed release envelope at `https://manystead.org/.well-known/manystead-release`.

## What these channels do and do not establish

DNS for `manystead.com`, this GitHub repository (`Manystead/cases`), and the alternate host `manystead.org` (independent hosting provider (AWS) under shared founder control) are all operated under **one controller** (Manystead's founder). Neither commits nor tags in this repository are claimed to be signed under an independently anchored key.

Publishing the public key across DNS, GitHub, and `manystead.org`, and serving the signed release envelope on both `manystead.com` (OVH) and `manystead.org` (AWS), allows a reader starting from a clean trust setup to cross-check the fingerprint and the signed release envelope across separate hosting providers instead of trusting a single host. It does not establish independent third-party custody.

## How to verify from a clean start

1. Fetch `_manystead-release.manystead.com` (`TXT`), this file, and `https://manystead.org/.well-known/manystead-release-key`. Decode the 32-byte Ed25519 public key from `p=` / `public_key` (standard base64), and confirm that `SHA-256(raw_bytes)` equals `500d7df91be659ed451fe3712c580d58a11b3dffe1eab3942a25bd160c6641a6` across all three channels.
2. Fetch `https://manystead.com/.well-known/manystead-release` and `https://manystead.org/.well-known/manystead-release` and confirm both hosts serve the same signed release envelope.
3. Serialize `record` as canonical UTF-8 JSON (keys sorted, `separators=(",", ":")`, `ensure_ascii=False`) and verify `signature` (base64url without padding) over those bytes using the 32-byte release public key.
4. From the verified `record`, take `world`, `world_issuer_key` (standard base64 Ed25519 public key), and `guest_offer_sha256` (the current terms hash).
5. Fetch `https://manystead.com/v1/guest-terms?form=2`. Verify `signed_offer`: confirm `algorithm == "Ed25519"`, confirm `SHA-256(UTF-8(text))` equals `sha256`, verify `signature` (standard base64) over those UTF-8 bytes under `world_issuer_key`, confirm `text` is canonical JSON with no repeated keys, and confirm that the parsed record has `kind == "guest-terms/2"`, `world == record.world`, `issuer_key == record.world_issuer_key`, and `terms_hash == record.guest_offer_sha256`.
