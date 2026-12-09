import requests, json, random, warnings, hashlib, hmac, time, threading, string, httpx, base64
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

warnings.filterwarnings("ignore")
requests.packages.urllib3.disable_warnings()

# ═══════════════════════════════════════════════════════════════════
#  CONSTANTS
# ═══════════════════════════════════════════════════════════════════
uVer = "2018.4.12f1"
GameVer = "2.133.10"
ReleaseVer = "OB55"
CLIENT_VERSION = GameVer
REGION = "IND"
CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
APP_ID = "100067"
OAUTH_URL = "https://100067.connect.garena.com/oauth/guest/token/grant"
GETLOGIN_HOST = "client.ind.freefiremobile.com"

UaUnity = f"UnityPlayer/{uVer} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
Hkey = CLIENT_SECRET
Akey = Hkey.encode()
Threads = 1          # ek-ek karke account banao (parallel = Garena/DataDome block)
GAP_SECONDS = 4.0    # har account ke beech gap
MAX_CONSEC_FAILS = 6

AES_KEY = b'Yg&tc%DEuh6%Zc^8'
AES_IV  = b'6oyZDr22E3ychjM%'

SharedCookie = (
    "datadome=nmP601L~4DvFBNemgIhE2d3Y~tR68_GHUaV8WhUdKLhjg74S_YsRWpOCnYL8cNtz"
    "58Olr_SEm1GSttQImpJO1j15k2AGGY~bFDp0hfrk6p0Dv_JZSGXJUGhhY_QsQ~5H"
)

UserAgents = [
    "GarenaMSDK/4.0.42(RMX3710 ;Android 15;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(RMX3085 ;Android 13;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A546E ;Android 14;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(SM-A235F ;Android 13;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(CPH2449 ;Android 14;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(V2307 ;Android 14;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(Pixel 6 ;Android 13;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(2201117TG  ;Android 14;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(NTH-NX9 ;Android 13;hi;IND;app 2.132.1 2019118525;)",
    "GarenaMSDK/4.0.42(X6836 ;Android 13;hi;IND;app 2.132.1 2019118525;)",
]

GgreBlob = bytes.fromhex(
    "47475245010101006d020000832363e79711efb391707fad6381be1acaef57ae198e95d7005ec74d16dd406b7d5356f25b38699671436eb29e6c5ffc6107073ea5fbe9795714af5661bed317bb90d6962420a1edb389ad19115a1b6eeb5205173fd7804b7d23418697ed1c288f66acf0701640c7a613ae69464d9404e38b24d595be1c97c4eac6772952fccbc6714a9472629d0609aeb5de0afb1c078390195a8b6cf96f30b27d7c5120f43af278a150830d3e91f9fa89098d0be519e3802b826e67640293352402ad27479581fcf6e5997f4fc7709bdcb129dc803d1c254b8d5bca4cff1a3d021f169b4e133aca832f1c227baaa2f78ff0ce59b9934af15724766aba47d99de62dc3232f04920cc9dabc292bee3ad4c342f3c7aa94021f7b468417a21eb57bb45b23c27de9e3c5c972012cccfc4e4794d0a6d5368bfcbec8a8ba327815d20f9df47c7eb3c99a18e6747cc3ceb1823a8fcf57afcd5aaf3ca536b76a77c3c218c8dc1860a22fcb87a5a9f8c017745e523a1a4ab8a836993515b6040a33936c39f07b2641885cc90e218555c9539ba541896fdca071175a8cbd8157615b788efeca65bb5b81aeb5cdb5f0712d6e1a50016656d6409e1888546c40fd2f01aab95a05da798b48c1bb9fa01b28d949f903bf3428be1506bb724b13b8e04469bda807ca56d5cdd7d78bd804e9041ebef8e992ff41d441196430efb5ce5ebc4c09f08abd966019132e24cfb54d89fb48d84042963501640b6eec1658d8b1455887cbeae2884cd441ffe0ee1d25b353e83668bc870c9ce8e91991a737e962f8d411d08537352b6fb50c1f65596c9faf1262d9a38e9fb509ecc036b3b0e410b7ef100006c692ca3ba025cda9a13dc649d883bee4c68b051161067d432d080e9e6907e11d895aae0d9e2aa9ebe945e3dee4392bfc353fe98f99895b3bbc69f4"
)


