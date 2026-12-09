"""Squad join-by-team-code helpers (ported from all.py).
Leader create karta hai -> server team code (cmd 32) bhejta hai ->
baaki bots br_join_team_pkt se code ke zariye join karte hain. Invite nahi."""
import time
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

def region_byte(region):
    reg = str(region or "IND").upper()
    if reg == "IND":
        return 0x14
    if reg == "BD":
        return 0x19
    return 0x15


CS_TEAM_MODE_ID = 6
CS_CLIENT_VERSION = "2.133.21"

# ── squad protobuf helpers ─────────────────────────────────────────────────
_C_S1 = "0200044B122D3B02010000000000000000000000000000E3172CED00"
_C_14_1 = b"\x32" + bytes([len(_C_S1)]) + _C_S1.encode() + b"\x30\x30" * 3
_C_14_3 = bytes.fromhex(
    "7e585c521207074f5d030c5c545104570455070f0a555a085201095701025b560601545606010f07100802487d5c4043481e07"
    "1f081a1709034c0757787500566b45627e7a6548407565577a700e7708627a047e7e041005447b5d655070547e437c607f7656"
    "5675704e5877525b5a5b515662410a105f5c5a4c1e637f1c7147430b4f6c557778605b67416b50635850500056575e005a7606"
    "057005067e0c15060045455e56447a665a6672694b5046524b057b79427c715560577b575f0a120e4b470e631b536262186b0f"
    "73406359475343795c481d7918564b47790c13054d1d714b5d75451740515f7e586d414e40595a03000e654e0741507a091b08"
    "4c6668777b1c4c676517505d6e7a4c4e7d7c791f5269057f42440207041005004d7e5c5977037d4a631f560255026b7a647e6b"
    "0007015503746353500e1a0048701a0153626506774f18065e0558610457421856007313771b60010b140745554d7f50477d68"
    "770662600646696876026242541c4a49037f74750a1204074f487402135059457f517b415266604a434506064e79004c5a7b4f"
    "700d14044a58454a5a7c5e5f5b764354425e1267735041537d6041180a6d694305"
)
_C_14_7 = bytes.fromhex("1d02474b420204030506171d677c716374687d5f557051565753")
_C_14_11 = b"\x03" + (
    "bbSQ69i8H3F5AdV2KyoVlWj2cgPtsEL3Pi8QcWkc/NJiGxtxXsmeZDDwFPKPbvd56sULGeaD3qha9S6hKIkIb3oXVAAFErlI76uU2p2AqNdJyaucxz1ba5ecHPCBohQR6E5Y1UzpsgpxutURpI8pbqY0tCpeL1bOT+F5UaysgFmTeoIalHxxEYPQx7OVJHElCV5el0vpIs98JSA3nB8FWin6ckz5Fd0sG4n2g0B7OUOvcreqilCT737xI24wPxLdidSr1AJ2MK0/m3ugV1iqzPXhttKyvfmMNVY8DoXBBUcYt3vpK7mgbnietrOqJIbJC3O4ygX6IWl/hkp+ngsjfeOZSornpzFnxM/kkqZgZjVOweXe61FRU6JsGSeTeY63kqA/mbCPfdwodSYJE2hXfVJofxRG1644gFPYRkCPUjJazd2l9WAh9kd86kYbjphbxwz55ciWvZ3sDJR11W96ezyxJPhJPD8FQoQVmno6BP4e7QI1xe+h35bkS1epZq6K6xUP5YtHFvqbhARMNQKUYYzXQWRFMNL1JgAeMJNO0+eCPL57+RXzRKtlgM/rVsIWhNw8Oo9SdP+7wsGrMK+HIOJaF1apAXNRQ9mCqxI="
).encode()


def _vi(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def _one(field, v):
    if isinstance(v, dict):
        body = _pb(v)
        return _vi((field << 3) | 2) + _vi(len(body)) + body
    if isinstance(v, int):
        return _vi(field << 3) + _vi(v)
    if isinstance(v, (str, bytes)):
        b = v.encode() if isinstance(v, str) else v
        return _vi((field << 3) | 2) + _vi(len(b)) + b
    raise TypeError(type(v))


def _pb(fields):
    out = bytearray()
    for f, v in fields.items():
        if isinstance(v, list):
            for it in v:
                out += _one(f, it)
        else:
            out += _one(f, v)
    return bytes(out)


def _br_frame(ptype, region, proto, key, iv):
    enc = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(proto, 16))
    return bytes([ptype, region_byte(region)]) + len(enc).to_bytes(4, "big") + enc


def _br_idc(reg, pings=(102, 106)):
    return [{1: "IDC1", 2: pings[0], 3: reg},
            {1: "IDC2", 2: pings[1], 3: reg}]



