#!/usr/bin/env python3
"""
Generate PDF: Panduan Lengkap Penyembuhan Tukak Lambung
Menggunakan raw PDF generation (tanpa library eksternal)
"""

import zlib
import struct
import datetime


class SimplePDF:
    """Minimal PDF generator supporting Unicode (Latin subset) text."""

    def __init__(self):
        self.objects = []
        self.pages = []
        self.current_page_content = []
        self.page_y = 780
        self.margin_left = 50
        self.page_width = 595  # A4
        self.page_height = 842
        self.font_size = 10
        self.line_spacing = 14
        self.object_count = 0

    def _escape_text(self, text):
        """Escape special PDF characters and encode to PDFDocEncoding."""
        text = text.replace('\\', '\\\\')
        text = text.replace('(', '\\(')
        text = text.replace(')', '\\)')
        # Replace unicode chars that aren't in standard encoding
        replacements = {
            '\u2013': '-',  # en-dash
            '\u2014': '--',  # em-dash
            '\u2018': "'",
            '\u2019': "'",
            '\u201c': '"',
            '\u201d': '"',
            '\u2022': '*',  # bullet
            '\u2026': '...',
            '\u00d7': 'x',
            '\u2264': '<=',
            '\u2265': '>=',
            '\u00b1': '+/-',
            '\u2192': '->',
            '\u2794': '->',
            '\u25cf': '*',
            '\u25cb': 'o',
            '\u2610': '[ ]',
            '\u2611': '[x]',
            '\u2612': '[x]',
            '\u274c': 'X',
            '\u2705': 'v',
            '\u26a0': '!',
            '\u2615': '',
            '\u1f4c4': '',
        }
        for k, v in replacements.items():
            text = text.replace(k, v)
        # Remove any remaining non-latin1 characters
        result = ''
        for ch in text:
            if ord(ch) < 256:
                result += ch
            else:
                result += '?'
        return result

    def _new_page(self):
        """Start a new page."""
        if self.current_page_content:
            self.pages.append(self.current_page_content[:])
        self.current_page_content = []
        self.page_y = 780

    def _check_page_break(self, lines_needed=1):
        """Check if we need a new page."""
        space_needed = lines_needed * self.line_spacing
        if self.page_y - space_needed < 60:
            self._new_page()

    def add_title(self, text, size=18):
        """Add a title."""
        self._check_page_break(3)
        self.page_y -= 10
        escaped = self._escape_text(text)
        self.current_page_content.append(
            f"BT /F1 {size} Tf {self.margin_left} {self.page_y} Td ({escaped}) Tj ET"
        )
        self.page_y -= size + 8

    def add_subtitle(self, text, size=14):
        """Add a subtitle."""
        self._check_page_break(3)
        self.page_y -= 8
        escaped = self._escape_text(text)
        self.current_page_content.append(
            f"BT /F1 {size} Tf {self.margin_left} {self.page_y} Td ({escaped}) Tj ET"
        )
        self.page_y -= size + 6

    def add_heading(self, text, size=12):
        """Add a heading."""
        self._check_page_break(2)
        self.page_y -= 6
        escaped = self._escape_text(text)
        self.current_page_content.append(
            f"BT /F1 {size} Tf {self.margin_left} {self.page_y} Td ({escaped}) Tj ET"
        )
        self.page_y -= size + 4

    def add_text(self, text, indent=0, size=10):
        """Add a line of text."""
        self._check_page_break()
        escaped = self._escape_text(text)
        x = self.margin_left + indent
        self.current_page_content.append(
            f"BT /F2 {size} Tf {x} {self.page_y} Td ({escaped}) Tj ET"
        )
        self.page_y -= self.line_spacing

    def add_bold_text(self, text, indent=0, size=10):
        """Add bold text."""
        self._check_page_break()
        escaped = self._escape_text(text)
        x = self.margin_left + indent
        self.current_page_content.append(
            f"BT /F1 {size} Tf {x} {self.page_y} Td ({escaped}) Tj ET"
        )
        self.page_y -= self.line_spacing

    def add_line(self):
        """Add a horizontal line."""
        self._check_page_break()
        self.page_y -= 5
        self.current_page_content.append(
            f"{self.margin_left} {self.page_y} m 545 {self.page_y} l S"
        )
        self.page_y -= 5

    def add_space(self, height=10):
        """Add vertical space."""
        self.page_y -= height

    def add_bullet(self, text, indent=10, size=10):
        """Add a bullet point."""
        self.add_text(f"* {text}", indent=indent, size=size)

    def generate(self, filename):
        """Generate the PDF file."""
        # Finalize last page
        if self.current_page_content:
            self.pages.append(self.current_page_content[:])

        # Build PDF
        pdf_objects = []
        offsets = []

        # Object 1: Catalog
        pdf_objects.append("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj")

        # Object 2: Pages
        page_refs = " ".join([f"{i+4} 0 R" for i in range(len(self.pages))])
        pdf_objects.append(
            f"2 0 obj\n<< /Type /Pages /Kids [{page_refs}] /Count {len(self.pages)} >>\nendobj"
        )

        # Object 3: Font resources
        pdf_objects.append(
            "3 0 obj\n<< /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >> /F2 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >> >> >>\nendobj"
        )

        obj_num = 4
        for page_content in self.pages:
            # Content stream
            content_str = "\n".join(page_content)
            content_bytes = content_str.encode('latin-1', errors='replace')

            # Page content object
            content_obj_num = obj_num + 1
            pdf_objects.append(
                f"{obj_num} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents {content_obj_num} 0 R /Resources 3 0 R >>\nendobj"
            )

            # Stream object
            pdf_objects.append(
                f"{content_obj_num} 0 obj\n<< /Length {len(content_bytes)} >>\nstream\n".encode('ascii').decode() + content_str + "\nendstream\nendobj"
            )

            obj_num += 2

        # Write PDF
        with open(filename, 'wb') as f:
            header = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
            f.write(header)

            for i, obj in enumerate(pdf_objects):
                offsets.append(f.tell())
                obj_bytes = obj.encode('latin-1', errors='replace')
                f.write(obj_bytes + b"\n")

            # Cross-reference table
            xref_offset = f.tell()
            f.write(b"xref\n")
            f.write(f"0 {len(pdf_objects) + 1}\n".encode())
            f.write(b"0000000000 65535 f \n")
            for offset in offsets:
                f.write(f"{offset:010d} 00000 n \n".encode())

            # Trailer
            f.write(b"trailer\n")
            f.write(f"<< /Size {len(pdf_objects) + 1} /Root 1 0 R >>\n".encode())
            f.write(b"startxref\n")
            f.write(f"{xref_offset}\n".encode())
            f.write(b"%%EOF\n")