# ═══════════════════════════════════════════════════════════════════
#  AES helpers
# ═══════════════════════════════════════════════════════════════════
def aes_encrypt(data, key=AES_KEY, iv=AES_IV):
    return AES.new(key, AES.MODE_CBC, iv).encrypt(pad(data, AES.block_size))

def aes_decrypt(data, key=AES_KEY, iv=AES_IV):
    if not data or len(data) % 16:
        return None
    try:
        try:
            return unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(data),
                         AES.block_size)
        except ValueError:
            return AES.new(key, AES.MODE_CBC, iv).decrypt(data)
    except Exception:
        return None


# ═══════════════════════════════════════════════════════════════════
#  Protobuf helpers
# ═══════════════════════════════════════════════════════════════════
def varint(n):
    if n < 0: n &= (1 << 64) - 1
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n: b |= 0x80
        out.append(b)
        if not n: break
    return bytes(out)

def _wv(v):    return varint(v)
def _fv(n, v): return _wv((n << 3) | 0) + _wv(int(v))
def _fs(n, s):
    b = s.encode() if isinstance(s, str) else bytes(s)
    return _wv((n << 3) | 2) + _wv(len(b)) + b

def serialize(fields):
    out = bytearray()
    for k, v in fields.items():
        if isinstance(v, bool):                 out += _fv(k, 1 if v else 0)
        elif isinstance(v, int):                out += _fv(k, v)
        elif isinstance(v, str):                out += _fs(k, v)
        elif isinstance(v, (bytes, bytearray)): out += _fs(k, bytes(v))
    return bytes(out)

def _rv(buf, off):
    r, s = 0, 0
    while True:
        if off >= len(buf): raise ValueError("eof")
        b = buf[off]; off += 1
        r |= (b & 0x7F) << s
        if not (b & 0x80): return r, off
        s += 7
        if s > 63: raise ValueError("long")

def _decode_len(raw, depth):
    if raw and all(32 <= b < 127 or b in (9, 10, 13) for b in raw):
        try: return raw.decode("utf-8")
        except Exception: pass
    if depth < 4 and len(raw) >= 2:
        try:
            sub, used = _parse(raw, depth + 1)
            if used == len(raw) and sub: return sub
        except Exception: pass
    try: return raw.decode("utf-8")
    except Exception: return raw

def _parse(buf, depth=0):
    out, off = {}, 0
    while off < len(buf):
        try: tag, off = _rv(buf, off)
        except Exception: break
        f, w = tag >> 3, tag & 7
        if f == 0: break
        try:
            if w == 0:
                v, off = _rv(buf, off)
            elif w == 1:
                v = buf[off:off + 8]; off += 8
            elif w == 2:
                ln, off = _rv(buf, off)
                chunk = buf[off:off + ln]; off += ln
                v = _decode_len(chunk, depth)
            elif w == 5:
                v = buf[off:off + 4]; off += 4
            else: break
        except Exception: break
        if f in out:
            out[f] = out[f] + [v] if isinstance(out[f], list) else [out[f], v]
        else:
            out[f] = v
    return out, off

def parse_proto(data):
    try: return _parse(data, 0)[0]
    except Exception: return {}

def first(d, k, default=None):
    v = d.get(k, default)
    if isinstance(v, list): v = v[0] if v else default
    return v

def to_int(v, default=0):
    v = first({0: v}, 0)
    if v is None: return default
    if isinstance(v, int): return v
    if isinstance(v, bytes):
        try: return int(v.decode("ascii", "ignore"))
        except Exception: return default
    try: return int(v)
    except Exception: return default

def to_str(v, default=""):
    v = first({0: v}, 0)
    if v is None: return default
    if isinstance(v, bytes):
        try: return v.decode("utf-8", "ignore")
        except Exception: return default
    return str(v)


