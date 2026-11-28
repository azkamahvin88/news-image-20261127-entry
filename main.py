#!/usr/bin/env python3
"""The World in One Day - Friday 27 November 2026.

A one-page newspaper front page: 48 verified stories from Friday
27 November 2026, 11 drawn scenes, a world map, a UTC timeline and a
date check. Pure Python standard library only: this file parses the
DejaVu TrueType fonts itself, rasterises glyphs with 2x supersampling,
paints flat vector scenes and writes a deterministic PNG.

Run:  python3 main.py
Out:  $MAKEFUN_OUTPUT_DIR/entry.png  (or ./output/entry.png)

Deterministic: two runs produce byte-identical output. No network, no
wall clock, no randomness. Every drawing call clips to the canvas and
every text block is measured before it is drawn, so an over-long line
is shortened with a warning on stderr instead of ever stopping the
program.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (178, 32, 42)
BLUE = (24, 62, 120)
TEAL = (0, 130, 130)
GOLD = (176, 120, 0)
GREEN = (34, 120, 60)
NAVY = (12, 24, 48)
SKY = (168, 205, 226)
SEA = (28, 68, 110)
SAND = (232, 214, 170)
RULE = (150, 145, 135)
LIGHT = (232, 236, 228)
LAND = (198, 206, 180)
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
ORANGE = (220, 90, 20)
PURPLE = (120, 60, 140)
LIGHTBLUE = (90, 140, 200)
GREY = (90, 90, 90)

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 12
RIGHT = PAGE_W - MARGIN
CONTENT_W = RIGHT - MARGIN

WARNINGS = []


def warn(message):
    WARNINGS.append(message)


# -------------------------------------------------------------------- data
STRAPLINE = ("Gulf blockade deepens \u00b7 Wall Street's best week since "
             "2022 \u00b7 EU summit fails on Ukraine cash")

# num, place, field, conf, scene, chip, caption, headline, body, why,
# source, lon, lat.  Bodies and WHY lines are condensed to their pixel
# budgets; the renderer shortens anything that still overflows.
FEATURED = [
    dict(num=1, place="DUBAI, UEA", field="KONFLIK", conf="CONFIRMED",
         scene="ship", chip="BLOKADE TELUK",
         caption="BLOKADE TELUK \u00b7 KAPAL KEDUA",
         headline="AS lumpuhkan kapal kedua yang terobos blokade Iran",
         body=("Militer AS melumpuhkan satu lagi kapal yang mencoba "
               "menembus blokade laut atas pelabuhan-pelabuhan Iran."),
         why="Eskalasi Teluk terbesar tahun ini.",
         source="AP", lon=55.27, lat=25.20),
    dict(num=2, place="NEW YORK, AS", field="PASAR", conf="OFFICIAL",
         scene="chart", chip="WALL STREET",
         caption="S&P +1,6% \u00b7 NASDAQ +2,31%",
         headline="Wall Street reli, pekan terbaik sejak 2022",
         body=("Sesi singkat Black Friday: S&P 500 naik 1,6% ke 7.297,49; "
               "Nasdaq +2,31% ke 24.129,50; Dow +591,99 poin."),
         why="Pekan tergejolak dalam setahun.",
         source="AP", lon=-74.01, lat=40.71),
    dict(num=3, place="LAGOS, NIGERIA", field="SAINS", conf="OFFICIAL",
         scene="coast", chip="SATELIT SENTINEL-1",
         caption="7 JUTA ORANG TERANCAM",
         headline="Kota pesisir Afrika tenggelam, 7 juta orang terancam",
         body=("Studi Virginia Tech di Science Advances: tanah kota "
               "pesisir Afrika tenggelam; 7 juta+ orang berisiko banjir "
               "2050."),
         why="Peta risiko banjir Afrika berubah.",
         source="BBC", lon=3.38, lat=6.52),
    dict(num=4, place="BRUSSELS, BELGIA", field="POLITIK", conf="OFFICIAL",
         scene="parliament", chip="KTT UE",
         caption="",
         headline="KTT Uni Eropa gagal sepakati anggaran & pinjaman Ukraina",
         body=("KTT UE berakhir tanpa kesepakatan anggaran "
               "2028\u20132034 dan pinjaman \u20ac45 miliar Ukraina."),
         why="Dana Ukraina 2027 dan anggaran UE terancam macet.",
         source="XINHUA", lon=4.35, lat=50.85),
    dict(num=5, place="WELLINGTON", field="POLITIK", conf="OFFICIAL",
         scene="parliament", chip="PEMILU BUNTU",
         caption="",
         headline="Pemilu Selandia Baru buntu, pendatang baru jadi penentu",
         body=("Hitung akhir hapus mayoritas tipis koalisi: kanan 65 "
               "kursi, satu kurang dari mayoritas 66."),
         why="Hasil akhir membalikkan malam pemilu; negosiasi menentukan.",
         source="AP", lon=174.78, lat=-41.29),
    dict(num=6, place="PHILADELPHIA, AS", field="CUACA", conf="OFFICIAL",
         scene="storm", chip="500.000 GELAP",
         caption="",
         headline="500.000+ masih gelap usai badai Thanksgiving",
         body=("Jumat pagi 500.000+ pelanggan tanpa listrik; Parade "
               "Macy's ke-100 ditunda ke Sabtu."),
         why="Badai memutus listrik dan membatalkan 400+ penerbangan.",
         source="AP", lon=-80.0, lat=36.5),
    dict(num=7, place="MOMBASA, KENYA", field="HUKUM", conf="OFFICIAL",
         scene="court", chip="BERSALAH",
         caption="",
         headline="Pemimpin sekte Mackenzie bersalah atas 123 kematian",
         body=("Pengadilan Mombasa: Mackenzie bersalah atas 123 "
               "dakwaan pembunuhan tak disengaja."),
         why="Vonis menutup perkara sekte paling mematikan (429 tewas).",
         source="REUTERS", lon=39.67, lat=-4.05),
    dict(num=8, place="BAGHDAD, IRAK", field="POLITIK", conf="CONFIRMED",
         scene="parliament", chip="OTORITAS NEGARA",
         caption="",
         headline="Trump dukung PM Irak tegakkan otoritas negara",
         body=("Trump dukung PM al-Zaidi tegakkan otoritas negara, stop "
               "selundup minyak dan korupsi."),
         why="Dukungan AS eskalasi perebutan Baghdad atas Kurdistan.",
         source="REUTERS", lon=44.36, lat=33.31),
    dict(num=9, place="ANKARA, TURKI", field="POLITIK", conf="OFFICIAL",
         scene="parliament", chip="PAKTA MEKKAH",
         caption="",
         headline="Pakta pertahanan Mekkah diratifikasi, tiga negara bersatu",
         body=("Erdogan sahkan pakta Turki\u2013Saudi\u2013Pakistan; serangan "
               "ke satu = ke ketiganya."),
         why="Pakta trilateral baru mengubah arsitektur keamanan Teluk.",
         source="AP", lon=32.86, lat=39.93),
    dict(num=10, place="SINGAPURA", field="TEKNOLOGI", conf="REPORTED",
         scene="market", chip="AI CHIPS",
         caption="",
         headline="Pembatasan chip AS ancam pengembangan AI China",
         body=("Pembatasan chip AS dan penindakan 'distillation' ancam "
               "AI China; Nvidia stop kirim server."),
         why="Penutupan rute komputasi Asia Tenggara, eskalasi perang chip.",
         source="REUTERS", lon=103.85, lat=1.35),
    dict(num=11, place="MADRID, SPANYOL", field="POLITIK", conf="CONFIRMED",
         scene="parliament", chip="PEMILU MINGGU",
         caption="",
         headline="Spanyol menuju pemilu, perumahan jadi isu utama",
         body=("Debat TV terakhir dan kampanye pamungkas Jumat; "
               "perumahan dominan."),
         why="Pemilu Minggu menentukan arah ekonomi keempat zona euro.",
         source="BBC", lon=-3.70, lat=40.42),
]

# num, city, headline, source.  Kept short enough for one 8px line.
ALSO = [
    (12, "KYIV", "Zelenskyy: sebut Putin 'teman' itu aneh", "BBC"),
    (13, "VALLETTA", "Flotila Rusia ke Libya putar balik", "REUTERS"),
    (14, "LONDON", "Pedicab London kini wajib berlisensi", "BBC"),
    (15, "OTTAWA", "Mahkamah Agung Kanada pertahankan larangan agama", "AP"),
    (16, "BELGRADE", "Mahasiswa Serbia usung profesor kimia jadi capres", "AP"),
    (17, "ROME", "Eks kepala polisi Italia bela diri lewat surat wasiat", "REUTERS"),
    (18, "MADRID", "Inflasi Spanyol turun ke 4,1%", "REUTERS / INE"),
    (19, "BARCELONA", "Puig beli 75% Artessence senilai $1,9 miliar", "REUTERS"),
    (20, "LAS PALMAS", "8 migran tewas di kapal dekat Kep. Canary", "REUTERS"),
    (21, "LOS ANGELES", "Sekolah LA blokir fitur AI Google", "AP"),
    (22, "MEXICO CITY", "Meksiko protes resmi atas hotline DEA", "AP"),
    (23, "ALBANY", "Pemimpin Senat New York Stewart-Cousins wafat, 76", "AP"),
    (24, "WASHINGTON", "Peretas bobol cloud Angkatan Udara AS", "REUTERS"),
    (25, "NEW YORK", "Belanja Black Friday pecah rekor meski inflasi", "AP"),
    (26, "BEIJING", "Laba industri China +20,1%", "REUTERS / NBS"),
    (27, "TOKYO", "Inflasi inti Tokyo 2,9% tercepat sejak Juli 2025", "BLOOMBERG"),
    (28, "DUBAI", "Minyak Brent dekati $97, saham UEA naik", "REUTERS"),
    (29, "DHAKA", "Fesyen pindah order dari Bangladesh ke India", "REUTERS"),
    (30, "NANNING", "Eks kepala Guangxi divonis mati atas korupsi", "XINHUA"),
    (31, "TAIPEI", "30 jet tempur China kelilingi Taiwan", "STRAITS TIMES"),
    (32, "MANILA", "Keluarga korban tuntut keadilan di sidang Duterte", "BBC"),
    (33, "KARACHI", "Korban runtuh gedung Karachi naik jadi 8", "AP"),
    (34, "CAIRO", "Mesir tahan sopir pemicu ledakan tanker, 31 tewas", "AP"),
    (35, "JOHANNESBURG", "Mashaba jadi wali kota Johannesburg", "REUTERS"),
    (36, "BEIRUT", "PBB: kelaparan Timur Tengah akan makin dalam", "AP / PBB"),
    (37, "BEIRUT", "PM Lebanon: penjaga perdamaian PBB tetap tinggal", "AP"),
    (38, "GAZA CITY", "Perdagangan maritim dunia stagnan 2026", "UNCTAD"),
    (39, "IBIZA", "Awak tewas usai tanker solar terbalik dekat Ibiza", "BBC"),
    (40, "BALTIMORE", "JWST temukan 'titik merah kecil' fajar semesta", "JWST"),
    (41, "SEATTLE", "Drone & anjing cek kesehatan orca terancam punah", "AP"),
    (42, "LONDON", "Arsenal berpisah dengan pelatih Ren\u00e9e Slegers", "BBC"),
    (43, "MANCHESTER", "Man Utd perpanjang kontrak Bruno Fernandes", "BBC"),
    (44, "DOHA", "Mercedes tercepat di latihan kedua GP Qatar", "BBC"),
    (45, "WASHINGTON", "Memoar Biden kalah jauh dari Obama & Clinton", "AP"),
    (46, "BRAS\u00cdLIA", "Brasil lawan Macron yang sebut dagingnya 'doping'", "BBC"),
    (47, "LONDON", "Jutaan kehilangan akses tunjangan usai insiden siber", "BBC"),
    (48, "MELBOURNE", "Pembunuh jamur Patterson ajukan banding akhir", "BBC"),
]

# time, short label (the strip shows the short label only)
UTC_ITEMS = [
    ("01:00", "NZ buntu"),
    ("01:30", "China +20,1%"),
    ("08:00", "Inflasi Spanyol 4,1%"),
    ("13:00", "Nvidia stop server"),
    ("17:09", "Pakistan-Turki bela Saudi"),
    ("18:43", "Wall Street reli"),
]

# Other-day news, deliberately left out, with their real dates.
DATE_CHECK_ITEMS = [
    "SpaceX Starmind: FCC setujui 1 juta satelit pusat data di orbit \u2014 25 Nov 2026",
    "NFL Thanksgiving: Eagles 39\u201338 Cowboys; Bears 39\u201335 Lions; Bills 13\u201310 Chiefs \u2014 26 Nov 2026",
    "Lula tunjuk bankir Trabuco jadi menteri keuangan Brasil \u2014 26 Nov 2026",
    "Korea Utara disebut menghentikan sementara pengiriman rudal ke Rusia \u2014 26 Nov 2026",
]

# (label, count, colour) - counts must add up to 48.
REGION_BAR = [
    ("EUROPE", 14, BLUE),
    ("N. AMERICA", 10, RED),
    ("S. AMERICA", 1, GREEN),
    ("AFRICA", 4, GOLD),
    ("MID. EAST", 8, PURPLE),
    ("S. ASIA", 2, TEAL),
    ("E. & SE ASIA", 6, ORANGE),
    ("OCEANIA", 2, LIGHTBLUE),
    ("WORLD", 1, GREY),
]

CONF_COLOURS = {
    "OFFICIAL": GREEN,
    "CONFIRMED": BLUE,
    "REPORTED": GOLD,
    "CLAIM": RED,
}

STATS = [
    ("48", "STORIES"),
    ("9", "REGIONS"),
    ("11", "DRAWN SCENES"),
    ("37", "ALSO LISTED"),
    ("11", "SOURCES"),
    ("15", "FIELDS"),
]

LEGEND = ("HOW SURE:  OFFICIAL = authority's own word  \u00b7  CONFIRMED = "
          "2+ major outlets  \u00b7  REPORTED = one outlet reporting  \u00b7  "
          "CLAIM = one side's account, unverified")
FOOTER = ("Every story happened or was first reported on Friday 27 November "
          "2026. A look back, not a forecast.")


# ------------------------------------------------------------------- canvas
class Canvas:
    """An RGB pixel buffer with clipped drawing primitives."""

    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        r, g, b = background
        self.buf = bytearray(bytes((r, g, b)) * (width * height))

    def _clip(self, x, y, w, h):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        return x0, y0, x1, y1

    def rect(self, x, y, w, h, colour):
        x, y, w, h = int(x), int(y), int(w), int(h)
        x0, y0, x1, y1 = self._clip(x, y, w, h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = colour
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.buf[off:off + len(row)] = row

    def border(self, x, y, w, h, colour, thick=1):
        self.rect(x, y, w, thick, colour)
        self.rect(x, y + h - thick, w, thick, colour)
        self.rect(x, y, thick, h, colour)
        self.rect(x + w - thick, y, thick, h, colour)

    def hline(self, x1, x2, y, colour, thick=1):
        self.rect(min(x1, x2), y, abs(x2 - x1) + 1, thick, colour)

    def vline(self, x, y1, y2, colour, thick=1):
        self.rect(x, min(y1, y2), thick, abs(y2 - y1) + 1, colour)

    def line(self, x1, y1, x2, y2, colour, thick=1):
        """Bresenham line, any slope, clipped by rect()."""
        x1, y1 = int(round(x1)), int(round(y1))
        x2, y2 = int(round(x2)), int(round(y2))
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        x, y = x1, y1
        half = thick // 2
        while True:
            self.rect(x - half, y - half, thick, thick, colour)
            if x == x2 and y == y2:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, radius, colour):
        """Filled circle."""
        r = int(radius)
        cx, cy = int(cx), int(cy)
        for dy in range(-r, r + 1):
            half = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - half, cy + dy, half * 2 + 1, 1, colour)

    def ring(self, cx, cy, radius, colour, thick=2):
        r = int(radius)
        for t in range(thick):
            rr = r - t
            if rr <= 0:
                return
            for dy in range(-rr, rr + 1):
                half = int(math.sqrt(max(0, rr * rr - dy * dy)))
                self.rect(cx - half, cy + dy, 1, 1, colour)
                self.rect(cx + half, cy + dy, 1, 1, colour)

    def poly(self, points, colour):
        """Even-odd scanline fill of a closed polygon."""
        if len(points) < 3:
            return
        pts = [(int(round(px)), int(round(py))) for px, py in points]
        ys = [p[1] for p in pts]
        y0 = max(0, min(ys))
        y1 = min(self.h - 1, max(ys))
        edges = []
        n = len(pts)
        for i in range(n):
            x1, y1e = pts[i]
            x2, y2e = pts[(i + 1) % n]
            if y1e != y2e:
                edges.append((x1, y1e, x2, y2e))
        for y in range(y0, y1 + 1):
            xs = []
            for x1, ya, x2, yb in edges:
                if (ya <= y < yb) or (yb <= y < ya):
                    xs.append(x1 + (y - ya) * (x2 - x1) / (yb - ya))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i]))
                xb = int(math.floor(xs[i + 1]))
                if xb >= xa:
                    self.rect(xa, y, xb - xa + 1, 1, colour)

    def blit_alpha(self, x, y, w, h, alpha, colour):
        """Blend a greyscale alpha bitmap onto the canvas."""
        x, y = int(round(x)), int(round(y))
        r, g, b = colour
        for row in range(h):
            yy = y + row
            if yy < 0 or yy >= self.h:
                continue
            base = row * w
            for col in range(w):
                xx = x + col
                if xx < 0 or xx >= self.w:
                    continue
                a = alpha[base + col]
                if a == 0:
                    continue
                off = (yy * self.w + xx) * 3
                if a == 255:
                    self.buf[off] = r
                    self.buf[off + 1] = g
                    self.buf[off + 2] = b
                else:
                    inv = 255 - a
                    self.buf[off] = (r * a + self.buf[off] * inv) // 255
                    self.buf[off + 1] = (g * a + self.buf[off + 1] * inv) // 255
                    self.buf[off + 2] = (b * a + self.buf[off + 2] * inv) // 255


def _png_chunk(kind, payload):
    out = struct.pack(">I", len(payload)) + kind + payload
    out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    return out


def save_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    blob = (b"\x89PNG\r\n\x1a\n"
            + _png_chunk(b"IHDR", ihdr)
            + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + _png_chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(blob)


# --------------------------------------------------------------------- font
def _u16(data, off):
    return struct.unpack_from(">H", data, off)[0]


def _i16(data, off):
    return struct.unpack_from(">h", data, off)[0]


def _u32(data, off):
    return struct.unpack_from(">I", data, off)[0]


def _flatten_contour(pts):
    """Turn one glyph contour (x, y, on_curve) into a polyline."""
    if not pts:
        return []
    n = len(pts)
    start = -1
    for i in range(n):
        if pts[i][2]:
            start = i
            break
    if start < 0:
        mx = (pts[-1][0] + pts[0][0]) * 0.5
        my = (pts[-1][1] + pts[0][1]) * 0.5
        pts = [(mx, my, True)] + list(pts)
        n += 1
        start = 0
    pts = pts[start:] + pts[:start]
    out = [(pts[0][0], pts[0][1])]
    cur = (pts[0][0], pts[0][1])
    steps = 8
    k = 1
    while k <= n:
        nxt = pts[k % n]
        if nxt[2]:
            out.append((nxt[0], nxt[1]))
            cur = (nxt[0], nxt[1])
            k += 1
        else:
            fol = pts[(k + 1) % n]
            if fol[2]:
                end = (fol[0], fol[1])
                k += 2
            else:
                end = ((nxt[0] + fol[0]) * 0.5, (nxt[1] + fol[1]) * 0.5)
                k += 1
            cx, cy = nxt[0], nxt[1]
            for s in range(1, steps + 1):
                t = s / steps
                mt = 1.0 - t
                out.append((mt * mt * cur[0] + 2 * mt * t * cx + t * t * end[0],
                            mt * mt * cur[1] + 2 * mt * t * cy + t * t * end[1]))
            cur = end
    return out


class Font:
    """Minimal TrueType reader: cmap (fmt 4 / 12), hmtx, loca, glyf.

    Only what this renderer needs: glyph ids, advances and outlines.
    Composite glyphs are expanded recursively. A glyph with no outline
    (space, for instance) yields an empty contour list, never an error.
    """

    def __init__(self, path):
        with open(path, "rb") as fh:
            data = fh.read()
        self.data = data
        count = _u16(data, 4)
        tables = {}
        for i in range(count):
            off = 12 + i * 16
            tag = data[off:off + 4].decode("latin-1")
            tables[tag] = (_u32(data, off + 8), _u32(data, off + 12))
        head = tables["head"][0]
        self.upem = _u16(data, head + 18)
        self.loc_format = _i16(data, head + 50)
        self.num_glyphs = _u16(data, tables["maxp"][0] + 4)
        hhea = tables["hhea"][0]
        self.num_hmetrics = _u16(data, hhea + 34)
        hmtx = tables["hmtx"][0]
        self.advances = []
        for i in range(self.num_hmetrics):
            self.advances.append(_u16(data, hmtx + i * 4))
        loca_off, _ = tables["loca"]
        self.loca = []
        if self.loc_format == 0:
            for i in range(self.num_glyphs + 1):
                self.loca.append(_u16(data, loca_off + i * 2) * 2)
        else:
            for i in range(self.num_glyphs + 1):
                self.loca.append(_u32(data, loca_off + i * 4))
        self.glyf_off = tables["glyf"][0]
        self.cmap = {}
        cmap_off = tables["cmap"][0]
        n_sub = _u16(data, cmap_off + 2)
        best4 = None
        best12 = None
        for i in range(n_sub):
            plat = _u16(data, cmap_off + 4 + i * 8)
            enc = _u16(data, cmap_off + 6 + i * 8)
            sub = cmap_off + _u32(data, cmap_off + 8 + i * 8)
            fmt = _u16(data, sub)
            if fmt == 4 and (plat, enc) in ((3, 1), (0, 3), (0, 4)):
                if best4 is None:
                    best4 = sub
            elif fmt == 12 and best12 is None:
                best12 = sub
        if best4 is not None:
            self._load_cmap4(best4)
        elif best12 is not None:
            self._load_cmap12(best12)
        self.cache = {}

    def _load_cmap4(self, sub):
        data = self.data
        seg_count = _u16(data, sub + 6) // 2
        end_base = sub + 14
        start_base = end_base + seg_count * 2 + 2
        delta_base = start_base + seg_count * 2
        range_base = delta_base + seg_count * 2
        for i in range(seg_count):
            end = _u16(data, end_base + i * 2)
            start = _u16(data, start_base + i * 2)
            delta = _i16(data, delta_base + i * 2)
            roff = _u16(data, range_base + i * 2)
            if start == 0xFFFF and end == 0xFFFF:
                continue
            for code in range(start, end + 1):
                if roff == 0:
                    gid = (code + delta) % 65536
                else:
                    pos = range_base + i * 2 + roff + (code - start) * 2
                    gid = _u16(data, pos)
                    if gid:
                        gid = (gid + delta) % 65536
                if gid:
                    self.cmap[code] = gid

    def _load_cmap12(self, sub):
        data = self.data
        n_groups = _u32(data, sub + 12)
        for i in range(n_groups):
            base = sub + 16 + i * 12
            start = _u32(data, base)
            end = _u32(data, base + 4)
            gid0 = _u32(data, base + 8)
            for code in range(start, end + 1):
                self.cmap[code] = gid0 + (code - start)

    def gid(self, code):
        return self.cmap.get(code, 0)

    def advance(self, gid):
        if gid < len(self.advances):
            return self.advances[gid]
        return self.advances[-1]

    def _outline(self, gid, depth):
        if gid >= self.num_glyphs or depth > 4:
            return []
        start = self.loca[gid]
        end = self.loca[gid + 1]
        if end <= start:
            return []
        off = self.glyf_off + start
        data = self.data
        n_contours = _i16(data, off)
        if n_contours >= 0:
            return self._simple(off, n_contours)
        return self._composite(off, depth)

    def _simple(self, off, n_contours):
        data = self.data
        end_pts = [_u16(data, off + 10 + 2 * i) for i in range(n_contours)]
        instr_len = _u16(data, off + 10 + 2 * n_contours)
        p = off + 10 + 2 * n_contours + 2 + instr_len
        n_points = end_pts[-1] + 1
        flags = []
        while len(flags) < n_points:
            f = data[p]
            p += 1
            flags.append(f)
            if f & 8:
                rep = data[p]
                p += 1
                flags.extend([f] * rep)
        xs = []
        x = 0
        for f in flags:
            if f & 2:
                dx = data[p]
                p += 1
                if not (f & 16):
                    dx = -dx
            elif f & 16:
                dx = 0
            else:
                dx = _i16(data, p)
                p += 2
            x += dx
            xs.append(x)
        ys = []
        y = 0
        for f in flags:
            if f & 4:
                dy = data[p]
                p += 1
                if not (f & 32):
                    dy = -dy
            elif f & 32:
                dy = 0
            else:
                dy = _i16(data, p)
                p += 2
            y += dy
            ys.append(y)
        contours = []
        start = 0
        for end in end_pts:
            pts = [(xs[i], ys[i], bool(flags[i] & 1))
                   for i in range(start, end + 1)]
            contours.append(_flatten_contour(pts))
            start = end + 1
        return contours

    def _composite(self, off, depth):
        data = self.data
        p = off + 10
        out = []
        while True:
            flags = _u16(data, p)
            gid = _u16(data, p + 2)
            p += 4
            if flags & 1:
                a1 = _i16(data, p)
                a2 = _i16(data, p + 2)
                p += 4
            else:
                a1 = data[p] - 256 if data[p] > 127 else data[p]
                a2 = data[p + 1] - 256 if data[p + 1] > 127 else data[p + 1]
                p += 2
            if flags & 2:
                dx, dy = a1, a2
            else:
                dx = dy = 0
            sx = sy = 1.0
            s01 = s10 = 0.0
            if flags & 8:
                v = _i16(data, p) / 16384.0
                p += 2
                sx = sy = v
            elif flags & 0x40:
                sx = _i16(data, p) / 16384.0
                sy = _i16(data, p + 2) / 16384.0
                p += 4
            elif flags & 0x80:
                sx = _i16(data, p) / 16384.0
                s01 = _i16(data, p + 2) / 16384.0
                s10 = _i16(data, p + 4) / 16384.0
                sy = _i16(data, p + 6) / 16384.0
                p += 8
            for contour in self._outline(gid, depth + 1):
                out.append([(px * sx + py * s01 + dx,
                             px * s10 + py * sy + dy) for px, py in contour])
            if not (flags & 0x20):
                break
        return out

    def bitmap(self, gid, size, slant=0.0):
        """Rasterise one glyph at `size` px; returns (alpha, w, h, ox, oy).

        (ox, oy) is the bitmap's top-left corner relative to the pen
        position on the baseline. 2x supersampled, even-odd fill.
        """
        key = (gid, size, slant)
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        scale = size / self.upem
        contours = []
        for contour in self._outline(gid, 0):
            shaped = []
            for px, py in contour:
                sx = px * scale
                sy = -py * scale
                if slant:
                    sx += slant * (-sy)
                shaped.append((sx, sy))
            contours.append(shaped)
        if not contours:
            result = (b"", 0, 0, 0, 0)
            self.cache[key] = result
            return result
        all_x = [p[0] for c in contours for p in c]
        all_y = [p[1] for c in contours for p in c]
        min_x, max_x = min(all_x), max(all_x)
        min_y, max_y = min(all_y), max(all_y)
        ox = int(math.floor(min_x))
        oy = int(math.floor(min_y))
        w = int(math.ceil(max_x)) - ox
        h = int(math.ceil(max_y)) - oy
        if w <= 0 or h <= 0:
            result = (b"", 0, 0, 0, 0)
            self.cache[key] = result
            return result
        edges = []
        for contour in contours:
            n = len(contour)
            for i in range(n):
                x1, y1 = contour[i]
                x2, y2 = contour[(i + 1) % n]
                if y1 != y2:
                    edges.append((x1, y1, x2, y2))
        cov = bytearray(w * 2 * h * 2)
        for j in range(h * 2):
            y = oy + (j + 0.5) / 2.0
            xs = []
            for x1, ya, x2, yb in edges:
                if (ya <= y < yb) or (yb <= y < ya):
                    xs.append(x1 + (y - ya) * (x2 - x1) / (yb - ya))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa, xb = xs[i], xs[i + 1]
                c0 = int(math.ceil((xa - ox) * 2 - 0.5))
                c1 = int(math.floor((xb - ox) * 2 - 0.5))
                for c in range(max(0, c0), min(w * 2, c1 + 1)):
                    cov[j * w * 2 + c] = 1
        alpha = bytearray(w * h)
        for row in range(h):
            for col in range(w):
                s = (cov[(row * 2) * w * 2 + col * 2]
                     + cov[(row * 2) * w * 2 + col * 2 + 1]
                     + cov[(row * 2 + 1) * w * 2 + col * 2]
                     + cov[(row * 2 + 1) * w * 2 + col * 2 + 1])
                alpha[row * w + col] = s * 255 // 4
        result = (bytes(alpha), w, h, ox, oy)
        self.cache[key] = result
        return result


# -------------------------------------------------------------------- text
FONTS = {}


def load_fonts(base_dir):
    FONTS["sans"] = Font(os.path.join(base_dir, "fonts", "DejaVuSans.ttf"))
    FONTS["sans_b"] = Font(os.path.join(base_dir, "fonts", "DejaVuSans-Bold.ttf"))
    FONTS["serif_b"] = Font(os.path.join(base_dir, "fonts", "DejaVuSerif-Bold.ttf"))


def text_width(font, size, text, slant=0.0):
    total = 0.0
    for ch in text:
        total += font.advance(font.gid(ord(ch))) * size / font.upem
    if slant:
        total += slant * size * 0.7
    return total


def draw_text(canvas, font, size, x, baseline, text, colour, slant=0.0):
    """Draw text left-aligned at (x, baseline); returns end x."""
    pen = float(x)
    for ch in text:
        gid = font.gid(ord(ch))
        alpha, w, h, ox, oy = font.bitmap(gid, size, slant)
        if w and h:
            canvas.blit_alpha(pen + ox, baseline + oy, w, h, alpha, colour)
        pen += font.advance(gid) * size / font.upem
    return pen


def draw_text_centred(canvas, font, size, cx, baseline, text, colour, slant=0.0):
    w = text_width(font, size, text, slant)
    return draw_text(canvas, font, size, cx - w / 2.0, baseline, text, colour, slant)


def draw_text_right(canvas, font, size, right, baseline, text, colour, slant=0.0):
    w = text_width(font, size, text, slant)
    return draw_text(canvas, font, size, right - w, baseline, text, colour, slant)


def wrap_lines(font, size, text, max_width, max_lines, tag=""):
    """Greedy word wrap; drops overflow and records a warning."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(font, size, trial) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
            if len(lines) >= max_lines:
                warn("overflow: %s lines=%d text=%r" % (tag, max_lines, text[:60]))
                return lines[:max_lines]
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        warn("overflow: %s lines=%d text=%r" % (tag, max_lines, text[:60]))
        return lines[:max_lines]
    return lines


