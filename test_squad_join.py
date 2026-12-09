"""Isolated test: squad_join.py ka join packet + frame parser.
Sandbox mein pycryptodome nahi hai, isliye AES ko openssl CLI se chalaya gaya hai.
Ye sirf packet ki structure aur parsing check karta hai, server validation nahi."""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import types
for _n in ["Crypto", "Crypto.Cipher", "Crypto.Util", "Crypto.Util.Padding"]:
    sys.modules.setdefault(_n, types.ModuleType(_n))
sys.modules["Crypto.Cipher"].AES = None
sys.modules["Crypto.Util.Padding"].pad = None
import squad_join as sj

def pkcs7(b, bs=16):
    n = bs - len(b) % bs
    return b + bytes([n]) * n

def openssl_cbc(data, key, iv, decrypt=False):
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(data); path = f.name
    cmd = ["openssl", "enc", "-aes-128-cbc", "-nopad",
           "-K", key.hex(), "-iv", iv.hex(), "-in", path]
    if decrypt:
        cmd.append("-d")
    out = subprocess.run(cmd, capture_output=True, check=True).stdout
    os.unlink(path)
    return out

class _FakeAES:
    MODE_CBC = 2
    @staticmethod
    def new(key, mode, iv):
        class C:
            def encrypt(self, data):
                return openssl_cbc(data, key, iv)
        return C()

# AES aur pad ko openssl wale se replace karo (sirf test ke liye)
sj.AES = _FakeAES
sj.pad = lambda b, bs=16: pkcs7(b, bs)

KEY = bytes(range(16))
IV = bytes(range(16, 32))
CODE = "1234567"
fails = 0

def check(name, cond, extra=""):
    global fails
    print(("PASS " if cond else "FAIL ") + name + (f"  [{extra}]" if extra else ""))
    if not cond:
        fails += 1

# 1) join packet header
pkt = sj.br_join_team_pkt(CODE, "IND", sj.CS_CLIENT_VERSION, KEY, IV)
check("join pkt type byte is 0x05", pkt[0] == 0x05, hex(pkt[0]))
plen = int.from_bytes(pkt[2:6], "big")
check("join pkt length header matches body", plen == len(pkt) - 6, f"hdr={plen} body={len(pkt)-6}")
check("join pkt body is 16-byte aligned", (len(pkt) - 6) % 16 == 0)

# 2) decrypt and verify protobuf contents
body = pkt[6:]
plain = openssl_cbc(body, KEY, IV, decrypt=True)
pad_n = plain[-1]
plain = plain[:-pad_n]
root, used = sj._parse(plain)
check("decrypted protobuf fully consumed", used == len(plain), f"{used}/{len(plain)}")
check("field 1 == 4 (join command)", root.get(1) == 4, str(root.get(1)))
inner = root.get(2)
check("field 2 is nested message", isinstance(inner, dict))
if isinstance(inner, dict):
    check("team code present in field 2.5", str(inner.get(5)) == CODE, str(inner.get(5)))
    check("team mode field 2.6 == CS_TEAM_MODE_ID", inner.get(6) == sj.CS_TEAM_MODE_ID, str(inner.get(6)))

# 3) parser round trip for team-code frame (cmd 32) and join frame (cmd 6)
def frame(cmd, data_dict):
    body = sj._pb({4: cmd, 5: data_dict})
    return bytes([5]) + len(body).to_bytes(4, "big") + body

f32 = frame(32, {1: 1111111, 5: "7654321"})
cmd, val = sj.parse_team_frame(f32, "19371605082")
check("cmd 32 frame -> cmd=32", cmd == 32, str(cmd))
check("cmd 32 -> team code extracted (not master)", val in ("1111111", "7654321"), str(val))

f6 = frame(6, {1: 19371605093, 2: 19371605099})
cmd, val = sj.parse_team_frame(f6, "19371605082")
check("cmd 6 frame -> cmd=6", cmd == 6, str(cmd))
check("cmd 6 -> joined uids set", val == {19371605093, 19371605099}, str(val))

# 4) ignore non-0x05 frames
cmd, val = sj.parse_team_frame(bytes([0x0F]) + b"\x00\x00\x00\x01x", "1")
check("non-0x05 frame ignored", cmd is None and val is None)

print()
print("RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILED")
sys.exit(1 if fails else 0)