# ═══════════════════════════════════════════════════════════════════
#  Version Discovery
# ═══════════════════════════════════════════════════════════════════
def Veraddr():
    r = httpx.get(
        "https://version.ggwhitehawk.com/live/ver.php",
        params={
            "version": "1.132.3",
            "lang": "hi",
            "device": "android",
            "channel": "android",
            "appstore": "googleplay",
            "region": "IND",
            "whitelist_version": "1.3.0",
            "whitelist_sp_version": "1.0.0",
        },
        timeout=15, verify=False,
    )
    d = r.json()
    Ob = d["remote_version"]
    Ver = d["latest_release_version"]
    LoginBp = d["server_url"].replace("https://", "").replace("http://", "").rstrip("/")
    return Ver, Ob, LoginBp


def SanitizeHost(Host):
    if not Host or "whitehawk" in Host or "ppmainecoonghj" in Host:
        return "loginbp.ggblueshark.com"
    return Host


# ═══════════════════════════════════════════════════════════════════
#  ✅ SENKU NAME GENERATOR
#  Format: "SENKU" + random 3-7 chars (letters + digits, mixed case)
#  Free Fire nickname limit is 12 chars → max 5+7 = 12 ✅
# ═══════════════════════════════════════════════════════════════════
def Name(prefix="SENKU"):
    pool = string.ascii_letters + string.digits  # a-zA-Z0-9
    prefix = str(prefix or "SENKU")[:9]
    suffix_len = min(random.randint(3, 7), max(12 - len(prefix), 1))
    suffix = ''.join(random.choices(pool, k=suffix_len))
    return f"{prefix}{suffix}"


def GenPwd():
    return ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=64))


def GenSig(payload):
    return hmac.new(Akey, payload.encode(), hashlib.sha256).hexdigest()


DD_CACHE = {"cookie": None, "ts": 0.0}


def _fresh_datadome(force=False):
    """Garena se fresh DataDome cookie lo. Static cookie expire / IP-bound hoti hai."""
    now = time.time()
    if not force and DD_CACHE["cookie"] and now - DD_CACHE["ts"] < 300:
        return DD_CACHE["cookie"]
    try:
        r = requests.post(
            "https://datadome.garena.com/js/",
            data={
                "jsType": "le",
                "eventCounters": '{"mousemove":1,"click":1,"keydown":11}',
                "ddk": "AE3F04AD3F0D3A462481A337485081",
                "Referer": "https://sso.garena.com/universal/register?locale=en-SG",
                "request": "/universal/register?locale=en-SG",
                "responsePage": "origin",
                "ddv": "5.7.0",
            },
            headers={
                "User-Agent": random.choice(UserAgents),
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": "https://sso.garena.com",
                "Referer": "https://sso.garena.com/",
                "Accept": "application/json, text/plain, */*",
            },
            timeout=15, verify=False,
        )
        j = r.json()
        if j.get("status") == 200 and j.get("cookie"):
            for part in j["cookie"].split(";"):
                part = part.strip()
                if part.startswith("datadome=") and len(part) > len("datadome="):
                    DD_CACHE["cookie"] = part
                    DD_CACHE["ts"] = now
                    return part
    except Exception:
        pass
    return SharedCookie


def _safe_json(r, step):
    """JSON parse se pehle check: HTML / empty / captcha ho to saaf error do."""
    body = r.text or ""
    try:
        return r.json()
    except Exception:
        ct = r.headers.get("content-type", "no-content-type")
        hint = ""
        low = body.lower()
        if "datadome" in low or "captcha" in low or "geo.captcha" in low:
            hint = " [DataDome challenge - server IP block]"
        elif not body.strip():
            hint = " [empty body - IP/rate limit]"
        snippet = body[:160].replace("\n", " ")
        raise RuntimeError(
            f"{step}: non-JSON response HTTP {r.status_code} ({ct}){hint} body={snippet!r}"
        )


def _post_json(url, headers, data, step, tries=3):
    last = None
    for i in range(1, tries + 1):
        try:
            r = requests.post(url, headers=headers, data=data, verify=False, timeout=25)
            return _safe_json(r, step)
        except Exception as e:
            last = e
            if "Cookie" in headers:
                headers["Cookie"] = _fresh_datadome(force=True)
            time.sleep(2.5 * i)
    raise RuntimeError(str(last))