def draw_wrapped(canvas, font, size, x, first_baseline, text, max_width,
                 max_lines, leading, colour, tag="", slant=0.0):
    lines = wrap_lines(font, size, text, max_width, max_lines, tag)
    for i, line in enumerate(lines):
        draw_text(canvas, font, size, x, first_baseline + i * leading,
                  line, colour, slant)
    return lines


def chip(canvas, x, y, text, font, size, bg, fg=WHITE):
    """Small rounded-ish label; returns its right edge."""
    pad = 4
    w = int(math.ceil(text_width(font, size, text))) + pad * 2
    h = int(size) + 7
    canvas.rect(x, y, w, h, bg)
    draw_text(canvas, font, size, x + pad, y + h - 4, text, fg)
    return x + w


def number_badge(canvas, cx, cy, num, radius=13, size=13):
    canvas.disc(cx, cy, radius, RED)
    canvas.ring(cx, cy, radius, WHITE, 2)
    label = str(num)
    font = FONTS["sans_b"]
    w = text_width(font, size, label)
    draw_text(canvas, font, size, cx - w / 2.0, cy + size / 2.0 - 1,
              label, WHITE)


# ------------------------------------------------------------------- scenes
# Every painter draws into (x, y, w, h) with normalised 0..1 coordinates,
# so the same scene works as a 317px hero or a 235px card strip.