def br_join_team_pkt(code, region, client_version, key, iv):
    reg = str(region or "IND").upper()
    field9 = {1: _C_14_1, 2: 40, 3: _C_14_3, 4: "w\\Z]", 6: 12, 7: _C_14_7,
              8: client_version or CS_CLIENT_VERSION, 9: CS_TEAM_MODE_ID,
              10: 2, 11: _C_14_11}
    f = {1: 4, 2: {
        4: bytes.fromhex("01"),                        # CS Ranked — Bermuda only
        5: str(code), 6: CS_TEAM_MODE_ID, 8: 1,
        9: field9,
        11: _br_idc(reg, (99, 136)),
        13: "en", 16: bytes.fromhex("374f521955"),
        20: [{1: 3, 2: 377}, {1: 4, 2: 391}, {1: 5, 2: 159},
             {1: 29, 2: 200}, {1: 22, 2: 92},  {1: 14, 2: 144}, {1: 21}],
        27: {1: 2, 2: 4}}}
    return _br_frame(0x05, reg, _pb(f), key, iv)


# ── minimal protobuf reader (incoming frames plaintext hote hain) ──
def _rv(buf, off):
    r, s = 0, 0
    while True:
        if off >= len(buf):
            raise ValueError("eof")
        b = buf[off]; off += 1
        r |= (b & 0x7F) << s
        if not (b & 0x80):
            return r, off
        s += 7
        if s > 63:
            raise ValueError("long")


def _val(raw, depth):
    if raw and all(32 <= b < 127 for b in raw):
        return raw.decode("ascii")
    if depth < 4 and len(raw) >= 2:
        try:
            sub, used = _parse(raw, depth + 1)
            if used == len(raw) and sub:
                return sub
        except Exception:
            pass
    return raw


def _parse(buf, depth=0):
    out, off = {}, 0
    while off < len(buf):
        try:
            tag, off = _rv(buf, off)
        except Exception:
            break
        f, w = tag >> 3, tag & 7
        if f == 0:
            break
        try:
            if w == 0:
                v, off = _rv(buf, off)
            elif w == 1:
                v = buf[off:off + 8]; off += 8
            elif w == 2:
                ln, off = _rv(buf, off)
                v = _val(buf[off:off + ln], depth); off += ln
            elif w == 5:
                v = buf[off:off + 4]; off += 4
            else:
                break
        except Exception:
            break
        if f in out:
            out[f] = out[f] + [v] if isinstance(out[f], list) else [out[f], v]
        else:
            out[f] = v
    return out, off


def _first(d, k):
    v = d.get(k)
    if isinstance(v, list):
        v = v[0] if v else None
    return v


def _extract_code(root, master_id):
    """Leader ke squad packet se team code nikalta hai (all.py ki logic)."""
    cands = []
    r5 = _first(root, 5)
    if isinstance(r5, dict):
        for k in (1, 2, 3, 4, 5, 6, 11):
            v = _first(r5, k)
            if isinstance(v, (str, int)):
                cands.append(str(v))
    for k in (1, 2, 3):
        v = _first(root, k)
        if isinstance(v, (str, int)):
            cands.append(str(v))
    for c in cands:
        if not c or c == str(master_id):
            continue
        if c.isdigit() and len(c) >= 12:
            continue
        return c
    return None


def _collect_ints(obj, acc):
    if isinstance(obj, dict):
        for v in obj.values():
            _collect_ints(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            _collect_ints(v, acc)
    elif isinstance(obj, int):
        acc.add(obj)
    elif isinstance(obj, str) and obj.isdigit() and 6 <= len(obj) <= 15:
        acc.add(int(obj))
    return acc


def parse_team_frame(data, own_uid):
    """Incoming 0x05 frame: [05][len4][plaintext protobuf].
    Returns (cmd, value): cmd 32 -> team code (str|None), cmd 6 -> set of joined uids."""
    if not data or len(data) < 5 or data[0] != 0x05:
        return None, None
    plen = int.from_bytes(data[1:5], "big")
    payload = bytes(data[5:5 + plen])
    root, _ = _parse(payload)
    cmd = _first(root, 4)
    if cmd == 32:
        return 32, _extract_code(root, own_uid)
    if cmd == 6:
        return 6, _collect_ints(_first(root, 5) or {}, set())
    return cmd, None


def br_start_squad_pkt(uid, region, key, iv):
    reg = str(region or "IND").upper()
    return _br_frame(0x05, reg,
                     _pb({1: 9, 2: {1: int(uid), 7: _br_idc(reg)}}),
                     key, iv)