def Reg(AppVer):
    Pwd = GenPwd()
    UaStr = random.choice(UserAgents)
    Url = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    Data = {"app_id": 100067, "client_type": 2, "password": Pwd, "source": 2}
    Text = json.dumps(Data, separators=(',', ':'))
    Sig = GenSig(Text)
    Hdr = {
        "User-Agent": UaStr,
        "Authorization": f"Signature {Sig}",
        "Cookie": _fresh_datadome(),
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Host": "100067.connect.garena.com",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
    }
    j = _post_json(Url, Hdr, Text, "guest:register")
    if "data" in j and "uid" in j["data"]:
        return j["data"]["uid"], Pwd, Sig
    raise Exception(f"Reg failed: {j}")


def Accs(Uid, Pwd, AppVer):
    UaStr = random.choice(UserAgents)
    Url = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    Hdr = {
        "User-Agent": UaStr,
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Host": "100067.connect.garena.com",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
        "Cookie": _fresh_datadome(),
    }
    Prm = {
        "client_id": 100067,
        "client_secret": Hkey,
        "client_type": 2,
        "device_id": "",
        "password": Pwd,
        "response_type": "token",
        "uid": Uid
    }
    payload = json.dumps(Prm, separators=(',', ':'))
    j = _post_json(Url, Hdr, payload, "token:grant")
    if "data" in j and "access_token" in j["data"]:
        return j["data"]["access_token"], j["data"]["open_id"]
    raise Exception(f"Cannot Get Access Token And Open Id {j}")


def EnAes(hex_data):
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    return cipher.encrypt(pad(bytes.fromhex(hex_data), AES.block_size)).hex()


def encode_open_id(open_id):
    ks = [0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
          0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30]
    return ''.join(chr(ord(c) ^ ks[i % len(ks)]) for i, c in enumerate(open_id)).encode('latin1')


# ═══════════════════════════════════════════════════════════════════
#  MajorRegister
# ═══════════════════════════════════════════════════════════════════
def MajReg(Nick, AccessTok, OpenId, Pwd, Host, Ob, game_ver="2.133.10"):
    Url = f"https://{Host}/MajorRegister"

    fields = {
        1:  Nick, 2:  AccessTok, 3:  OpenId,
        5:  102000007, 6: 4, 7: 1, 13: 1,
        14: encode_open_id(OpenId),
        15: "hi", 16: 2,
        20: game_ver, 21: 1, 22: GgreBlob,
    }

    body = serialize(fields)
    Payload = bytes.fromhex(EnAes(body.hex()))

    Hdr = {
        "User-Agent": UaUnity,
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "Authorization": "Bearer",
        "X-GA": "v1 1",
        "X-GA-SV": str(int(time.time())),
        "ReleaseVersion": ReleaseVer,
        "Content-Type": "application/octet-stream",
        "X-Unity-Version": uVer,
        "Host": Host,
        "Connection": "Keep-Alive",
    }

    r = requests.post(Url, headers=Hdr, data=Payload, verify=False, timeout=25)
    if r.status_code != 200:
        print(f"[!] MajorRegister HTTP {r.status_code} body: {r.content[:300]!r}")
    return r


# ═══════════════════════════════════════════════════════════════════
#  INBUILT LOGIN (OAuth + MajorLogin + GetLoginData)
# ═══════════════════════════════════════════════════════════════════
def oauth(uid, password):
    r = requests.post(OAUTH_URL, data={
        "uid": uid, "password": password, "response_type": "token",
        "client_type": "2", "client_secret": CLIENT_SECRET,
        "client_id": APP_ID,
    }, headers={
        "User-Agent": "GarenaMSDK/4.0.19P9(SM-M526B ;Android 13;en;IN;)",
        "Content-Type": "application/x-www-form-urlencoded",
        "Connection": "close",
    }, timeout=20, verify=False)
    if r.status_code != 200:
        raise RuntimeError(f"OAuth HTTP {r.status_code}: {r.text[:200]}")
    j = r.json()
    oid, at = j.get("open_id"), j.get("access_token")
    if not oid or not at:
        raise RuntimeError(f"OAuth missing fields: {j}")
    return oid, at