def main():
    pdf = SimplePDF()

    # === HALAMAN JUDUL ===
    pdf.add_space(100)
    pdf.add_title("PANDUAN LENGKAP", 20)
    pdf.add_title("PENYEMBUHAN TUKAK LAMBUNG", 20)
    pdf.add_title("(PEPTIC ULCER DISEASE)", 16)
    pdf.add_space(20)
    pdf.add_text("Berdasarkan Jurnal Ilmiah & Uji Klinis")
    pdf.add_space(10)
    pdf.add_text("Mencakup: Obat Farmasi, Obat Herbal (dengan Dosis),")
    pdf.add_text("Makanan & Minuman (Spesifik), Aktivitas, Pola Tidur,")
    pdf.add_text("dan Penanganan Saat Nyeri Kumat")
    pdf.add_space(40)
    pdf.add_text("Disusun dari sumber:")
    pdf.add_text("- PubMed / NCBI / NIH", indent=10)
    pdf.add_text("- JAMA Network", indent=10)
    pdf.add_text("- The Lancet", indent=10)
    pdf.add_text("- Springer / Journal of Gastroenterology", indent=10)
    pdf.add_text("- BMJ Gut", indent=10)
    pdf.add_space(40)
    pdf.add_text(f"Tanggal penyusunan: 15 Juni 2026")
    pdf.add_space(10)
    pdf.add_bold_text("DISCLAIMER: Dokumen ini bersifat edukatif. Konsultasikan")
    pdf.add_bold_text("dengan dokter gastroenterologi untuk penanganan personal.")

    # === BAGIAN A: OBAT FARMASI ===
    pdf._new_page()
    pdf.add_title("A. OBAT FARMASI (Terapi Utama)", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("1. PPI (Proton Pump Inhibitor)")
    pdf.add_text("Contoh: Omeprazole, Lansoprazole, Esomeprazole, Pantoprazole")
    pdf.add_text("Dosis: 20-40 mg, 1x sehari (pagi, perut kosong)")
    pdf.add_text("Waktu: 30 menit SEBELUM makan pagi")
    pdf.add_text("Durasi: 4-8 minggu")
    pdf.add_text("Efektivitas: Menyembuhkan 80-100% tukak")
    pdf.add_text("Sumber: PubMed PMID 39466269")
    pdf.add_space(8)

    pdf.add_heading("2. Vonoprazan (P-CAB - Generasi Baru)")
    pdf.add_text("Dosis: 20 mg, 1x sehari")
    pdf.add_text("Keunggulan: Lebih kuat dari PPI, bekerja lebih cepat")
    pdf.add_text("Sumber: Springer - Guidelines 2020")
    pdf.add_space(8)

    pdf.add_heading("3. Sucralfate (Pelindung Luka)")
    pdf.add_text("Dosis: 1 gram (1000 mg), 4x sehari")
    pdf.add_text("Waktu: 1 jam sebelum makan (3x) + sebelum tidur (1x)")
    pdf.add_text("Cara kerja: Melapisi luka tukak, melindungi dari asam")
    pdf.add_text("Sumber: PubMed PMID 2190304")
    pdf.add_space(8)

    pdf.add_heading("4. Antasida (Pereda Nyeri Cepat)")
    pdf.add_text("Contoh: Mylanta, Promag, Polysilane, Aluminium/Magnesium Hydroxide")
    pdf.add_text("Dosis: 10-20 ml (cair) atau 1-2 tablet kunyah")
    pdf.add_text("Waktu: Saat nyeri muncul, atau 1-3 jam setelah makan")
    pdf.add_text("Efek: Menetralkan asam dalam 3-5 menit")
    pdf.add_text("Sumber: NCBI Books NBK526049")
    pdf.add_space(8)

    pdf.add_heading("5. Antibiotik (untuk eradikasi H. pylori)")
    pdf.add_text("Triple Therapy (7-14 hari):")
    pdf.add_text("- Amoxicillin 1000 mg, 2x sehari", indent=10)
    pdf.add_text("- Clarithromycin 500 mg, 2x sehari", indent=10)
    pdf.add_text("- PPI (Omeprazole 20 mg), 2x sehari", indent=10)
    pdf.add_text("Sumber: JAMA 2024, Springer Guidelines 2020")

    # === BAGIAN B: OBAT HERBAL DENGAN DOSIS ===
    pdf._new_page()
    pdf.add_title("B. OBAT HERBAL (Pendukung) - DENGAN DOSIS", 16)
    pdf.add_line()
    pdf.add_bold_text("Catatan: Herbal = PENDUKUNG, bukan pengganti obat utama!")
    pdf.add_space(8)

    pdf.add_heading("1. KUNYIT (Curcuma longa / Curcumin)")
    pdf.add_bold_text("Dosis berdasarkan uji klinis Phase II:")
    pdf.add_text("- 600 mg (2 kapsul @ 300 mg), diminum 5x sehari", indent=10)
    pdf.add_text("- Waktu minum: 30 menit sebelum makan (3x),", indent=10)
    pdf.add_text("  jam 16:00 (1x), dan sebelum tidur (1x)", indent=10)
    pdf.add_text("- Durasi: minimal 4 minggu", indent=10)
    pdf.add_text("- Hasil: 48% tukak hilang dalam 4 minggu,", indent=10)
    pdf.add_text("  76% hilang dalam 12 minggu", indent=10)
    pdf.add_text("Dosis alternatif (RCT lain): 500 mg/hari sebagai adjuvan")
    pdf.add_text("Sumber: PubMed PMID 11485087; UWA Repository (RCT 2016)")
    pdf.add_space(8)

    pdf.add_heading("2. MADU (terutama Manuka Honey UMF 20+)")
    pdf.add_bold_text("Dosis berdasarkan uji klinis:")
    pdf.add_text("- 20 gram per hari (sekitar 1 sendok makan penuh)", indent=10)
    pdf.add_text("- Atau: 5 gram (1 sendok teh), 3x sehari", indent=10)
    pdf.add_text("- Waktu: 30 menit sebelum makan", indent=10)
    pdf.add_text("- Bisa dicampur air hangat (BUKAN panas >40C)", indent=10)
    pdf.add_text("- Durasi: 4 minggu", indent=10)
    pdf.add_text("- Hasil: Perbaikan 73-100% pada GERD/esofagitis", indent=10)
    pdf.add_text("  Sensitif membunuh H. pylori pada konsentrasi 20%", indent=10)
    pdf.add_text("Sumber: PubMed PMID 38268884; PMID 8308841; Cambridge 2010")
    pdf.add_space(8)

    pdf.add_heading("3. LIDAH BUAYA (Aloe Vera)")
    pdf.add_bold_text("Dosis berdasarkan uji klinis:")
    pdf.add_text("- Aloe vera syrup: 10 ml per hari", indent=10)
    pdf.add_text("  (standar 5 mg polisakarida per ml)", indent=10)
    pdf.add_text("- Atau gel lidah buaya segar: 2 sendok makan (30 ml)", indent=10)
    pdf.add_text("  2x sehari (pagi dan malam)", indent=10)
    pdf.add_text("- Waktu: 20-30 menit sebelum makan", indent=10)
    pdf.add_text("- Durasi: 4 minggu", indent=10)
    pdf.add_text("- Cara kerja: Gastroprotektif, meningkatkan IL-10", indent=10)
    pdf.add_text("  (anti-inflamasi), mengurangi lesi tukak", indent=10)
    pdf.add_text("Sumber: PubMed PMID 26742306; PMC4087681")
    pdf.add_space(8)

    pdf.add_heading("4. PROPOLIS")
    pdf.add_bold_text("Dosis berdasarkan studi:")
    pdf.add_text("- Ekstrak propolis: 400-500 mg per hari", indent=10)
    pdf.add_text("- Atau tetes propolis cair: 20-30 tetes, 2-3x sehari", indent=10)
    pdf.add_text("- Waktu: Sebelum makan", indent=10)
    pdf.add_text("- Durasi: 2-4 minggu", indent=10)
    pdf.add_text("- Cara kerja: Menghambat H. pylori, anti-inflamasi,", indent=10)
    pdf.add_text("  mempercepat penyembuhan mukosa", indent=10)
    pdf.add_text("Sumber: PubMed PMID 40944192; PMC6893770")
    pdf.add_space(8)

    pdf.add_heading("5. DGL (Deglycyrrhizinated Licorice / Akar Manis)")
    pdf.add_bold_text("Dosis berdasarkan uji klinis double-blind:")
    pdf.add_text("- 760 mg, 3x sehari", indent=10)
    pdf.add_text("- Waktu: 20 menit sebelum makan", indent=10)
    pdf.add_text("- Bentuk: Tablet kunyah (HARUS dikunyah)", indent=10)
    pdf.add_text("- Durasi: 4-8 minggu", indent=10)
    pdf.add_text("- Hasil: Reduksi ukuran tukak 78% vs plasebo 34%", indent=10)
    pdf.add_text("- PENTING: Gunakan DGL (sudah dihilangkan", indent=10)
    pdf.add_text("  glycyrrhizin-nya), BUKAN licorice biasa", indent=10)
    pdf.add_text("Sumber: BMJ Gut 14(9):711; CASI.org; PubMed PMID 4584640")
    pdf.add_space(8)

    pdf.add_heading("6. JUS KUBIS / KOL (Vitamin U)")
    pdf.add_bold_text("Dosis berdasarkan studi Cheney (klasik):")
    pdf.add_text("- 1 liter (1000 ml) jus kubis segar per hari", indent=10)
    pdf.add_text("- Dibagi: 200 ml (1 gelas), 5x sehari", indent=10)
    pdf.add_text("- Waktu: Sebelum tiap makan + sela waktu makan", indent=10)
    pdf.add_text("- HARUS segar (di-jus langsung, tidak dimasak)", indent=10)
    pdf.add_text("- Durasi: 7-21 hari", indent=10)
    pdf.add_text("- Hasil LUAR BIASA: Rata-rata sembuh 10 hari", indent=10)
    pdf.add_text("  (vs 42 hari tanpa jus kubis)", indent=10)
    pdf.add_text("Sumber: PubMed PMID 18104715; PMC1521464")

    # === BAGIAN C: MAKANAN SPESIFIK ===
    pdf._new_page()
    pdf.add_title("C. MAKANAN - CONTOH SPESIFIK", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("MAKANAN YANG DIANJURKAN (Aman & Mendukung Penyembuhan)")
    pdf.add_space(5)

    pdf.add_bold_text("Karbohidrat/Sumber Energi:")
    pdf.add_text("- Nasi putih (pulen, tidak keras)", indent=10)
    pdf.add_text("- Bubur ayam (tanpa sambal/kecap berlebih)", indent=10)
    pdf.add_text("- Oatmeal/havermut (rebus dengan air)", indent=10)
    pdf.add_text("- Roti tawar putih, roti gandum lembut", indent=10)
    pdf.add_text("- Kentang rebus/panggang (tanpa mentega berlebih)", indent=10)
    pdf.add_text("- Mie rebus lembut (kuah bening, bukan goreng)", indent=10)
    pdf.add_text("- Biskuit crackers (misal: Regal, Marie)", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("Protein (Lauk):")
    pdf.add_text("- Ikan kukus/rebus: kakap, nila, tongkol, salmon", indent=10)
    pdf.add_text("- Ayam rebus/kukus (tanpa kulit, tanpa goreng)", indent=10)
    pdf.add_text("- Telur rebus setengah matang atau orak-arik", indent=10)
    pdf.add_text("- Tahu kukus / tahu rebus (BUKAN tahu goreng)", indent=10)
    pdf.add_text("- Tempe kukus / tempe bacem tanpa banyak gula", indent=10)
    pdf.add_text("- Daging sapi rebus empuk (sup/soto bening)", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("Sayuran (yang aman):")
    pdf.add_text("- Bayam rebus", indent=10)
    pdf.add_text("- Wortel rebus/kukus", indent=10)
    pdf.add_text("- Labu siam", indent=10)
    pdf.add_text("- Brokoli kukus (mengandung sulforaphane anti-H.pylori)", indent=10)
    pdf.add_text("- Kubis/kol (lebih baik dijus mentah)", indent=10)
    pdf.add_text("- Kangkung rebus (sedikit)", indent=10)
    pdf.add_text("- Timun (tanpa kulit)", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("Buah-buahan (non-asam):")
    pdf.add_text("- Pisang (sangat dianjurkan - flavonoid pelindung)", indent=10)
    pdf.add_text("- Pepaya matang", indent=10)
    pdf.add_text("- Melon", indent=10)
    pdf.add_text("- Semangka", indent=10)
    pdf.add_text("- Apel (kupas kulitnya)", indent=10)
    pdf.add_text("- Pir matang", indent=10)
    pdf.add_text("- Alpukat", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("Probiotik (mempercepat eradikasi H. pylori 82.2%):")
    pdf.add_text("- Yogurt plain (tanpa perasa asam)", indent=10)
    pdf.add_text("- Yakult / minuman probiotik", indent=10)
    pdf.add_text("- Tempe (fermentasi alami)", indent=10)
    pdf.add_text("- Kimchi (sedikit, tidak terlalu pedas)", indent=10)
    pdf.add_text("Sumber: PubMed PMID 39351739")

    # === MAKANAN PANTANGAN SPESIFIK ===
    pdf._new_page()
    pdf.add_title("MAKANAN PANTANGAN (Harus Dihindari) - SPESIFIK", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("1. MAKANAN BERMINYAK / DIGORENG:")
    pdf.add_text("- Bakso goreng, tahu goreng, tempe goreng kering", indent=10)
    pdf.add_text("- Ayam goreng tepung (KFC, McD, dll)", indent=10)
    pdf.add_text("- Gorengan: bakwan, risoles, pisang goreng, cireng goreng", indent=10)
    pdf.add_text("- Mie goreng (instan maupun restoran)", indent=10)
    pdf.add_text("- Nasi goreng berminyak banyak", indent=10)
    pdf.add_text("- Kerupuk (banyak minyak)", indent=10)
    pdf.add_text("- Martabak minyak", indent=10)
    pdf.add_text("- French fries / kentang goreng", indent=10)
    pdf.add_text("- Samosa, lumpia goreng", indent=10)
    pdf.add_text("Alasan: Lemak memperlambat pengosongan lambung,", indent=10)
    pdf.add_text("meningkatkan tekanan pada luka tukak", indent=10)
    pdf.add_space(8)

    pdf.add_heading("2. MAKANAN PEDAS:")
    pdf.add_text("- Sambal (semua jenis: terasi, matah, ijo)", indent=10)
    pdf.add_text("- Mie pedas (Samyang, mie instan level pedas)", indent=10)
    pdf.add_text("- Seblak", indent=10)
    pdf.add_text("- Makaroni pedas", indent=10)
    pdf.add_text("- Ayam geprek pedas", indent=10)
    pdf.add_text("- Rica-rica, balado", indent=10)
    pdf.add_text("- Rendang yang sangat pedas", indent=10)
    pdf.add_text("- Sate padang pedas", indent=10)
    pdf.add_text("- Rawon (jika ditambah sambal banyak)", indent=10)
    pdf.add_text("- Cuka/saus pedas", indent=10)
    pdf.add_text("Alasan: Capsaicin mengiritasi mukosa lambung", indent=10)
    pdf.add_text("yang sedang luka/terbuka", indent=10)
    pdf.add_space(8)

    pdf.add_heading("3. MAKANAN SANGAT ASAM:")
    pdf.add_text("- Jeruk nipis, lemon langsung", indent=10)
    pdf.add_text("- Asinan (sayur/buah)", indent=10)
    pdf.add_text("- Rujak (dengan bumbu asam)", indent=10)
    pdf.add_text("- Acar (timun acar cuka)", indent=10)
    pdf.add_text("- Mangga muda", indent=10)
    pdf.add_text("- Nanas (pH sangat rendah)", indent=10)
    pdf.add_text("- Tomat mentah berlebihan", indent=10)
    pdf.add_text("- Saus tomat berlebihan", indent=10)
    pdf.add_text("- Pempek dengan cuka kental", indent=10)
    pdf.add_text("- Soto dengan banyak jeruk nipis", indent=10)
    pdf.add_text("Alasan: Asam memperburuk iritasi pada luka tukak", indent=10)
    pdf.add_space(8)

    pdf.add_heading("4. MAKANAN OLAHAN / PENGAWET TINGGI:")
    pdf.add_text("- Mie instan (semua merek - bumbu sangat asam)", indent=10)
    pdf.add_text("- Sosis (banyak pengawet nitrat)", indent=10)
    pdf.add_text("- Nugget ayam olahan", indent=10)
    pdf.add_text("- Kornet kaleng", indent=10)
    pdf.add_text("- Makanan kalengan (sarden, dll)", indent=10)
    pdf.add_text("- Keripik/snack kemasan (Lays, Chitato, dll)", indent=10)
    pdf.add_text("- Fast food (burger, pizza delivery)", indent=10)
    pdf.add_text("Alasan: Pengawet dan MSG berlebih mengiritasi mukosa", indent=10)
    pdf.add_space(8)

    pdf.add_heading("5. MAKANAN YANG MENINGKATKAN ASAM:")
    pdf.add_text("- Coklat (merelaksasi sfingter esofagus bawah)", indent=10)
    pdf.add_text("- Permen mint (efek yang sama)", indent=10)
    pdf.add_text("- Durian (asam lambung + gas tinggi)", indent=10)
    pdf.add_text("- Tape / makanan fermentasi alkohol", indent=10)
    pdf.add_text("- Ketan (sulit dicerna, lama di lambung)", indent=10)
    pdf.add_text("- Daging berlemak (kambing, babi berlemak)", indent=10)
    pdf.add_text("- Santan kental (opor, gulai, kari pekat)", indent=10)

    # === BAGIAN D: MINUMAN ===
    pdf._new_page()
    pdf.add_title("D. MINUMAN - DIANJURKAN vs PANTANGAN", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("MINUMAN YANG DIANJURKAN:")
    pdf.add_space(3)
    pdf.add_bold_text("1. Jus kubis/kol segar")
    pdf.add_text("   Dosis: 200 ml x 5 kali sehari = 1 liter/hari", indent=10)
    pdf.add_text("   Hasil: Sembuh rata-rata 10 hari (studi Cheney)", indent=10)
    pdf.add_space(3)
    pdf.add_bold_text("2. Air madu hangat")
    pdf.add_text("   Dosis: 1 sdm madu + 200 ml air hangat (maks 40C)", indent=10)
    pdf.add_text("   Waktu: Pagi hari & sebelum tidur", indent=10)
    pdf.add_space(3)
    pdf.add_bold_text("3. Air putih")
    pdf.add_text("   Minimal 8 gelas/hari, hangat lebih baik", indent=10)
    pdf.add_space(3)
    pdf.add_bold_text("4. Susu almond / susu oat")
    pdf.add_text("   Tidak merangsang produksi asam berlebih", indent=10)
    pdf.add_text("   (Berbeda dengan susu sapi yang REBOUND ACID)", indent=10)
    pdf.add_space(3)
    pdf.add_bold_text("5. Jus lidah buaya")
    pdf.add_text("   Dosis: 10-30 ml, 2x sehari sebelum makan", indent=10)
    pdf.add_space(3)
    pdf.add_bold_text("6. Air jahe hangat (sedikit)")
    pdf.add_text("   1 ruas jahe kecil diiris, seduh air hangat", indent=10)
    pdf.add_text("   Anti-inflamasi dan mengurangi mual", indent=10)
    pdf.add_space(3)
    pdf.add_bold_text("7. Teh chamomile")
    pdf.add_text("   Anti-spasmodik, menenangkan lambung", indent=10)
    pdf.add_space(10)

    pdf.add_heading("MINUMAN YANG DILARANG:")
    pdf.add_space(3)
    pdf.add_text("X  Kopi (hitam, susu, latte, espresso, kopi sachet)", indent=10)
    pdf.add_text("   -> Kafein meningkatkan sekresi asam lambung", indent=10)
    pdf.add_text("X  Teh kental (teh tarik, teh botol manis berlebih)", indent=10)
    pdf.add_text("X  Alkohol (bir, wine, vodka, arak, tuak)", indent=10)
    pdf.add_text("   -> Merusak mukosa langsung + meningkatkan asam", indent=10)
    pdf.add_text("X  Minuman bersoda (Coca-Cola, Sprite, Fanta, dll)", indent=10)
    pdf.add_text("   -> Gas + asam karbonat mengiritasi", indent=10)
    pdf.add_text("X  Jus jeruk, jus lemon, jus tomat", indent=10)
    pdf.add_text("   -> pH sangat rendah (asam)", indent=10)
    pdf.add_text("X  Minuman energi (Kratingdaeng, Extra Joss, M150)", indent=10)
    pdf.add_text("   -> Kafein + asam sitrat tinggi", indent=10)
    pdf.add_text("X  Susu sapi murni (awalnya meredakan,", indent=10)
    pdf.add_text("   tapi memicu REBOUND sekresi asam lebih banyak)", indent=10)
    pdf.add_text("X  Es/minuman sangat dingin berlebihan", indent=10)
    pdf.add_text("   -> Menyebabkan vasokonstriksi mukosa", indent=10)

    # === BAGIAN E: KEGIATAN/AKTIVITAS ===
    pdf._new_page()
    pdf.add_title("E. KEGIATAN / AKTIVITAS", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("AKTIVITAS YANG MENDUKUNG PENYEMBUHAN:")
    pdf.add_space(3)
    pdf.add_bold_text("1. Olahraga Ringan-Sedang (30-45 menit/hari)")
    pdf.add_text("   Contoh spesifik:", indent=10)
    pdf.add_text("   - Jalan kaki pagi/sore (30 menit)", indent=10)
    pdf.add_text("   - Bersepeda santai", indent=10)
    pdf.add_text("   - Renang (kecepatan rendah)", indent=10)
    pdf.add_text("   - Yoga (pose ringan, hindari inversi)", indent=10)
    pdf.add_text("   - Tai chi", indent=10)
    pdf.add_text("   - Senam pagi ringan", indent=10)
    pdf.add_text("   Bukti: Mengurangi sekresi asam, meningkatkan imunitas", indent=10)
    pdf.add_text("   Sumber: PubMed PMID 27282926", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("2. Manajemen Stres (SANGAT PENTING)")
    pdf.add_text("   Stres meningkatkan risiko tukak 2.2x lipat!", indent=10)
    pdf.add_text("   Contoh kegiatan:", indent=10)
    pdf.add_text("   - Meditasi mindfulness 15-20 menit/hari", indent=10)
    pdf.add_text("   - Deep breathing (napas perut) 5 menit tiap 2 jam", indent=10)
    pdf.add_text("   - Mendengarkan musik relaksasi", indent=10)
    pdf.add_text("   - Menulis jurnal (journaling)", indent=10)
    pdf.add_text("   - Berkebun, memelihara tanaman", indent=10)
    pdf.add_text("   - Ngobrol dengan teman/keluarga", indent=10)
    pdf.add_text("   - Terapi warna/seni (art therapy)", indent=10)
    pdf.add_text("   Sumber: PubMed PMID 25111233; PMID 34691208", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("3. Teknik Relaksasi Terbukti")
    pdf.add_text("   - Progressive Muscle Relaxation (PMR)", indent=10)
    pdf.add_text("   - Body scan meditation", indent=10)
    pdf.add_text("   - Visualisasi (bayangkan luka lambung sembuh)", indent=10)
    pdf.add_text("   Bukti: Mengurangi paparan asam esofagus", indent=10)
    pdf.add_text("   Sumber: PubMed PMID 8020690", indent=10)
    pdf.add_space(10)

    pdf.add_heading("AKTIVITAS YANG HARUS DIHINDARI:")
    pdf.add_space(3)
    pdf.add_text("X  Olahraga berat (angkat besi, HIIT, CrossFit)", indent=10)
    pdf.add_text("   -> Meningkatkan tekanan intra-abdominal & asam", indent=10)
    pdf.add_text("X  Lari marathon / sprint intensitas tinggi", indent=10)
    pdf.add_text("X  Sit-up/crunch berlebihan saat perut sakit", indent=10)
    pdf.add_text("X  Begadang/kerja shift malam", indent=10)
    pdf.add_text("X  Merokok (melemahkan mukosa, memperlambat sembuh)", indent=10)
    pdf.add_text("X  Makan sambil bekerja/stress/terburu-buru", indent=10)
    pdf.add_text("X  Langsung tidur/rebahan setelah makan", indent=10)
    pdf.add_text("   (tunggu minimal 2-3 jam)", indent=10)
    pdf.add_text("X  Minum NSAID (Ibuprofen, Aspirin, Piroxicam,", indent=10)
    pdf.add_text("   Mefenamat, Naproxen) untuk nyeri apapun", indent=10)
    pdf.add_text("   -> Ini PENYEBAB UTAMA #2 tukak lambung!", indent=10)

    # === BAGIAN F: POLA TIDUR ===
    pdf._new_page()
    pdf.add_title("F. POLA TIDUR (Sangat Berpengaruh!)", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("BUKTI ILMIAH:")
    pdf.add_text("- Insomnia meningkatkan risiko tukak 19%")
    pdf.add_text("  (Mendelian Randomization, PMC8487841, 2021)")
    pdf.add_text("- Tidur lama + berkualitas = risiko tukak TURUN")
    pdf.add_text("  (Studi Taiwan 2025, MedSci)")
    pdf.add_text("- Kualitas tidur buruk = kekambuhan meningkat")
    pdf.add_text("  (Nature, 2019)")
    pdf.add_text("- Stres tinggi + kurang tidur = risiko 2.9x lipat")
    pdf.add_text("  (PubMed PMID 1558442)")
    pdf.add_space(8)

    pdf.add_heading("JADWAL TIDUR IDEAL:")
    pdf.add_space(3)
    pdf.add_bold_text("Durasi: 7-8 jam per malam (MINIMUM)")
    pdf.add_space(3)
    pdf.add_text("Jam tidur ideal: 21:30 - 22:00 WIB")
    pdf.add_text("Jam bangun ideal: 05:00 - 06:00 WIB")
    pdf.add_space(5)

    pdf.add_heading("ATURAN TIDUR UNTUK PENDERITA TUKAK:")
    pdf.add_text("1. JANGAN makan 2-3 jam sebelum tidur", indent=5)
    pdf.add_text("   (makan terakhir maksimal jam 19:00-19:30)", indent=5)
    pdf.add_text("2. Tinggikan kepala tempat tidur 15-20 cm", indent=5)
    pdf.add_text("   (cegah asam naik/refluks malam hari)", indent=5)
    pdf.add_text("3. Tidur miring ke KIRI (mengurangi refluks)", indent=5)
    pdf.add_text("4. Hindari kafein setelah jam 14:00", indent=5)
    pdf.add_text("5. Matikan HP/layar 30 menit sebelum tidur", indent=5)
    pdf.add_text("6. Kamar gelap + sejuk (22-24 derajat C)", indent=5)
    pdf.add_text("7. Jadwal konsisten (tidur & bangun jam sama)", indent=5)
    pdf.add_text("8. Boleh minum teh chamomile 30 menit sebelum tidur", indent=5)
    pdf.add_space(8)

    pdf.add_heading("JIKA TERBANGUN KARENA NYERI MALAM:")
    pdf.add_text("- Minum antasida cair (Mylanta/Promag) langsung")
    pdf.add_text("- Minum air hangat sedikit")
    pdf.add_text("- Duduk/semi-duduk, JANGAN langsung rebah")
    pdf.add_text("- Makan 1-2 keping biskuit crackers")
    pdf.add_text("- Napas dalam perlahan 5-10x")

    # === BAGIAN G: PENANGANAN SAAT KUMAT ===
    pdf._new_page()
    pdf.add_title("G. SAAT KUMAT: Cara Hilangkan Nyeri", 16)
    pdf.add_title("   Agar Bisa Makan Dengan Tenang", 14)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("LANGKAH DARURAT (Urutan Prioritas):")
    pdf.add_space(3)

    pdf.add_bold_text("LANGKAH 1: Minum Antasida (Efek 3-5 menit)")
    pdf.add_text("- Mylanta cair 10-20 ml, ATAU", indent=10)
    pdf.add_text("- Promag tablet 1-2 tablet (kunyah), ATAU", indent=10)
    pdf.add_text("- Polysilane 1-2 sendok takar", indent=10)
    pdf.add_text("- Langsung menetralkan asam yang menyerang luka", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("LANGKAH 2: Minum Sucralfate (Efek 15-30 menit)")
    pdf.add_text("- Sucralfate suspensi 10 ml (1 sachet), ATAU", indent=10)
    pdf.add_text("- Sucralfate tablet 1 gram (kunyah/telan)", indent=10)
    pdf.add_text("- Melapisi luka agar tidak perih saat makan", indent=10)
    pdf.add_text("- Diminum 1 JAM SEBELUM makan", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("LANGKAH 3: Tunggu 15-30 menit, lalu Makan")
    pdf.add_text("- Setelah antasida + sucralfate bekerja,", indent=10)
    pdf.add_text("  lambung sudah 'terlapisi' dan asam netral", indent=10)
    pdf.add_text("- BARU mulai makan dengan tenang", indent=10)
    pdf.add_space(5)

    pdf.add_bold_text("LANGKAH 4: Makan yang TEPAT")
    pdf.add_text("- Pilih makanan LUNAK & HANGAT:", indent=10)
    pdf.add_text("  * Bubur nasi hangat + telur rebus", indent=10)
    pdf.add_text("  * Roti tawar + madu", indent=10)
    pdf.add_text("  * Pisang matang (2-3 buah)", indent=10)
    pdf.add_text("  * Oatmeal + pisang", indent=10)
    pdf.add_text("  * Sup ayam bening hangat", indent=10)
    pdf.add_text("  * Kentang rebus halus", indent=10)
    pdf.add_text("- Makan SEDIKIT tapi SERING (5-6x sehari)", indent=10)
    pdf.add_text("- Kunyah pelan-pelan (20-30x per suapan)", indent=10)
    pdf.add_text("- Jangan makan terlalu penuh", indent=10)
    pdf.add_space(8)

    pdf.add_heading("TIPS TAMBAHAN MEREDAKAN NYERI:")
    pdf.add_space(3)
    pdf.add_text("1. Kompres hangat di ulu hati (10-15 menit)")
    pdf.add_text("2. Duduk tegak atau sedikit condong ke depan")
    pdf.add_text("3. Napas perut dalam: tarik 4 detik, tahan 4, buang 6")
    pdf.add_text("4. Longgarkan ikat pinggang/celana")
    pdf.add_text("5. Minum air hangat sedikit-sedikit")
    pdf.add_text("6. JANGAN minum susu sapi (rebound acid!)")
    pdf.add_text("7. JANGAN minum Ibuprofen/Aspirin untuk nyeri!")
    pdf.add_text("   (Gunakan Paracetamol jika perlu obat nyeri)")
    pdf.add_space(8)

    pdf.add_heading("KAPAN HARUS KE DOKTER/IGD:")
    pdf.add_text("!! Muntah darah (merah/hitam seperti kopi)")
    pdf.add_text("!! BAB hitam seperti aspal (melena)")
    pdf.add_text("!! Nyeri sangat hebat tidak hilang > 2 jam")
    pdf.add_text("!! Perut kaku seperti papan")
    pdf.add_text("!! Demam tinggi + nyeri perut")
    pdf.add_text("!! Pusing berat + lemas (tanda perdarahan)")

    # === BAGIAN H: JADWAL HARIAN ===
    pdf._new_page()
    pdf.add_title("H. CONTOH JADWAL HARIAN IDEAL", 16)
    pdf.add_line()
    pdf.add_space(5)

    schedule = [
        ("05:30", "Bangun, minum air hangat + 1 sdm madu"),
        ("05:45", "PPI (Omeprazole 20mg) - perut kosong"),
        ("06:00", "Jus kubis segar 200 ml (gelas ke-1)"),
        ("06:15", "Olahraga ringan: jalan kaki 30 menit"),
        ("07:00", "SARAPAN: Oatmeal + pisang + madu"),
        ("09:00", "Snack 1: Yogurt plain + 1 keping biskuit Regal"),
        ("09:30", "Jus kubis 200 ml (gelas ke-2)"),
        ("10:00", "Aktivitas ringan / kerja"),
        ("12:00", "Jus kubis 200 ml (gelas ke-3)"),
        ("12:30", "MAKAN SIANG: Nasi + ikan kukus + sayur bayam rebus"),
        ("       ", "  + sup wortel + pisang"),
        ("15:00", "Snack 2: Roti tawar + alpukat / crackers + teh chamomile"),
        ("15:30", "Jus kubis 200 ml (gelas ke-4)"),
        ("16:00", "Kunyit 600 mg (2 kapsul) - sesuai studi"),
        ("18:00", "Jus kubis 200 ml (gelas ke-5)"),
        ("18:30", "MAKAN MALAM: Bubur ayam + telur setengah matang"),
        ("       ", "  + tahu kukus + pepaya"),
        ("19:30", "Aloe vera 10 ml / DGL 760 mg tablet kunyah"),
        ("20:00", "Relaksasi: meditasi/napas dalam 15 menit"),
        ("20:30", "Kunyit 600 mg (sebelum tidur - sesuai studi)"),
        ("21:00", "Air madu hangat + teh chamomile"),
        ("21:30", "Matikan HP, siap tidur"),
        ("22:00", "TIDUR (target 7-8 jam, posisi miring kiri)"),
    ]

    for time, activity in schedule:
        pdf.add_text(f"  {time}  |  {activity}")

    pdf.add_space(10)
    pdf.add_heading("CATATAN POLA MAKAN:")
    pdf.add_text("- Makan 5-6x sehari (3 utama + 2-3 snack)")
    pdf.add_text("- Porsi kecil-sedang (jangan sampai terlalu kenyang)")
    pdf.add_text("- Kunyah 20-30x per suap")
    pdf.add_text("- Makan dalam keadaan tenang, JANGAN sambil kerja")
    pdf.add_text("- Jangan biarkan lambung kosong lebih dari 3-4 jam")

    # === HALAMAN REFERENSI ===
    pdf._new_page()
    pdf.add_title("REFERENSI JURNAL ILMIAH", 16)
    pdf.add_line()
    pdf.add_space(5)

    refs = [
        "1. Peptic Ulcer Disease (2024). PubMed PMID 39466269. NIH.",
        "2. Peptic Ulcer Disease: A Review. JAMA 2024;332(19).",
        "3. Evidence-based guidelines PUD 2020. J Gastroenterol 2021.",
        "4. Phase II trial turmeric on peptic ulcer. PMID 11485087.",
        "5. Adjunctive Therapy Curcumin PU (RCT). UWA Repository 2016.",
        "6. Aloe vera syrup for GERD (RCT). PMID 26742306.",
        "7. Manuka honey in GERD treatment. PMID 38268884.",
        "8. Manuka honey safety UMF20+. Cambridge J 2010.",
        "9. H. pylori sensitivity to manuka honey. PMID 8308841.",
        "10. Sucralfate mechanisms. PMID 2190304.",
        "11. Antacids mechanism. NCBI Books NBK526049.",
        "12. DGL double-blind trial. BMJ Gut 1973;14(9):711.",
        "13. DGL gastric ulcer 78% reduction. CASI.org / PMID 4584640.",
        "14. Vitamin U cabbage juice - Cheney. PMID 18104715.",
        "15. Vitamin U 100 patients. PMC1521464.",
        "16. Propolis anti-H.pylori. PMID 40944192. Nutrients 2025.",
        "17. Probiotics adjuvant eradication. PMID 39351739.",
        "18. Physical activity & PUD. PMID 27282926.",
        "19. Stress increases ulcer 2.2x. PMID 25111233.",
        "20. Mindfulness for gastric patients. PMID 34691208.",
        "21. Insomnia causes PUD (Mendelian). PMC8487841.",
        "22. Sleep quality & PUD recurrence. Nature 2019.",
        "23. Lifestyle & PUD. PMID 29745325.",
        "24. Long sleep reduces PUD. MedSci 2025;22:754.",
        "25. Herbal drugs for PUD review. PMID 36515023.",
    ]

    for ref in refs:
        pdf.add_text(ref, size=9)

    pdf.add_space(20)
    pdf.add_line()
    pdf.add_bold_text("DISCLAIMER")
    pdf.add_text("Dokumen ini disusun dari jurnal ilmiah untuk tujuan EDUKATIF.")
    pdf.add_text("Obat herbal bersifat PENDUKUNG, bukan pengganti terapi utama.")
    pdf.add_text("Selalu konsultasikan dengan dokter gastroenterologi Anda")
    pdf.add_text("untuk penanganan yang sesuai kondisi individual.")
    pdf.add_space(5)
    pdf.add_text("Content was rephrased for compliance with licensing restrictions.", size=8)

    # Generate PDF
    pdf.generate("/projects/sandbox/Panduan_Penyembuhan_Tukak_Lambung.pdf")
    print("PDF berhasil dibuat: Panduan_Penyembuhan_Tukak_Lambung.pdf")


if __name__ == "__main__":
    main()