def _scaler(x, y, w, h):
    def px(u):
        return x + u * w
    def py(v):
        return y + v * h
    return px, py


def paint_ship(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (238, 220, 180))
    cv.disc(px(0.82), py(0.20), h * 0.13, (245, 200, 90))
    cv.rect(px(0.08), py(0.16), w * 0.22, h * 0.05, WHITE)
    cv.rect(px(0.16), py(0.10), w * 0.18, h * 0.05, WHITE)
    cv.rect(x, py(0.62), w, h * 0.38, SEA)
    # distant tanker
    cv.rect(px(0.58), py(0.52), w * 0.30, h * 0.10, (40, 50, 70))
    cv.rect(px(0.62), py(0.44), w * 0.05, h * 0.08, (40, 50, 70))
    cv.rect(px(0.70), py(0.47), w * 0.04, h * 0.05, (200, 60, 50))
    # main hull
    cv.poly([(px(0.03), py(0.66)), (px(0.97), py(0.66)),
             (px(0.90), py(0.92)), (px(0.10), py(0.92))], (16, 22, 38))
    # container stacks, resting on the hull
    cols = [(200, 60, 50), (30, 120, 180), (230, 180, 40), (40, 140, 70),
            (220, 110, 30), (90, 90, 160)]
    for row in range(2):
        for i in range(6):
            cx = 0.06 + i * 0.15
            cy = 0.575 - row * 0.085
            cv.rect(px(cx), py(cy), w * 0.13, h * 0.075,
                    cols[(i + row * 2) % len(cols)])
    # bridge tower
    cv.rect(px(0.86), py(0.38), w * 0.08, h * 0.28, (240, 240, 235))
    cv.rect(px(0.86), py(0.42), w * 0.08, h * 0.03, (30, 60, 110))
    cv.rect(px(0.86), py(0.50), w * 0.08, h * 0.03, (30, 60, 110))
    # waves
    for i, wy in enumerate((0.70, 0.80, 0.90)):
        cv.line(px(0.02 + (i % 2) * 0.1), py(wy), px(0.30 + (i % 2) * 0.1),
                py(wy), (200, 220, 235), 2)
        cv.line(px(0.55), py(wy + 0.03), px(0.85), py(wy + 0.03),
                (200, 220, 235), 2)