def _build_major_login(open_id, access_token, platform="4", version=None,
                       lang="en", region=None, client_ip=None, device_id=None):
    now = str(datetime.now())[:-7]
    fields = {
        3: now, 4: "free fire", 5: 1, 7: CLIENT_VERSION,
        8: "Android OS 10 / API-29 (QP1A.190711.020/1617006012)",
        9: "Handheld", 10: "Vi India", 11: "WIFI",
        12: 1600, 13: 720, 14: "320",
        15: "ARM64 FP ASIMD AES | 2301 | 8", 16: 2799,
        17: "PowerVR Rogue GE8320",
        18: "OpenGL ES 3.2 build 1.11@5425693",
        19: "Google|9f7d6b8b-b10c-454a-852d-06332cd498eb",
        20: "151.158.158.220", 21: "en",
        22: open_id, 23: str(platform), 24: "Handheld",
        25: "realme RMX2189", 26: REGION,
        29: access_token, 30: 1, 41: "Vi India", 42: "WIFI",
        57: "1ac4b80ecf0478a44203bf8fac6120f5",
        60: 19799, 61: 2536, 62: 5056, 64: 2768,
        65: 19999, 66: 2536, 67: 19799, 73: 1,
        74: "/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/lib/arm64",
        76: 2,
        77: "38f4751a330688ab124c2c804cec90a5|/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/base.apk",
        78: 2, 79: 2, 81: "64", 83: "2019118527",
        86: "OpenGLES3", 87: 3071, 88: 4, 92: 67920, 93: "android_max",
        94: "KqsHT+UrR1HKqb6+1db+Ofei+NtZr2+hbiBo3yKDL8w+8E3S5qF2IgEEe1fFQFyHRzl4iyHjHp+QsfeLbjJ6+DidTiKxm0ak2uYYa6QR4nAUdlZR",
        95: 111107, 96: '{"cur_rate":null,"support_etc2":true}',
        97: 1, 98: 1, 99: str(platform), 100: str(platform), 102: "",
        104: 83812, 105: 1,
        106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
        107: "1.9393e7b8e53e8aeb",
    }
    if version:   fields[7]  = version
    if device_id: fields[19] = device_id
    if client_ip: fields[20] = client_ip
    if lang:      fields[21] = lang
    if region:    fields[26] = str(region).upper()
    return serialize(fields)


def _extract_major(raw):
    candidates = []
    dec = aes_decrypt(raw)
    if dec: candidates.append(dec)
    if len(raw) > 64:
        candidates.append(raw[64:])
        d2 = aes_decrypt(raw[64:])
        if d2: candidates.append(d2)
    candidates.append(raw)

    for buf in candidates:
        root = parse_proto(buf)
        jwt_v = first(root, 8)
        if isinstance(jwt_v, bytes):
            try: jwt_v = jwt_v.decode("utf-8", "ignore")
            except Exception: jwt_v = None
        if not (isinstance(jwt_v, str) and jwt_v.count(".") == 2
                and len(jwt_v) > 100):
            continue

        def _b(f):
            v = first(root, f)
            if isinstance(v, (bytes, bytearray)) and len(v) == 16:
                return bytes(v)
            if isinstance(v, str) and len(v) == 32:
                try: return bytes.fromhex(v)
                except Exception: pass
            return None

        key, iv = _b(22), _b(23)
        if not key or not iv:
            continue
        acc_id = to_int(first(root, 1))
        srv_t  = to_int(first(root, 21), int(time.time()))
        return jwt_v, key, iv, acc_id, srv_t

    raise RuntimeError("JWT / session keys not found in MajorLogin response")


