"""AES-256-GCM en PBKDF2 zonder externe pakketten; komt overeen met Web Crypto in de site."""
import hashlib, os, struct
S = [0]*256
def _init():
    p = q = 1
    while True:
        p = (p ^ (p << 1) ^ (0x1b if p & 0x80 else 0)) & 255
        q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 255
        if q & 0x80: q ^= 9
        r = lambda x, n: ((x << n) | (x >> (8-n))) & 255
        S[p] = q ^ r(q,1) ^ r(q,2) ^ r(q,3) ^ r(q,4) ^ 0x63
        if p == 1: break
    S[0] = 0x63
_init()
X2 = [((x << 1) ^ (0x1b if x & 128 else 0)) & 255 for x in range(256)]

def _uitbreiden(k):
    w = [list(k[i:i+4]) for i in range(0, 32, 4)]; rc = 1
    for i in range(8, 60):
        t = list(w[-1])
        if i % 8 == 0:
            t = [S[t[1]] ^ rc, S[t[2]], S[t[3]], S[t[0]]]; rc = X2[rc]
        elif i % 8 == 4: t = [S[x] for x in t]
        w.append([a ^ b for a, b in zip(w[i-8], t)])
    return [sum(w[i:i+4], []) for i in range(0, 60, 4)]

def _blok(rk, m):
    s = [a ^ b for a, b in zip(m, rk[0])]
    for r in range(1, 15):
        s = [S[s[(i + 4*(i % 4)) % 16]] for i in range(16)]
        if r < 14:
            u = []
            for c in range(0, 16, 4):
                a = s[c:c+4]; t = a[0] ^ a[1] ^ a[2] ^ a[3]
                u += [a[i] ^ t ^ X2[a[i] ^ a[(i+1) % 4]] for i in range(4)]
            s = u
        s = [a ^ b for a, b in zip(s, rk[r])]
    return bytes(s)

def _ghash(h, data):
    h = int.from_bytes(h, "big"); y = 0
    for i in range(0, len(data), 16):
        x = y ^ int.from_bytes(data[i:i+16], "big"); z = 0; v = h
        for b in range(127, -1, -1):
            if x >> b & 1: z ^= v
            v = (v >> 1) ^ (0xe1 << 120 if v & 1 else 0)
        y = z
    return y.to_bytes(16, "big")

def gcm(key, iv, tekst, aad=b""):
    rk = _uitbreiden(key); vul = lambda d: d + bytes(-len(d) % 16)
    uit = bytearray()
    for i in range(0, len(tekst), 16):
        k = _blok(rk, iv + struct.pack(">I", i//16 + 2))
        uit += bytes(a ^ b for a, b in zip(tekst[i:i+16], k))
    t = _ghash(_blok(rk, bytes(16)), vul(aad) + vul(bytes(uit)) + struct.pack(">QQ", len(aad)*8, len(tekst)*8))
    return bytes(uit) + bytes(a ^ b for a, b in zip(t, _blok(rk, iv + b"\0\0\0\1")))

def sleutel(geheim, zout, rondes):
    return hashlib.pbkdf2_hmac("sha256", geheim.encode(), zout, rondes, 32)

# Bekende testvectoren (GCM-specificatie, testgeval 14 en 13)
assert gcm(bytes(32), bytes(12), bytes(16)).hex() == "cea7403d4d606b6e074ec5d3baf39d18d0d1c8a799996bf0265b98b5d48ab919"
assert gcm(bytes(32), bytes(12), b"").hex() == "530f8afbc74536b9a963b4f1c4cb738b"