def paint_chart(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, NAVY)
    for i in range(1, 5):
        cv.hline(x, x + w, int(py(i * 0.18)), (40, 60, 100), 1)
    for i in range(1, 6):
        cv.vline(int(px(i * 0.17)), y, y + h, (40, 60, 100), 1)
    # rising line
    pts = [(0.05, 0.78), (0.18, 0.70), (0.30, 0.74), (0.42, 0.55),
           (0.55, 0.58), (0.66, 0.40), (0.78, 0.44), (0.88, 0.26),
           (0.96, 0.18)]
    for i in range(len(pts) - 1):
        cv.line(px(pts[i][0]), py(pts[i][1]), px(pts[i + 1][0]),
                py(pts[i + 1][1]), (90, 220, 130), 3)
    for u, v in pts:
        cv.disc(px(u), py(v), 4, (240, 200, 60))
    if h >= 80:
        f = FONTS["sans_b"]
        draw_text(cv, f, 13, px(0.04), py(0.16), "S&P 500  +1.6%", WHITE)
        draw_text(cv, f, 11, px(0.04), py(0.30),
                  "NASDAQ +2.31%  \u00b7  DOW +1.18%", (190, 210, 235))


def paint_coast(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, SKY)
    cv.disc(px(0.16), py(0.18), h * 0.11, (245, 205, 95))
    # satellite, upper middle (kept clear of the top-right chip)
    cv.rect(px(0.54), py(0.20), w * 0.08, h * 0.10, (120, 125, 135))
    cv.rect(px(0.44), py(0.22), w * 0.09, h * 0.07, (40, 90, 160))
    cv.rect(px(0.63), py(0.22), w * 0.09, h * 0.07, (40, 90, 160))
    cv.line(px(0.58), py(0.30), px(0.55), py(0.40), (90, 95, 105), 2)
    cv.line(px(0.58), py(0.30), px(0.63), py(0.40), (90, 95, 105), 2)
    for r in (0.30, 0.38, 0.46):
        cv.line(px(0.53), py(0.30 + r * 0.3), px(0.63), py(0.30 + r * 0.3),
                (90, 95, 105), 1)
    # coastline: sand band sloping down to the sea
    cv.poly([(px(0.0), py(0.52)), (px(0.55), py(0.44)), (px(1.0), py(0.58)),
             (px(1.0), py(0.78)), (px(0.0), py(0.86))], SAND)
    cv.rect(x, py(0.78), w, h * 0.22, SEA)
    cv.poly([(px(0.0), py(0.86)), (px(1.0), py(0.78)),
             (px(1.0), py(1.0)), (px(0.0), py(1.0))], (20, 55, 95))
    # small coastal buildings on the sand
    for i, (bu, bh, bc) in enumerate(((0.10, 0.16, (240, 235, 225)),
                                      (0.22, 0.22, (200, 170, 130)),
                                      (0.36, 0.13, (230, 220, 200)),
                                      (0.46, 0.19, (190, 150, 120)))):
        cv.rect(px(bu), py(0.52 - bh), w * 0.08, h * bh, bc)
        cv.rect(px(bu), py(0.52 - bh), w * 0.08, h * 0.03, (120, 60, 50))
    # waves lapping the sand
    cv.line(px(0.05), py(0.82), px(0.35), py(0.80), (210, 225, 240), 2)
    cv.line(px(0.55), py(0.76), px(0.90), py(0.74), (210, 225, 240), 2)