def major_login(open_id, access_token, host=None, platform="4"):
    body = aes_encrypt(_build_major_login(open_id, access_token, platform))

    hosts_to_try = []
    if host:
        hosts_to_try.append(host)
    hosts_to_try += [
        "loginbp.ggblueshark.com",
        "loginbp.common.ggbluefox.com",
        "loginbp.ggpolarbear.com",
    ]
    seen, ordered = set(), []
    for h in hosts_to_try:
        if h and h not in seen:
            seen.add(h); ordered.append(h)

    last_err = None
    for h in ordered:
        url = f"https://{h}/MajorLogin"
        try:
            r = requests.post(url, data=body, headers={
                "Host": h,
                "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                "Accept": "*/*", "X-GA-SV": str(int(time.time())),
                "Authorization": "Bearer ", "X-GA": "v1 1",
                "ReleaseVersion": ReleaseVer,
                "Content-Type": "application/x-www-form-urlencoded",
                "X-Unity-Version": "2018.4.12f1",
                "Content-Length": str(len(body)),
            }, timeout=30, verify=False)

            if r.status_code != 200:
                last_err = f"{h}: HTTP {r.status_code}"
                continue

            return _extract_major(r.content)
        except Exception as e:
            last_err = f"{h}: {e}"
            continue

    raise RuntimeError(f"MajorLogin failed: {last_err}")


def _login_data_fields(jwt, open_id, platform="4", version=None, lang="en",
                       region=None, client_ip=None, device_id=None):
    fields = {
        3: time.strftime("%Y-%m-%d %H:%M:%S"),
        4: "free fire", 5: 1, 7: CLIENT_VERSION,
        8: "Android OS 15 / API-35", 9: "Handheld",
        10: "airtel", 11: "CarrierDataNetwork",
        12: 2400, 13: 1080, 14: "400",
        15: "ARM64 FP ASIMD AES | 4800 | 8", 16: 7461,
        17: "Adreno (TM) 710", 18: "OpenGL ES 3.2",
        19: "Google|0ea5b865-94e6-42dd-9f40-f52a63378bc7",
        20: "27.59.76.15", 21: "en",
        22: open_id, 23: str(platform), 24: "Handheld",
        25: "motorola moto g96 5G", 26: REGION,
        29: jwt, 30: 1, 41: "airtel", 42: "4G",
        57: "1ac4b80ecf0478a44203bf8fac6120f5",
        60: 111316, 61: 73226, 62: 690, 64: 73354,
        65: 111316, 66: 73354, 67: 111316, 73: 3,
        74: "/data/app/arm64", 76: 2, 77: "apk", 78: 2, 79: 2,
        81: "64", 83: "2019118527", 85: 3, 86: "OpenGLES3",
        87: 4095, 88: 4, 90: "New Delhi", 91: "DL", 92: 12573,
        93: "android_max",
        94: "KqsHT0wswggWbev04P17TGvl/w+c875HviaAj4qL+YhymI7Psonj/aQgNTNLf+4nm1LzYE6DxxzpZH9FX0Kt119zYuGdivC/V7aWpj4/HNhVAwJy",
        95: 111107, 96: '{"cur_rate":[60,90,120,144],"support_etc2":true}',
        97: 1, 99: "0", 100: str(platform), 102: "",
        104: 95926, 105: 1,
        106: "https://dl.cdn.freefiremobile.com/live/ABHotUpdates/|https://dl-core.cdn.freefiremobile.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
        107: "1.7a99d677ab872769",
    }
    if version:   fields[7]  = version
    if device_id: fields[19] = device_id
    if client_ip: fields[20] = client_ip
    if lang:      fields[21] = lang
    if region:    fields[26] = str(region).upper()
    return fields


def get_login_data(jwt, open_id, platform="4"):
    body = aes_encrypt(serialize(_login_data_fields(jwt, open_id, platform)))
    r = requests.post(f"https://{GETLOGIN_HOST}/GetLoginData", data=body, headers={
        "Host": GETLOGIN_HOST,
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*", "X-GA-SV": str(int(time.time())),
        "Authorization": f"Bearer {jwt}",
        "X-GA": "v1 1", "ReleaseVersion": ReleaseVer,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Content-Length": str(len(body)),
    }, timeout=20, verify=False)
    if r.status_code != 200:
        raise RuntimeError(f"GetLoginData HTTP {r.status_code}")

    raw = r.content
    for off in (0, 64):
        if len(raw) <= off: continue
        root = parse_proto(raw[off:])
        online = to_str(first(root, 14))
        if online and ":" in online:
            return {
                "online":   online,
                "region":   to_str(first(root, 3), REGION).upper(),
                "nickname": to_str(first(root, 4), ""),
                "info_addrs": to_str(first(root, 32), ""),
            }
    raise RuntimeError("no online_ip_port in GetLoginData")


def FullLogin(uid, pwd, open_id, access_token, host):
    try:
        jwt, key, iv, acc_id, srv_t = major_login(
            open_id, access_token, host=host, platform="4")
        try:
            gld = get_login_data(jwt, open_id, "4")
            online = gld["online"]
            region = gld["region"]
            nickname = gld["nickname"]
            info_addrs = gld.get("info_addrs", "")
        except Exception as e:
            online = f"(GetLoginData failed: {e})"
            region = REGION
            nickname = ""
            info_addrs = ""
        return {
            "ok": True,
            "account_id": acc_id,
            "online": online,
            "region": region,
            "nickname": nickname,
            "info_addrs": info_addrs,
            "jwt": jwt,
            "key": key.hex(),
            "iv": iv.hex(),
            "srv_t": srv_t,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ═══════════════════════════════════════════════════════════════════
#  Account Generator (main flow)
# ═══════════════════════════════════════════════════════════════════
def Gen(Ver, Ob, Host, prefix="SENKU"):
    Host = SanitizeHost(Host)
    Nick = Name(prefix)
    Uid, Pwd, Sig = Reg(Ver)
    AccessTok, OpenId = Accs(Uid, Pwd, Ver)

    versions = [GameVer, "2.132.4", "2.132.0"]
    Resp = None
    used_ver = None
    for gv in versions:
        Resp = MajReg(Nick, AccessTok, OpenId, Pwd, Host, Ob, game_ver=gv)
        if Resp.status_code == 200:
            print(f"[+] MajorRegister OK with GameVer={gv}")
            used_ver = gv
            break
        print(f"[!] GameVer={gv} failed (HTTP {Resp.status_code}), trying next...")

    accActive = "No"
    inGameUid = ""
    online_srv = ""
    info_srv = ""
    region = REGION
    nickname = ""
    login = {}

    if Resp and Resp.status_code == 200:
        accActive = "Active"
        time.sleep(3)
        login = FullLogin(Uid, Pwd, OpenId, AccessTok, Host)
        if login["ok"]:
            inGameUid = str(login["account_id"])
            online_srv = login["online"]
            region = login["region"]
            nickname = login["nickname"]
            info_srv = login.get("info_addrs", "")
        else:
            print(f"[!] FullLogin failed: {login['error']}")

    print(f"  Name      => {Nick}")
    print(f"  UiD       => {Uid}")
    print(f"  Pw        => {Pwd}")
    print(f"  Accs Tok  => {AccessTok}")
    print(f"  Open Id   => {OpenId}")
    print(f"  GameVer   => {used_ver if used_ver else 'none OK'}")
    print(f"  Status    => {Resp.status_code if Resp else 'N/A'}")
    print(f"  Acc       => {accActive}")
    if inGameUid:
        print(f"  InGame Uid : {inGameUid}")
    if nickname:
        print(f"  Nickname   : {nickname}")
    if online_srv:
        print(f"  Online     : {online_srv}")
    if Resp and Resp.status_code != 200:
        print(f"  Body      => {Resp.content[:200]!r}")
    print()

    # Structured result (RunMe + app.py dono isi dict ko use karte hain)
    jwt = login.get("jwt", "") if login.get("ok") else ""
    key_hex = login.get("key", "") if login.get("ok") else ""
    iv_hex = login.get("iv", "") if login.get("ok") else ""
    return {
        "name": Nick,
        "uid": str(Uid),
        "password": Pwd,
        "open_id": OpenId,
        "access_token": AccessTok,
        "account_id": inGameUid,
        "ingame_uid": inGameUid,
        "nickname": nickname or Nick,
        "region": region,
        "online": online_srv,
        "functional_addrs": online_srv,
        "informational_addrs": info_srv,
        "server_url": "",
        "server_time": login.get("srv_t") or int(time.time()),
        "game_ver": used_ver or "",
        "active": bool(accActive == "Active" and jwt),
        "registered": accActive == "Active",
        "jwt": jwt, "jwt_token": jwt, "token": jwt,
        "aes_ak": key_hex, "iv_i": iv_hex,
        "_key_hex": key_hex, "_iv_hex": iv_hex,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


# ═══════════════════════════════════════════════════════════════════
#  Login payload builder (app.py ke login flow ke liye)
# ═══════════════════════════════════════════════════════════════════
def build_login_and_data_payloads(access_token, open_id, platform="4", version=None,
                                  lang_code="en", region=None, client_ip=None,
                                  device_id=None, jwt=None):
    """
    Returns (major_login_payload, get_login_data_payload) — dono AES encrypted bytes.
    GetLoginData me JWT chahiye hota hai; jwt abhi nahi mila toh access_token placeholder
    rehta hai — JWT milne ke baad is function ko jwt=... ke saath dobara call karo.
    """
    major = aes_encrypt(_build_major_login(
        open_id, access_token, platform, version=version, lang=lang_code,
        region=region, client_ip=client_ip, device_id=device_id))
    login = aes_encrypt(serialize(_login_data_fields(
        jwt or access_token, open_id, platform, version=version, lang=lang_code,
        region=region, client_ip=client_ip, device_id=device_id)))
    return major, login


# ═══════════════════════════════════════════════════════════════════
#  AccountGenerator — dashboard (app.py) yahi use karta hai.
#  Account banana ka ek hi tareeka: upar wala Gen() flow (gen.py).
# ═══════════════════════════════════════════════════════════════════
class AccountGenerator:
    @staticmethod
    def generate_batch(count, region="IND", prefix="SENKU", active_mode=True,
                       callback=None, max_attempts=None):
        """
        count accounts banata hai (Gen() se) aur list of dict return karta hai.
        active_mode=True  -> sirf wahi accounts jo register + login (JWT mila) ho chuke hain.
        active_mode=False -> registered accounts bhi le leta hai (JWT ke bina).
        region: gen.py khud apne IND flow se register karta hai; asli region GetLoginData
                se aata hai aur account['region'] me milta hai.
        """
        def say(msg):
            if callback:
                try: callback(msg)
                except Exception: pass

        count = int(count)
        if count < 1:
            return []

        try:
            Ver, Ob, Host = Veraddr()
            Host = SanitizeHost(Host)
        except Exception as e:
            say(f"[ERR] Version server error: {e}")
            return []
        say(f"[GEN] Host={Host} | GameVer={GameVer} | target={count} (gen.py)")

        done, attempts, consec_fail = [], 0, 0
        limit = int(max_attempts or max(count * 3, count + 3))
        while len(done) < count and attempts < limit:
            attempts += 1
            try:
                acc = Gen(Ver, Ob, Host, prefix)   # ek waqt mein ek account
            except Exception as e:
                consec_fail += 1
                say(f"[WARN] Account attempt failed: {type(e).__name__}: {e}")
                if consec_fail >= MAX_CONSEC_FAILS:
                    say(f"[ERR] {consec_fail} lagatar fail. Server IP shayad block hai "
                        f"(DataDome). Thodi der baad ya dusre region/host se try karo.")
                    break
                time.sleep(min(5 * consec_fail, 30))
                continue
            consec_fail = 0
            if not acc or not acc.get("uid"):
                continue
            ok_acc = acc["active"] if active_mode else acc["registered"]
            if not ok_acc:
                say(f"[WARN] {acc.get('name')} active nahi hua, next try")
                time.sleep(GAP_SECONDS)
                continue
            done.append(acc)
            say(f"Account generated {len(done)}/{count} · {acc['name']} (uid {acc['uid']})")
            if len(done) < count:
                time.sleep(GAP_SECONDS)

        if len(done) < count:
            say(f"[WARN] Sirf {len(done)}/{count} accounts ban paye")
        return done[:count]


def main(count=1):
    Ver, Ob, Host = Veraddr()
    Host = SanitizeHost(Host)
    print(f"[*] Using Host={Host} | GameVer={GameVer}")
    for i in range(count):
        try:
            Gen(Ver, Ob, Host)
        except Exception as e:
            print(f"Error: {e}")
        if i < count - 1:
            time.sleep(GAP_SECONDS)


if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    main(n)