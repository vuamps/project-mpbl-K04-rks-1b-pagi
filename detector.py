"""detector.py - mesin deteksi indikator scam (aturan sederhana, bukan AI)."""
import re

OFFICIAL = ["bca.co.id", "klikbca.com", "bri.co.id", "bni.co.id", "bankmandiri.co.id",
            "tokopedia.com", "shopee.co.id", "jne.co.id", "go.id", "ac.id"]
SHORTENERS = ["bit.ly", "tinyurl.com", "cutt.ly", "s.id", "t.ly", "is.gd", "rebrand.ly", "shorturl.at"]
BAD_TLDS = ["xyz", "top", "click", "online", "icu", "site", "vip", "cc", "tk", "link", "biz", "live", "cfd", "buzz"]
CHAT_APPS = ["wa.me", "t.me", "whatsapp.com", "telegram.me"]
URL_RE = re.compile(r"(?:https?://|www\.)[^\s]+|\b[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:com|co\.id|go\.id|ac\.id|id|net|org|xyz|top|click|online|icu|site|vip|cc|tk|link|biz|live|cfd|buzz|ly|me)\b(?:/[^\s]*)?", re.I)
ORG = r"bri|bca|bni|mandiri|jne|j&t|jnt|sicepat|anteraja|shopee|tokopedia|gojek|grab|dana|ovo|pln|bpjs|ojk|polri|kominfo|pos|telkomsel|indosat|xl|bank[^\]]*"
CONTACT = re.compile(r"@|\b(call center|hotline|care|email|alamat|telp|telepon)\b|\b1[45]\d{3}\b|\b(PT|CV)\s", re.I)


def host_of(u):
    u = re.sub(r"^(https?://)?(www\.)?", "", u.lower())
    return re.split(r"[/?#]", u)[0].split(":")[0]


def ends(host, domains):
    return any(host == d or host.endswith("." + d) for d in domains)


def bad_link(u):
    u = re.sub(r"[.,;)!?]+$", "", u)
    h = host_of(u)
    if ends(h, CHAT_APPS) or ends(h, OFFICIAL):
        return False
    if h in SHORTENERS or h.split(".")[-1] in BAD_TLDS:
        return True
    if re.match(r"http://", u, re.I) or re.fullmatch(r"[\d.]+", h) or "-" in h:
        return True
    return bool(re.search(r"klaim|login|verifikasi|update|hadiah|bayar", u, re.I))


def rx(pattern, flags=re.I):
    p = re.compile(pattern, flags)
    return lambda t: bool(p.search(t))


# (id, label, bobot, fungsi_tes)
INDICATORS = [
    ("otp", "Asks for OTP / PIN / password", 5, rx(r"\b(otp|pin|password|kata sandi|kode verifikasi|kode rahasia|cvv)\b")),
    ("advance", "Asks for transfer or upfront fee", 5, rx(r"\b(transfer|deposit|tebusan|uang muka)\b|biaya\s+(admin|administrasi|pendaftaran|pengiriman|klaim|aktivasi)|bayar\w*\s+(biaya|admin)")),
    ("offer", "Unrealistic offer (big prize, high salary)", 4, rx(r"hadiah|undian|memenangkan|pemenang|gratis|voucher|profit|cuan|passive income|tanpa modal|tanpa pengalaman|gaji[^.!]{0,25}juta|penghasilan[^.!]{0,25}juta|\d+% per hari")),
    ("link", "Suspicious link or domain", 4, lambda t: any(bad_link(u) for u in URL_RE.findall(t))),
    ("sender", "Unverified sender / claims to be official", 4, rx(r"\[(?:" + ORG + r")\]|\b(?:kami|saya|ini)\s+(?:dari|adalah)\b|\b(?:petugas|admin|customer service|cs|pihak|kurir)\b")),
    ("outside", "Payment outside the official platform", 4, rx(r"rekening pribadi|e-?wallet pribadi|di luar (aplikasi|platform)|rekening\s+\d{6,}|(dana|ovo|gopay|shopeepay)\s+(ke|nomor)")),
    ("urgency", "Time pressure / urgency", 3, rx(r"segera|sekarang|hari ini|buruan|cepat|terbatas|hangus|diblokir|kedaluwarsa|expired|batas waktu|sebelum|\d+\s*(jam|menit)")),
    ("chat", "Asked to move to WhatsApp / Telegram", 3, rx(r"wa\.me|whatsapp|\bwa\b|telegram|t\.me")),
    ("identity", "No clear identity or company contact", 2, None),  # ditambahkan otomatis di analyze()
    ("social", "Suspicious testimonials / social proof", 2, rx(r"testimoni|terbukti|ribuan (member|orang|peserta)|bukti (tf|transfer|wd|penarikan)")),
    ("grammar", "Odd grammar / punctuation", 1, rx(r"!{2,}|\?{2,}|\.{4,}|\s,|\b[A-Z]{4,}\b.*\b[A-Z]{4,}\b.*\b[A-Z]{4,}\b", 0)),
]

ADVICE = {
    "none": ["No risk indicator found, but stay careful.", "When in doubt, verify through the official app or website."],
    "low": ["Verify the sender through an official channel before acting.", "Do not rush; read the message once more."],
    "medium": ["Do not click links or reply until you verify the sender.", "Contact the organization using the number on its official website.", "Never share OTP, PIN, or password with anyone."],
    "high": ["Do not click any link and do not reply.", "Never share OTP, PIN, or password. Do not transfer any money.", "Block and report the sender (Kominfo / your bank / the platform)."],
}


def analyze(text):
    found = [i for i in INDICATORS if i[3] and i[3](text)]
    if found and not CONTACT.search(text):
        found.append(next(i for i in INDICATORS if i[0] == "identity"))
    total = sum(i[2] for i in found)
    score = round(min(1, total / 20) * 100)
    level = "none" if score == 0 else "low" if score < 30 else "medium" if score < 60 else "high"
    return {
        "indicators": [{"id": i[0], "label": i[1], "weight": i[2]} for i in found],
        "total": total, "score": score, "level": level,
        "category": level.capitalize(), "advice": ADVICE[level],
    }