def paint_parliament(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (214, 226, 232))
    cv.disc(px(0.85), py(0.18), h * 0.10, (245, 205, 95))
    # classical hall: pediment, columns, steps
    cv.poly([(px(0.18), py(0.34)), (px(0.82), py(0.34)),
             (px(0.50), py(0.14))], (250, 246, 238))
    cv.disc(px(0.50), py(0.27), h * 0.035, GOLD)
    cv.rect(px(0.16), py(0.34), w * 0.68, h * 0.06, (235, 230, 222))
    for i in range(5):
        cx = 0.22 + i * 0.13
        cv.rect(px(cx), py(0.40), w * 0.045, h * 0.38, (250, 246, 238))
        cv.rect(px(cx - 0.01), py(0.38), w * 0.065, h * 0.03, (225, 220, 212))
        cv.rect(px(cx - 0.01), py(0.78), w * 0.065, h * 0.03, (225, 220, 212))
    cv.rect(px(0.14), py(0.81), w * 0.72, h * 0.06, (225, 220, 212))
    cv.rect(px(0.10), py(0.87), w * 0.80, h * 0.06, (210, 205, 197))
    cv.rect(px(0.06), py(0.93), w * 0.88, h * 0.06, (195, 190, 182))
    # EU flag on the roof
    cv.line(px(0.50), py(0.14), px(0.50), py(0.02), INK, 2)
    cv.rect(px(0.50), py(0.02), w * 0.10, h * 0.10, BLUE)
    for k in range(6):
        ang = k * 1.047
        cv.disc(px(0.55) + int(math.cos(ang) * w * 0.028),
                py(0.07) + int(math.sin(ang) * h * 0.028), 1, (245, 205, 95))


def paint_storm(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (72, 82, 102))
    cv.rect(px(0.0), py(0.0), w, h * 0.10, (58, 66, 86))
    # lightning
    cv.poly([(px(0.72), py(0.05)), (px(0.66), py(0.30)), (px(0.71), py(0.30)),
             (px(0.64), py(0.52)), (px(0.72), py(0.28)), (px(0.67), py(0.28)),
             (px(0.76), py(0.05))], (245, 205, 60))
    # rain
    for i in range(14):
        rx = 0.03 + (i * 0.071) % 0.95
        ry = 0.10 + (i * 0.037) % 0.45
        cv.line(px(rx), py(ry), px(rx - 0.02), py(ry + 0.09), (190, 200, 215), 1)
    # flooded street
    cv.rect(x, py(0.72), w, h * 0.28, (40, 70, 105))
    cv.line(px(0.02), py(0.80), px(0.45), py(0.80), (160, 185, 210), 2)
    cv.line(px(0.55), py(0.88), px(0.95), py(0.88), (160, 185, 210), 2)
    # house silhouette, one lit window
    cv.rect(px(0.08), py(0.48), w * 0.22, h * 0.24, (38, 42, 55))
    cv.poly([(px(0.06), py(0.48)), (px(0.32), py(0.48)),
             (px(0.19), py(0.36))], (28, 32, 45))
    cv.rect(px(0.15), py(0.56), w * 0.05, h * 0.08, (245, 205, 95))
    # fallen power pole and sagging cables
    cv.line(px(0.45), py(0.74), px(0.62), py(0.40), (70, 50, 35), 4)
    cv.line(px(0.62), py(0.40), px(0.86), py(0.52), (20, 20, 20), 2)
    cv.line(px(0.62), py(0.40), px(0.90), py(0.68), (20, 20, 20), 2)
    cv.line(px(0.58), py(0.47), px(0.66), py(0.47), (70, 50, 35), 3)


def paint_court(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (168, 128, 84))
    cv.rect(px(0.0), py(0.0), w, h * 0.55, (140, 100, 60))
    for i in range(4):
        cv.vline(int(px(0.08 + i * 0.28)), y, int(py(0.55)), (120, 84, 48), 2)
    # judge bench
    cv.rect(px(0.18), py(0.55), w * 0.64, h * 0.30, (96, 62, 34))
    cv.rect(px(0.16), py(0.52), w * 0.68, h * 0.05, (120, 78, 44))
    cv.rect(px(0.42), py(0.42), w * 0.16, h * 0.12, (70, 45, 25))
    # gavel resting on the bench
    cv.line(px(0.52), py(0.68), px(0.72), py(0.76), (60, 38, 20), 4)
    cv.rect(px(0.48), py(0.62), w * 0.10, h * 0.09, (150, 100, 50))
    cv.rect(px(0.46), py(0.60), w * 0.14, h * 0.03, (170, 120, 60))
    # columns at the sides
    cv.rect(px(0.02), py(0.10), w * 0.05, h * 0.75, (220, 205, 180))
    cv.rect(px(0.93), py(0.10), w * 0.05, h * 0.75, (220, 205, 180))
    # floor
    cv.rect(x, py(0.85), w, h * 0.15, (110, 72, 40))


def paint_market(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (18, 28, 50))
    # server racks left and right
    for side in (0.04, 0.74):
        cv.rect(px(side), py(0.10), w * 0.22, h * 0.80, (35, 48, 75))
        for r in range(5):
            cv.rect(px(side + 0.02), py(0.14 + r * 0.15), w * 0.18, h * 0.09,
                    (55, 70, 100))
            cv.disc(px(side + 0.05), py(0.185 + r * 0.15), 2,
                    GREEN if r % 2 == 0 else (240, 180, 40))
            cv.disc(px(side + 0.09), py(0.185 + r * 0.15), 2, (90, 200, 230))
    # central chip
    cv.rect(px(0.36), py(0.28), w * 0.28, h * 0.44, (30, 120, 90))
    cv.rect(px(0.40), py(0.34), w * 0.20, h * 0.32, (45, 160, 120))
    cv.rect(px(0.44), py(0.40), w * 0.12, h * 0.20, (230, 230, 220))
    for i in range(5):
        cv.vline(int(px(0.38 + i * 0.06)), int(py(0.20)), int(py(0.28)),
                 (150, 170, 200), 2)
        cv.vline(int(px(0.38 + i * 0.06)), int(py(0.72)), int(py(0.80)),
                 (150, 170, 200), 2)
    # circuit traces
    cv.line(px(0.30), py(0.50), px(0.36), py(0.50), (90, 200, 230), 2)
    cv.line(px(0.64), py(0.50), px(0.70), py(0.50), (90, 200, 230), 2)
    cv.disc(px(0.30), py(0.50), 3, (90, 200, 230))
    cv.disc(px(0.70), py(0.50), 3, (90, 200, 230))


def paint_refinery(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (235, 190, 130))
    cv.rect(x, py(0.45), w, h * 0.55, (90, 70, 60))
    for i, (tu, th) in enumerate(((0.10, 0.55), (0.24, 0.70), (0.40, 0.48),
                                  (0.62, 0.62), (0.78, 0.42))):
        cv.rect(px(tu), py(0.90 - th), w * 0.09, h * th, (60, 50, 45))
        cv.rect(px(tu - 0.01), py(0.88 - th), w * 0.11, h * 0.03, (45, 38, 34))
    cv.line(px(0.19), py(0.55), px(0.55), py(0.55), (180, 150, 120), 3)
    cv.line(px(0.30), py(0.70), px(0.70), py(0.70), (180, 150, 120), 3)
    cv.poly([(px(0.86), py(0.28)), (px(0.82), py(0.40)), (px(0.90), py(0.40))],
            (245, 180, 40))
    cv.disc(px(0.86), py(0.26), h * 0.05, (245, 120, 30))


def paint_mine(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, SKY)
    cv.disc(px(0.84), py(0.16), h * 0.10, (245, 205, 95))
    bands = [(150, 110, 70), (170, 125, 80), (190, 145, 95), (210, 165, 110)]
    for i, col in enumerate(bands):
        t = i / len(bands)
        cv.poly([(px(0.05 + t * 0.12), py(0.35 + t * 0.16)),
                 (px(0.95 - t * 0.12), py(0.35 + t * 0.16)),
                 (px(0.90 - t * 0.10), py(0.50 + t * 0.16)),
                 (px(0.10 + t * 0.10), py(0.50 + t * 0.16))], col)
    cv.rect(px(0.40), py(0.86), w * 0.20, h * 0.10, (230, 180, 40))
    cv.rect(px(0.42), py(0.80), w * 0.10, h * 0.07, (240, 200, 60))
    cv.disc(px(0.45), py(0.96), h * 0.04, INK)
    cv.disc(px(0.55), py(0.96), h * 0.04, INK)


def paint_store(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (226, 232, 238))
    cv.rect(px(0.10), py(0.30), w * 0.80, h * 0.55, (250, 246, 238))
    cv.rect(px(0.10), py(0.22), w * 0.80, h * 0.10, (200, 60, 50))
    for i in range(6):
        col = WHITE if i % 2 == 0 else RED
        cv.rect(px(0.10 + i * 0.135), py(0.32), w * 0.135, h * 0.12, col)
    cv.rect(px(0.16), py(0.48), w * 0.22, h * 0.22, (120, 180, 220))
    cv.rect(px(0.44), py(0.48), w * 0.22, h * 0.22, (120, 180, 220))
    cv.rect(px(0.72), py(0.48), w * 0.12, h * 0.37, (90, 60, 40))
    cv.rect(px(0.10), py(0.85), w * 0.80, h * 0.06, (200, 195, 185))


def paint_gaza(cv, x, y, w, h):
    px, py = _scaler(x, y, w, h)
    cv.rect(x, y, w, h, (232, 214, 180))
    cv.disc(px(0.80), py(0.20), h * 0.11, (245, 200, 90))
    for i, (bu, bh) in enumerate(((0.06, 0.35), (0.18, 0.50), (0.32, 0.42),
                                  (0.46, 0.58), (0.60, 0.38), (0.72, 0.48),
                                  (0.84, 0.30))):
        cv.rect(px(bu), py(0.88 - bh), w * 0.11, h * bh, (120, 105, 90))
        for wy in range(3):
            cv.rect(px(bu + 0.02), py(0.84 - bh + wy * 0.10), w * 0.025,
                    h * 0.05, (240, 230, 200))
    cv.disc(px(0.50), py(0.22), h * 0.09, (200, 195, 185))
    cv.disc(px(0.55), py(0.16), h * 0.07, (210, 205, 195))
    cv.rect(x, py(0.88), w, h * 0.12, (100, 88, 75))


SCENES = {
    "ship": paint_ship,
    "chart": paint_chart,
    "coast": paint_coast,
    "parliament": paint_parliament,
    "storm": paint_storm,
    "court": paint_court,
    "market": paint_market,
    "refinery": paint_refinery,
    "mine": paint_mine,
    "store": paint_store,
    "gaza": paint_gaza,
}


# ---------------------------------------------------------------------- map
# Simplified continent polygons (lon, lat), equirectangular projection.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-75, 62),
     (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 32), (-85, 30),
     (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-50, -30), (-60, -38), (-70, -50), (-73, -40), (-70, -25),
     (-80, -15), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31),
     (35, 28), (40, 15), (48, 11), (51, 10), (45, 0), (40, -10),
     (35, -25), (28, -33), (20, -35), (15, -27), (12, -18), (9, -2),
     (9, 4), (-8, 5), (-13, 9)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 59), (30, 60), (23, 65), (18, 69),
     (12, 70), (5, 60), (-5, 58), (-10, 54), (-10, 48), (-10, 43)],
    [(30, 60), (40, 68), (60, 70), (90, 75), (110, 77), (140, 72),
     (160, 70), (180, 66), (162, 60), (158, 52), (142, 45), (135, 35),
     (127, 33), (120, 30), (110, 20), (105, 10), (100, 8), (97, 15),
     (90, 22), (80, 13), (75, 8), (70, 20), (60, 25), (52, 28),
     (48, 30), (40, 36), (35, 36), (30, 42)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38),
     (150, -37), (153, -27), (146, -19), (142, -11), (135, -12),
     (130, -13), (122, -14), (114, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
    [(130, 31), (132, 34), (136, 35), (140, 38), (141, 42), (143, 44),
     (140, 40), (136, 33), (131, 31)],
    [(167, -41), (170, -42), (173, -41), (176, -38), (178, -38),
     (175, -41), (170, -44), (167, -45)],
    [(95, 5), (98, 8), (100, 6), (103, 1), (106, -2), (108, -4),
     (110, -7), (114, -9), (118, -9), (120, -10), (115, -8), (110, -6),
     (105, -2), (100, 2), (97, 4)],
]


def draw_map(cv, x, y, w, h):
    def mx(lon):
        return x + (lon + 180.0) / 360.0 * w
    def my(lat):
        return y + (85.0 - lat) / 145.0 * h
    cv.rect(x, y, w, h, LIGHT)
    for poly in CONTINENTS:
        cv.poly([(mx(lon), my(lat)) for lon, lat in poly], LAND)
    cv.border(x, y, w, h, RULE, 1)
    for story in FEATURED:
        px = mx(story["lon"])
        py = my(story["lat"])
        cv.disc(px, py, 7, RED)
        cv.ring(px, py, 7, WHITE, 1)
        label = str(story["num"])
        font = FONTS["sans_b"]
        lw = text_width(font, 7.5, label)
        draw_text(cv, font, 7.5, px - lw / 2.0, py + 2.5, label, WHITE)


# -------------------------------------------------------------------- layout
def draw_masthead(cv):
    f = FONTS["sans_b"]
    draw_text(cv, f, 20, MARGIN, 26, "THE WORLD IN ONE DAY", INK)
    draw_text_right(cv, f, 10.5, RIGHT, 25,
                    "48 STORIES \u00b7 9 REGIONS \u00b7 EVERY ONE FIRST "
                    "REPORTED FRI 27 NOV 2026", INK)
    cv.hline(MARGIN, RIGHT, 31, INK, 2)
    cv.hline(MARGIN, RIGHT, 34, INK, 1)


def draw_headline(cv):
    f = FONTS["serif_b"]
    draw_text_centred(cv, f, 54, PAGE_W / 2.0, 88,
                      "Friday 27 November 2026", INK)
    draw_text_centred(cv, FONTS["serif_b"], 14, PAGE_W / 2.0, 118,
                      STRAPLINE, INK, slant=0.18)


def draw_stats(cv):
    cell = CONTENT_W / 6.0
    y0, y1 = 130, 172
    for i, (num, label) in enumerate(STATS):
        cx = MARGIN + cell * (i + 0.5)
        draw_text_centred(cv, FONTS["sans_b"], 30, cx, 158, num, RED)
        draw_text_centred(cv, FONTS["sans_b"], 9.5, cx, 170, label, INK)
        if i:
            cv.vline(int(MARGIN + cell * i), y0 + 6, y1 - 6, RULE, 1)
    cv.hline(MARGIN, RIGHT, y0 - 2, INK, 1)
    cv.hline(MARGIN, RIGHT, y1 + 2, INK, 1)


def draw_region_bar(cv):
    total = sum(count for _, count, _ in REGION_BAR)
    if total != 48:
        warn("region bar sums to %d, expected 48" % total)
    x = MARGIN
    y = 178
    for label, count, colour in REGION_BAR:
        w = CONTENT_W * count / 48.0
        cv.rect(int(x), y, int(math.ceil(w)), 14, colour)
        x += w
    parts = ["%s %d" % (label, count) for label, count, _ in REGION_BAR]
    draw_text_centred(cv, FONTS["sans_b"], 8, PAGE_W / 2.0, 200,
                      "  \u00b7  ".join(parts), INK)


def draw_utc_strip(cv):
    y0, y1 = 204, 222
    cv.rect(MARGIN, y0, CONTENT_W, y1 - y0, BLACK)
    f = FONTS["sans_b"]
    draw_text(cv, f, 10, MARGIN + 8, y0 + 13, "THE DAY IN UTC", GOLD)
    widths = []
    for when, label in UTC_ITEMS:
        w = (text_width(f, 9.5, when) + 4
             + text_width(FONTS["sans"], 9.5, label))
        widths.append(w)
    start = MARGIN + 118
    gap = (RIGHT - 8 - start - sum(widths)) / max(1, len(UTC_ITEMS) - 1)
    if gap < 0:
        warn("utc strip items wider than the strip")
        gap = 4
    bx = start
    for i, (when, label) in enumerate(UTC_ITEMS):
        draw_text(cv, f, 9.5, bx, y0 + 13, when, GOLD)
        tw = text_width(f, 9.5, when)
        draw_text(cv, FONTS["sans"], 9.5, bx + tw + 4, y0 + 13, label, WHITE)
        bx += widths[i] + gap


def draw_hero(cv, story, x):
    y = 228
    w = 317
    scene_h = 132
    SCENES[story["scene"]](cv, x, y, w, scene_h)
    cv.border(x, y, w, scene_h, INK, 1)
    # caption bar
    cv.rect(x, y + scene_h, w, 18, BLACK)
    draw_text(cv, FONTS["sans_b"], 11, x + 8, y + scene_h + 13,
              story["caption"], WHITE)
    # number badge, top left
    number_badge(cv, x + 16, y + 16, story["num"], 13, 13)
    # scene chip, top right
    f = FONTS["sans_b"]
    label = story["chip"]
    cw = int(math.ceil(text_width(f, 9, label))) + 10
    cv.rect(x + w - cw - 6, y + 6, cw, 16, BLACK)
    draw_text(cv, f, 9, x + w - cw - 1, y + 18, label, WHITE)


def draw_hero_text(cv, story, x):
    y = 384
    w = 317
    f = FONTS["sans_b"]
    kicker = "%s \u00b7 %s" % (story["place"], story["field"])
    draw_text(cv, f, 10, x, y + 12, kicker, INK)
    conf = story["conf"]
    cw = int(math.ceil(text_width(f, 8.5, conf))) + 10
    cv.rect(x + w - cw, y, cw, 16, CONF_COLOURS[conf])
    draw_text(cv, f, 8.5, x + w - cw + 5, y + 12, conf, WHITE)
    draw_wrapped(cv, f, 15.5, x, y + 32, story["headline"], w, 2, 18,
                 INK, tag="hero-h%d" % story["num"])
    draw_wrapped(cv, FONTS["sans"], 10.5, x, y + 68, story["body"], w, 2, 13,
                 INK, tag="hero-b%d" % story["num"])
    why = "WHY IT MATTERS \u2014 %s (%s)" % (story["why"], story["source"])
    lines = wrap_lines(FONTS["sans_b"], 9, why, w, 1,
                       tag="hero-w%d" % story["num"])
    draw_text(cv, FONTS["sans_b"], 9, x, y + 98, lines[0] if lines else "",
              RED)


def draw_card(cv, story, x, y):
    w = 235
    scene_h = 44
    SCENES[story["scene"]](cv, x, y, w, scene_h)
    cv.border(x, y, w, scene_h, INK, 1)
    number_badge(cv, x + 11, y + 11, story["num"], 10, 10)
    f = FONTS["sans_b"]
    label = story["chip"]
    cw = int(math.ceil(text_width(f, 7.5, label))) + 8
    cv.rect(x + w - cw - 4, y + 4, cw, 13, BLACK)
    draw_text(cv, f, 7.5, x + w - cw + 1, y + 14, label, WHITE)
    kicker = "%s \u00b7 %s" % (story["place"], story["field"])
    draw_text(cv, f, 9, x, y + 58, kicker, INK)
    conf = story["conf"]
    cw2 = int(math.ceil(text_width(f, 7.5, conf))) + 8
    cv.rect(x + w - cw2, y + 46, cw2, 13, CONF_COLOURS[conf])
    draw_text(cv, f, 7.5, x + w - cw2 + 4, y + 56, conf, WHITE)
    draw_wrapped(cv, f, 12.5, x, y + 76, story["headline"], w, 2, 15,
                 INK, tag="card-h%d" % story["num"])
    draw_wrapped(cv, FONTS["sans"], 9.5, x, y + 104, story["body"], w, 2, 12,
                 INK, tag="card-b%d" % story["num"])
    why = "WHY IT MATTERS \u2014 %s (%s)" % (story["why"], story["source"])
    draw_wrapped(cv, FONTS["sans_b"], 8.5, x, y + 128, why, w, 2, 11, RED,
                 tag="card-w%d" % story["num"])


def draw_also(cv):
    x0 = 330
    y0 = 778
    f = FONTS["sans_b"]
    draw_text(cv, f, 11, MARGIN, y0 + 12, "WHERE IT HAPPENED \u2014 PINS 1\u201311",
              INK)
    draw_text(cv, f, 11, x0, y0 + 12,
              "ALSO ON FRIDAY \u2014 37 MORE STORIES, NUMBERED", INK)
    draw_map(cv, MARGIN, y0 + 20, 300, 146)
    draw_text(cv, FONTS["sans"], 8.5, MARGIN, y0 + 178,
              "Pins match story numbers 1\u201311 above.", INK, slant=0.15)
    col_w = 335
    row_h = 7.7
    fs = FONTS["sans"]
    fb = FONTS["sans_b"]
    for idx, (num, city, headline, source) in enumerate(ALSO):
        col = 0 if idx < 19 else 1
        row = idx if idx < 19 else idx - 19
        bx = x0 + col * (col_w + 10)
        by = y0 + 30 + row * row_h
        head = "%d. %s: %s" % (num, city, headline)
        full_w = text_width(fb, 7.8, head + " \u2014 " + source)
        if full_w > col_w:
            warn("also overflow #%d width=%.0f" % (num, full_w))
        draw_text(cv, fb, 7.8, bx, by, head, INK)
        hw = text_width(fb, 7.8, head)
        draw_text(cv, fs, 7.8, bx + hw + 3, by, "\u2014 " + source, GREY)


def draw_date_check(cv):
    y0, y1 = 962, 990
    cv.border(MARGIN, y0, CONTENT_W, y1 - y0, RED, 2)
    text = ("DATE CHECK \u2014 Left out on purpose: "
            + "  \u00b7  ".join(DATE_CHECK_ITEMS))
    draw_wrapped(cv, FONTS["sans"], 10, MARGIN + 8, y0 + 12, text,
                 CONTENT_W - 16, 2, 12, INK, tag="datecheck")
    # red title over the first line, drawn after the wrap
    cv.rect(MARGIN + 8, y0 + 2, 74, 12, PAPER)
    draw_text(cv, FONTS["sans_b"], 10, MARGIN + 8, y0 + 12, "DATE CHECK", RED)


def draw_footer(cv):
    draw_text_centred(cv, FONTS["sans"], 9, PAGE_W / 2.0, 1006, LEGEND, INK)
    draw_text_centred(cv, FONTS["serif_b"], 9.5, PAGE_W / 2.0, 1019, FOOTER,
                      INK, slant=0.18)


def build_page(base_dir):
    load_fonts(base_dir)
    cv = Canvas(PAGE_W, PAGE_H, PAPER)
    draw_masthead(cv)
    draw_headline(cv)
    draw_stats(cv)
    draw_region_bar(cv)
    draw_utc_strip(cv)
    heroes = FEATURED[:3]
    cards = FEATURED[3:]
    xs = [MARGIN, MARGIN + 341, MARGIN + 682]
    for story, x in zip(heroes, xs):
        draw_hero(cv, story, x)
        draw_hero_text(cv, story, x)
    card_xs = [MARGIN, MARGIN + 247, MARGIN + 494, MARGIN + 741]
    for row, y in enumerate((490, 632)):
        for i, story in enumerate(cards[row * 4:(row + 1) * 4]):
            draw_card(cv, story, card_xs[i], y)
    draw_also(cv)
    draw_date_check(cv)
    draw_footer(cv)
    return cv


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(base_dir, "output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as err:
        print("cannot create output dir: %s" % err)
        out_dir = base_dir
    path = os.path.join(out_dir, "entry.png")
    cv = build_page(base_dir)
    save_png(cv, path)
    size = os.path.getsize(path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, PAGE_W, PAGE_H))
    if size >= 250 * 1024:
        warn("entry.png is %d bytes, over the 250 KB target" % size)
    for message in WARNINGS:
        print("WARN: %s" % message)
    print("warnings: %d" % len(WARNINGS))


if __name__ == "__main__":
    main()
