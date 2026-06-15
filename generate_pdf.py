#!/usr/bin/env python3
"""
Generate PDF: Panduan Lengkap Penyembuhan Tukak Lambung
Pure Python PDF generation tanpa library eksternal
"""


class PDFWriter:
    """Correct minimal PDF writer with proper object structure."""

    def __init__(self):
        self.objects = []  # list of (obj_number, bytes_content)
        self.obj_counter = 0
        self.pages_obj = None
        self.page_objs = []
        self.font_obj = None
        self.catalog_obj = None

        # Page state
        self.current_stream_lines = []
        self.page_y = 780
        self.margin_left = 50
        self.line_spacing = 14

    def _next_obj_num(self):
        self.obj_counter += 1
        return self.obj_counter

    def _escape(self, text):
        """Escape PDF string."""
        text = text.replace('\\', '\\\\')
        text = text.replace('(', '\\(')
        text = text.replace(')', '\\)')
        # Unicode replacements
        replacements = {
            '\u2013': '-', '\u2014': '--', '\u2018': "'", '\u2019': "'",
            '\u201c': '"', '\u201d': '"', '\u2022': '*', '\u2026': '...',
            '\u00d7': 'x', '\u2264': '<=', '\u2265': '>=', '\u00b1': '+/-',
            '\u2192': '->', '\u2794': '->', '\u25cf': '*', '\u25cb': 'o',
            '\u274c': 'X', '\u2705': 'v', '\u26a0': '!', '\u2615': '',
        }
        for k, v in replacements.items():
            text = text.replace(k, v)
        result = ''
        for ch in text:
            if ord(ch) < 256:
                result += ch
            else:
                result += ''
        return result

    def _check_page(self, lines=1):
        if self.page_y - (lines * self.line_spacing) < 60:
            self._finish_page()
            self.page_y = 780

    def _finish_page(self):
        """Commit current page content as PDF objects."""
        if not self.current_stream_lines:
            return
        stream_content = "\n".join(self.current_stream_lines)
        stream_bytes = stream_content.encode('latin-1', errors='replace')

        # Stream object
        stream_obj_num = self._next_obj_num()
        stream_obj = (
            f"{stream_obj_num} 0 obj\n"
            f"<< /Length {len(stream_bytes)} >>\n"
            f"stream\n"
        ).encode('ascii') + stream_bytes + b"\nendstream\nendobj\n"
        self.objects.append((stream_obj_num, stream_obj))

        # Page object
        page_obj_num = self._next_obj_num()
        page_obj = (
            f"{page_obj_num} 0 obj\n"
            f"<< /Type /Page /Parent 2 0 R "
            f"/MediaBox [0 0 595 842] "
            f"/Contents {stream_obj_num} 0 R "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>\n"
            f"endobj\n"
        ).encode('ascii')
        self.objects.append((page_obj_num, page_obj))
        self.page_objs.append(page_obj_num)
        self.current_stream_lines = []

    def add_title(self, text, size=18):
        self._check_page(3)
        self.page_y -= size + 5
        t = self._escape(text)
        self.current_stream_lines.append(
            f"BT /F1 {size} Tf {self.margin_left} {self.page_y} Td ({t}) Tj ET"
        )
        self.page_y -= 8

    def add_subtitle(self, text, size=14):
        self._check_page(2)
        self.page_y -= size + 3
        t = self._escape(text)
        self.current_stream_lines.append(
            f"BT /F1 {size} Tf {self.margin_left} {self.page_y} Td ({t}) Tj ET"
        )
        self.page_y -= 6

    def add_heading(self, text, size=11):
        self._check_page(2)
        self.page_y -= 6
        t = self._escape(text)
        self.current_stream_lines.append(
            f"BT /F1 {size} Tf {self.margin_left} {self.page_y} Td ({t}) Tj ET"
        )
        self.page_y -= size + 2

    def add_text(self, text, indent=0, size=10):
        self._check_page()
        t = self._escape(text)
        x = self.margin_left + indent
        self.current_stream_lines.append(
            f"BT /F2 {size} Tf {x} {self.page_y} Td ({t}) Tj ET"
        )
        self.page_y -= self.line_spacing

    def add_bold(self, text, indent=0, size=10):
        self._check_page()
        t = self._escape(text)
        x = self.margin_left + indent
        self.current_stream_lines.append(
            f"BT /F1 {size} Tf {x} {self.page_y} Td ({t}) Tj ET"
        )
        self.page_y -= self.line_spacing

    def add_line(self):
        self._check_page()
        self.page_y -= 3
        self.current_stream_lines.append(
            f"0.5 w {self.margin_left} {self.page_y} m 545 {self.page_y} l S"
        )
        self.page_y -= 5

    def add_space(self, h=10):
        self.page_y -= h

    def new_page(self):
        self._finish_page()
        self.page_y = 780

    def save(self, filename):
        # Finish last page
        self._finish_page()

        # Now build the full PDF
        # Object 1: Catalog
        # Object 2: Pages
        # Object 3: Font Bold (Helvetica-Bold)
        # Object 4: Font Regular (Helvetica)
        # Then all page/stream objects already in self.objects

        page_kids = " ".join(f"{p} 0 R" for p in self.page_objs)
        page_count = len(self.page_objs)

        # Fixed objects
        catalog = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        pages = f"2 0 obj\n<< /Type /Pages /Kids [{page_kids}] /Count {page_count} >>\nendobj\n".encode('ascii')
        font_bold = b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>\nendobj\n"
        font_regular = b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>\nendobj\n"

        all_objects = [
            (1, catalog),
            (2, pages),
            (3, font_bold),
            (4, font_regular),
        ] + self.objects

        # Sort by object number
        all_objects.sort(key=lambda x: x[0])

        # Write
        with open(filename, 'wb') as f:
            f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")

            offsets = {}
            for obj_num, obj_bytes in all_objects:
                offsets[obj_num] = f.tell()
                f.write(obj_bytes)

            # xref
            xref_pos = f.tell()
            max_obj = max(offsets.keys())
            f.write(b"xref\n")
            f.write(f"0 {max_obj + 1}\n".encode())
            f.write(b"0000000000 65535 f \n")
            for i in range(1, max_obj + 1):
                if i in offsets:
                    f.write(f"{offsets[i]:010d} 00000 n \n".encode())
                else:
                    f.write(b"0000000000 65535 f \n")

            f.write(b"trailer\n")
            f.write(f"<< /Size {max_obj + 1} /Root 1 0 R >>\n".encode())
            f.write(b"startxref\n")
            f.write(f"{xref_pos}\n".encode())
            f.write(b"%%EOF\n")

        print(f"PDF created: {filename} ({page_count} pages)")


def build_content(pdf):
    # ==================== HALAMAN JUDUL ====================
    pdf.add_space(80)
    pdf.add_title("PANDUAN LENGKAP", 22)
    pdf.add_title("PENYEMBUHAN TUKAK LAMBUNG", 20)
    pdf.add_title("(PEPTIC ULCER DISEASE)", 14)
    pdf.add_space(15)
    pdf.add_text("Berdasarkan 25+ Jurnal Ilmiah & Uji Klinis")
    pdf.add_space(10)
    pdf.add_text("Mencakup:")
    pdf.add_text("  - Obat Farmasi (dengan dosis & jadwal)", indent=10)
    pdf.add_text("  - Obat Herbal (dengan dosis dari uji klinis)", indent=10)
    pdf.add_text("  - Makanan & Minuman SPESIFIK (contoh nyata)", indent=10)
    pdf.add_text("  - Aktivitas fisik & manajemen stres", indent=10)
    pdf.add_text("  - Pola tidur ideal", indent=10)
    pdf.add_text("  - Penanganan darurat saat nyeri kumat", indent=10)
    pdf.add_space(30)
    pdf.add_text("Sumber jurnal:")
    pdf.add_text("  PubMed/NCBI/NIH, JAMA Network, The Lancet,", indent=10)
    pdf.add_text("  BMJ Gut, Springer, Cambridge Journal", indent=10)
    pdf.add_space(30)
    pdf.add_text("Tanggal penyusunan: 15 Juni 2026")
    pdf.add_space(20)
    pdf.add_bold("DISCLAIMER:")
    pdf.add_text("Dokumen ini bersifat EDUKATIF. Obat herbal = PENDUKUNG.")
    pdf.add_text("Selalu konsultasikan dengan dokter gastroenterologi.")

    # ==================== A. OBAT FARMASI ====================
    pdf.new_page()
    pdf.add_title("A. OBAT FARMASI (Terapi Utama)", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("1. PPI (Proton Pump Inhibitor) - OBAT UTAMA")
    pdf.add_text("Contoh: Omeprazole, Lansoprazole, Esomeprazole, Pantoprazole")
    pdf.add_bold("Dosis: 20-40 mg, 1x sehari", indent=5)
    pdf.add_bold("Waktu: Pagi hari, 30 menit SEBELUM makan (perut kosong)", indent=5)
    pdf.add_text("Durasi: 4-8 minggu (tukak kecil 4 minggu, besar 8 minggu)")
    pdf.add_text("Efektivitas: Menyembuhkan 80-100% tukak lambung")
    pdf.add_text("Sumber: PubMed PMID 39466269; Drugs.com Prilosec", size=8)
    pdf.add_space(8)

    pdf.add_heading("2. Vonoprazan (P-CAB) - Generasi Baru, Lebih Kuat")
    pdf.add_bold("Dosis: 20 mg, 1x sehari", indent=5)
    pdf.add_text("Keunggulan: Bekerja lebih cepat dari PPI, tidak perlu perut kosong")
    pdf.add_text("Sumber: Springer - Guidelines PUD 2020", size=8)
    pdf.add_space(8)

    pdf.add_heading("3. Sucralfate (Pelindung Luka Lambung)")
    pdf.add_text("Contoh merk: Inpepsa, Ulsafate, Propepsa")
    pdf.add_bold("Dosis: 1 gram (1000 mg), 4x sehari", indent=5)
    pdf.add_bold("Waktu: 1 jam sebelum makan (3x) + sebelum tidur (1x)", indent=5)
    pdf.add_text("Cara kerja: Melapisi luka tukak seperti 'plester dalam'")
    pdf.add_text("Sumber: PubMed PMID 2190304, 6764389", size=8)
    pdf.add_space(8)

    pdf.add_heading("4. Antasida (Pereda Nyeri CEPAT)")
    pdf.add_text("Contoh merk: Mylanta, Promag, Polysilane, Waisan")
    pdf.add_bold("Dosis: 10-20 ml (cair) atau 1-2 tablet kunyah", indent=5)
    pdf.add_bold("Waktu: SAAT nyeri muncul, atau 1-3 jam setelah makan", indent=5)
    pdf.add_text("Efek: Menetralkan asam dalam 3-5 MENIT")
    pdf.add_text("Sumber: NCBI Books NBK526049", size=8)
    pdf.add_space(8)

    pdf.add_heading("5. Antibiotik (untuk membunuh bakteri H. pylori)")
    pdf.add_text("Triple Therapy standar (7-14 hari):")
    pdf.add_text("  - Amoxicillin 1000 mg, 2x sehari (pagi & malam)", indent=10)
    pdf.add_text("  - Clarithromycin 500 mg, 2x sehari (pagi & malam)", indent=10)
    pdf.add_text("  - PPI (Omeprazole 20 mg), 2x sehari", indent=10)
    pdf.add_text("Harus diminum SAMPAI HABIS, jangan berhenti meski merasa baikan!")
    pdf.add_text("Sumber: JAMA 2024; Springer Guidelines 2020", size=8)

    # ==================== B. OBAT HERBAL + DOSIS ====================
    pdf.new_page()
    pdf.add_title("B. OBAT HERBAL + DOSIS (Dari Uji Klinis)", 16)
    pdf.add_line()
    pdf.add_bold("PENTING: Herbal = PENDUKUNG terapi utama, bukan pengganti!")
    pdf.add_space(8)

    # 1. Kunyit
    pdf.add_heading("1. KUNYIT / TEMULAWAK (Curcuma longa - Curcumin)")
    pdf.add_bold("DOSIS (Phase II Clinical Trial):", indent=5)
    pdf.add_text("  - 600 mg (2 kapsul @300mg), diminum 5x sehari", indent=10)
    pdf.add_bold("WAKTU MINUM:", indent=5)
    pdf.add_text("  - 30 menit sebelum sarapan (600 mg)", indent=10)
    pdf.add_text("  - 30 menit sebelum makan siang (600 mg)", indent=10)
    pdf.add_text("  - 30 menit sebelum makan malam (600 mg)", indent=10)
    pdf.add_text("  - Jam 16:00 / sore (600 mg)", indent=10)
    pdf.add_text("  - Sebelum tidur malam (600 mg)", indent=10)
    pdf.add_text("  Total: 3000 mg / hari (5 x 600 mg)")
    pdf.add_bold("DURASI: Minimal 4 minggu, optimal 12 minggu", indent=5)
    pdf.add_bold("HASIL: 48% sembuh dalam 4 minggu; 76% dalam 12 minggu", indent=5)
    pdf.add_text("Alternatif: Kapsul curcumin 500mg/hari sebagai adjuvan")
    pdf.add_text("Bentuk: Kapsul kunyit, atau kunyit segar di-jus")
    pdf.add_text("Sumber: PubMed PMID 11485087; UWA Repository 2016", size=8)
    pdf.add_space(8)

    # 2. Madu
    pdf.add_heading("2. MADU (Terutama Manuka Honey UMF 20+)")
    pdf.add_bold("DOSIS (Clinical Trial):", indent=5)
    pdf.add_text("  - 20 gram per hari (= 1 sendok makan penuh)", indent=10)
    pdf.add_text("  - ATAU: 5 gram (1 sendok teh), 3x sehari", indent=10)
    pdf.add_bold("WAKTU MINUM:", indent=5)
    pdf.add_text("  - Pagi: 1 sdt madu + 200ml air hangat (maks 40C)", indent=10)
    pdf.add_text("  - Siang: 1 sdt madu sebelum makan siang", indent=10)
    pdf.add_text("  - Malam: 1 sdt madu sebelum tidur", indent=10)
    pdf.add_bold("DURASI: 4 minggu", indent=5)
    pdf.add_bold("HASIL: Perbaikan 73-100% (GERD); membunuh H. pylori", indent=5)
    pdf.add_text("PENTING: Air HANGAT, BUKAN panas (>40C merusak enzim madu)")
    pdf.add_text("Sumber: PubMed PMID 38268884; PMID 8308841", size=8)
    pdf.add_space(8)

    # 3. Lidah Buaya
    pdf.add_heading("3. LIDAH BUAYA (Aloe Vera)")
    pdf.add_bold("DOSIS (Randomized Controlled Trial):", indent=5)
    pdf.add_text("  - Aloe vera syrup: 10 ml per hari", indent=10)
    pdf.add_text("  - ATAU: Gel lidah buaya segar 30 ml (2 sdm), 2x sehari", indent=10)
    pdf.add_bold("WAKTU MINUM:", indent=5)
    pdf.add_text("  - Pagi: 15 ml, 20-30 menit sebelum sarapan", indent=10)
    pdf.add_text("  - Malam: 15 ml, 20-30 menit sebelum makan malam", indent=10)
    pdf.add_bold("DURASI: 4 minggu", indent=5)
    pdf.add_text("Cara kerja: Gastroprotektif, anti-inflamasi (IL-10)")
    pdf.add_text("Sumber: PubMed PMID 26742306; PMC4087681", size=8)

    pdf.new_page()
    # 4. Propolis
    pdf.add_heading("4. PROPOLIS (Produk Lebah)")
    pdf.add_bold("DOSIS:", indent=5)
    pdf.add_text("  - Ekstrak propolis kapsul: 400-500 mg per hari", indent=10)
    pdf.add_text("  - ATAU: Propolis tetes cair: 20-30 tetes, 2-3x sehari", indent=10)
    pdf.add_bold("WAKTU MINUM:", indent=5)
    pdf.add_text("  - Pagi: 10-15 tetes / 200mg kapsul sebelum sarapan", indent=10)
    pdf.add_text("  - Siang: 10-15 tetes / 200mg sebelum makan siang", indent=10)
    pdf.add_text("  - (Opsional) Malam: 10 tetes sebelum tidur", indent=10)
    pdf.add_bold("DURASI: 2-4 minggu", indent=5)
    pdf.add_text("Cara kerja: Menghambat H. pylori, antioksidan, anti-inflamasi")
    pdf.add_text("Sumber: PubMed PMID 40944192; PMC6893770", size=8)
    pdf.add_space(8)

    # 5. DGL
    pdf.add_heading("5. DGL (Deglycyrrhizinated Licorice / Akar Manis)")
    pdf.add_bold("DOSIS (Double-Blind Clinical Trial):", indent=5)
    pdf.add_text("  - 760 mg, 3x sehari", indent=10)
    pdf.add_bold("WAKTU MINUM:", indent=5)
    pdf.add_text("  - 20 menit sebelum sarapan (760 mg - tablet kunyah)", indent=10)
    pdf.add_text("  - 20 menit sebelum makan siang (760 mg)", indent=10)
    pdf.add_text("  - 20 menit sebelum makan malam (760 mg)", indent=10)
    pdf.add_text("  Total: 2280 mg / hari")
    pdf.add_bold("DURASI: 4-8 minggu", indent=5)
    pdf.add_bold("HASIL: Ukuran tukak mengecil 78% (vs plasebo 34%)", indent=5)
    pdf.add_text("PENTING: HARUS tablet KUNYAH (harus kontak saliva)")
    pdf.add_text("PENTING: Gunakan DGL (tanpa glycyrrhizin) bukan licorice biasa!")
    pdf.add_text("Sumber: BMJ Gut 14(9):711; PubMed PMID 4584640", size=8)
    pdf.add_space(8)

    # 6. Jus Kubis
    pdf.add_heading("6. JUS KUBIS/KOL SEGAR (Vitamin U)")
    pdf.add_bold("DOSIS (Studi Dr. Cheney - Stanford):", indent=5)
    pdf.add_text("  - 1 liter (1000 ml) jus kubis segar per hari", indent=10)
    pdf.add_text("  - Dibagi: 200 ml (1 gelas), 5x sehari", indent=10)
    pdf.add_bold("WAKTU MINUM:", indent=5)
    pdf.add_text("  - Pagi bangun tidur: 200 ml", indent=10)
    pdf.add_text("  - Sebelum makan siang: 200 ml", indent=10)
    pdf.add_text("  - Sore (jam 15:00): 200 ml", indent=10)
    pdf.add_text("  - Sebelum makan malam: 200 ml", indent=10)
    pdf.add_text("  - Sebelum tidur: 200 ml", indent=10)
    pdf.add_bold("DURASI: 7-21 hari", indent=5)
    pdf.add_bold("HASIL: Rata-rata SEMBUH dalam 10 HARI!", indent=5)
    pdf.add_text("  (vs 42 hari tanpa jus kubis)")
    pdf.add_text("CARA BUAT: Kubis hijau segar dijus mentah (TIDAK dimasak)")
    pdf.add_text("  Boleh campur sedikit wortel/seledri untuk rasa")
    pdf.add_text("Sumber: PubMed PMID 18104715; PMC1521464", size=8)

    # ==================== C. MAKANAN DIANJURKAN ====================
    pdf.new_page()
    pdf.add_title("C. MAKANAN YANG DIANJURKAN (Spesifik)", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("KARBOHIDRAT / SUMBER ENERGI:")
    pdf.add_text("  - Nasi putih pulen (bukan nasi kering/keras)")
    pdf.add_text("  - Bubur ayam polos (tanpa sambal, sedikit kecap)")
    pdf.add_text("  - Oatmeal / havermut rebus (Quaker, dll)")
    pdf.add_text("  - Roti tawar putih (Sari Roti, dll)")
    pdf.add_text("  - Roti gandum lembut")
    pdf.add_text("  - Kentang rebus/kukus/panggang")
    pdf.add_text("  - Ubi jalar rebus")
    pdf.add_text("  - Mie rebus lembut kuah bening (bukan goreng)")
    pdf.add_text("  - Biskuit crackers (Regal, Marie Regal, Khong Guan)")
    pdf.add_text("  - Makaroni/pasta rebus (saus ringan, bukan pedas)")
    pdf.add_space(5)

    pdf.add_heading("PROTEIN / LAUK PAUK:")
    pdf.add_text("  - Ikan kukus: nila, kakap, tongkol, salmon, dori")
    pdf.add_text("  - Ikan rebus: sup ikan, ikan kuah bening")
    pdf.add_text("  - Ayam rebus/kukus (TANPA kulit, tanpa goreng)")
    pdf.add_text("  - Sup ayam bening (wortel + kentang + ayam suwir)")
    pdf.add_text("  - Telur rebus setengah matang / telur orak-arik")
    pdf.add_text("  - Tahu kukus / tahu putih polos")
    pdf.add_text("  - Tempe kukus / tempe bacem (sedikit bumbu)")
    pdf.add_text("  - Daging sapi rebus empuk (sop daging bening)")
    pdf.add_text("  - Udang/cumi kukus (porsi kecil)")
    pdf.add_space(5)

    pdf.add_heading("SAYURAN (yang aman untuk lambung):")
    pdf.add_text("  - Bayam rebus (bening, tanpa santan)")
    pdf.add_text("  - Wortel rebus/kukus")
    pdf.add_text("  - Labu siam rebus")
    pdf.add_text("  - Brokoli kukus (sulforaphane anti-H.pylori!)")
    pdf.add_text("  - Kembang kol kukus")
    pdf.add_text("  - Kangkung rebus (sedikit, bening)")
    pdf.add_text("  - Timun (kupas kulit)")
    pdf.add_text("  - Sawi putih rebus")
    pdf.add_text("  - Selada (sebagai lalapan tanpa sambal)")
    pdf.add_space(5)

    pdf.add_heading("BUAH-BUAHAN (non-asam):")
    pdf.add_text("  - Pisang (SANGAT DIANJURKAN - flavonoid pelindung)")
    pdf.add_text("  - Pepaya matang")
    pdf.add_text("  - Melon")
    pdf.add_text("  - Semangka")
    pdf.add_text("  - Apel (kupas kulitnya)")
    pdf.add_text("  - Pir matang")
    pdf.add_text("  - Alpukat")
    pdf.add_text("  - Kelapa muda (air + dagingnya)")
    pdf.add_space(5)

    pdf.add_heading("PROBIOTIK (meningkatkan eradikasi H. pylori 82.2%):")
    pdf.add_text("  - Yogurt plain tanpa rasa (Cimory, Biokul plain)")
    pdf.add_text("  - Yakult / minuman probiotik")
    pdf.add_text("  - Tempe (fermentasi alami)")
    pdf.add_text("  - Kefir")
    pdf.add_text("  Sumber: PubMed PMID 39351739", size=8)

    # ==================== MAKANAN PANTANGAN ====================
    pdf.new_page()
    pdf.add_title("D. MAKANAN PANTANGAN (Harus Dihindari)", 16)
    pdf.add_line()
    pdf.add_bold("Berikut contoh SPESIFIK makanan yang harus dihindari:")
    pdf.add_space(5)

    pdf.add_heading("1. GORENGAN / MAKANAN BERMINYAK:")
    pdf.add_text("  X Ayam goreng tepung (KFC, McD, Sabana, dll)")
    pdf.add_text("  X Bakso goreng")
    pdf.add_text("  X Tahu goreng, tempe goreng kering")
    pdf.add_text("  X Gorengan pasar: bakwan, risoles, pisang goreng")
    pdf.add_text("  X Cireng goreng, comro goreng")
    pdf.add_text("  X Mie goreng (instan maupun restoran)")
    pdf.add_text("  X Nasi goreng berminyak banyak")
    pdf.add_text("  X Martabak telur berminyak")
    pdf.add_text("  X French fries / kentang goreng")
    pdf.add_text("  X Kerupuk (banyak minyak)")
    pdf.add_text("  X Lumpia goreng, samosa goreng")
    pdf.add_text("  X Rendang berminyak tebal")
    pdf.add_text("  ALASAN: Lemak memperlambat pengosongan lambung,")
    pdf.add_text("  meningkatkan tekanan pada luka tukak", indent=10)
    pdf.add_space(5)

    pdf.add_heading("2. MAKANAN PEDAS:")
    pdf.add_text("  X Sambal (semua jenis: terasi, matah, ijo, korek)")
    pdf.add_text("  X Mie pedas (Samyang, Indomie level pedas)")
    pdf.add_text("  X Seblak")
    pdf.add_text("  X Makaroni pedas snack")
    pdf.add_text("  X Ayam geprek level pedas")
    pdf.add_text("  X Rica-rica, ayam balado")
    pdf.add_text("  X Sate padang pedas")
    pdf.add_text("  X Cumi/udang balado")
    pdf.add_text("  X Rawon/soto + sambal banyak")
    pdf.add_text("  X Keripik pedas (Maicih, Lays extra pedas)")
    pdf.add_text("  X Kimchi berlebihan")
    pdf.add_text("  ALASAN: Capsaicin mengiritasi mukosa yang luka/terbuka")
    pdf.add_space(5)

    pdf.add_heading("3. MAKANAN SANGAT ASAM:")
    pdf.add_text("  X Jeruk nipis/lemon langsung")
    pdf.add_text("  X Asinan sayur / asinan buah")
    pdf.add_text("  X Rujak (bumbu asam)")
    pdf.add_text("  X Acar cuka")
    pdf.add_text("  X Mangga muda / kedondong")
    pdf.add_text("  X Nanas (pH sangat rendah)")
    pdf.add_text("  X Pempek + cuka kental banyak")
    pdf.add_text("  X Soto/bakso + perasan jeruk nipis banyak")
    pdf.add_text("  X Tomat mentah berlebihan")
    pdf.add_text("  ALASAN: Asam memperburuk iritasi pada luka tukak")

    pdf.new_page()
    pdf.add_heading("4. MAKANAN OLAHAN / PENGAWET TINGGI:")
    pdf.add_text("  X Mie instan SEMUA MERK (bumbu sangat asam)")
    pdf.add_text("  X Sosis olahan (banyak nitrat)")
    pdf.add_text("  X Nugget ayam olahan")
    pdf.add_text("  X Kornet kalengan")
    pdf.add_text("  X Sarden kalengan")
    pdf.add_text("  X Keripik kemasan (Chitato, Lays, Pringles)")
    pdf.add_text("  X Snack manis kemasan berlebihan")
    pdf.add_text("  X Fast food (burger McD/BK, pizza delivery)")
    pdf.add_text("  ALASAN: Pengawet, MSG berlebih mengiritasi mukosa")
    pdf.add_space(5)

    pdf.add_heading("5. MAKANAN YANG MENINGKATKAN ASAM:")
    pdf.add_text("  X Coklat (merelaksasi sfingter esofagus bawah)")
    pdf.add_text("  X Permen mint (efek yang sama)")
    pdf.add_text("  X Durian (gas tinggi + meningkatkan asam)")
    pdf.add_text("  X Tape singkong/ketan (fermentasi alkohol)")
    pdf.add_text("  X Ketan / lontong padat (lama di lambung)")
    pdf.add_text("  X Daging kambing berlemak")
    pdf.add_text("  X Santan kental (opor, gulai, kari pekat)")
    pdf.add_text("  X Jeroan (usus, babat, hati berlebih)")
    pdf.add_text("  X Keju berlemak tinggi berlebihan")
    pdf.add_text("  X Kue-kue bermargarin/mentega banyak")
    pdf.add_text("  ALASAN: Memicu produksi asam berlebih atau")
    pdf.add_text("  memperlambat pencernaan sehingga asam naik", indent=10)

    # ==================== E. MINUMAN ====================
    pdf.new_page()
    pdf.add_title("E. MINUMAN - Dianjurkan vs Dilarang", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("MINUMAN YANG DIANJURKAN:")
    pdf.add_space(3)
    pdf.add_bold("1. Jus kubis/kol segar", indent=5)
    pdf.add_text("   200 ml x 5 kali sehari | Sembuh rata-rata 10 hari", indent=10)
    pdf.add_bold("2. Air madu hangat", indent=5)
    pdf.add_text("   1 sdm madu + 200ml air hangat (maks 40C)", indent=10)
    pdf.add_text("   Waktu: pagi hari & sebelum tidur", indent=10)
    pdf.add_bold("3. Air putih hangat", indent=5)
    pdf.add_text("   Minimal 8 gelas/hari, lebih baik hangat", indent=10)
    pdf.add_bold("4. Susu almond / susu oat", indent=5)
    pdf.add_text("   Tidak merangsang rebound acid (beda dgn susu sapi)", indent=10)
    pdf.add_bold("5. Jus lidah buaya", indent=5)
    pdf.add_text("   10-30 ml, 2x sehari sebelum makan", indent=10)
    pdf.add_bold("6. Air jahe hangat", indent=5)
    pdf.add_text("   1 ruas jahe kecil iris + air hangat, anti mual", indent=10)
    pdf.add_bold("7. Teh chamomile", indent=5)
    pdf.add_text("   Anti-spasmodik, menenangkan lambung, aman malam hari", indent=10)
    pdf.add_bold("8. Air kelapa muda", indent=5)
    pdf.add_text("   Menetralkan asam secara alami", indent=10)
    pdf.add_space(10)

    pdf.add_heading("MINUMAN YANG DILARANG:")
    pdf.add_space(3)
    pdf.add_text("  X KOPI (hitam, latte, cappuccino, kopi sachet, dll)")
    pdf.add_text("    -> Kafein meningkatkan sekresi asam lambung", indent=15)
    pdf.add_text("  X TEH KENTAL (teh tarik, teh tubruk pekat)")
    pdf.add_text("    -> Tannin + kafein mengiritasi", indent=15)
    pdf.add_text("  X ALKOHOL (bir, wine, vodka, arak, tuak, anggur)")
    pdf.add_text("    -> Merusak mukosa langsung + meningkatkan asam", indent=15)
    pdf.add_text("  X MINUMAN BERSODA (Coca-Cola, Sprite, Fanta, Pepsi)")
    pdf.add_text("    -> Gas + asam karbonat mengiritasi luka", indent=15)
    pdf.add_text("  X JUS ASAM (jus jeruk, lemon, tomat, nanas)")
    pdf.add_text("    -> pH sangat rendah", indent=15)
    pdf.add_text("  X MINUMAN ENERGI (Kratingdaeng, Extra Joss, M-150)")
    pdf.add_text("    -> Kafein tinggi + asam sitrat", indent=15)
    pdf.add_text("  X SUSU SAPI MURNI")
    pdf.add_text("    -> Awalnya meredakan tapi REBOUND: asam lebih banyak", indent=15)
    pdf.add_text("  X MINUMAN SANGAT DINGIN / ES BERLEBIHAN")
    pdf.add_text("    -> Vasokonstriksi mukosa, memperlambat penyembuhan", indent=15)

    # ==================== F. KEGIATAN ====================
    pdf.new_page()
    pdf.add_title("F. KEGIATAN / AKTIVITAS FISIK", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("AKTIVITAS YANG MENDUKUNG PENYEMBUHAN:")
    pdf.add_space(3)
    pdf.add_bold("1. Olahraga Ringan-Sedang (30-45 menit/hari)", indent=5)
    pdf.add_text("   Contoh spesifik:")
    pdf.add_text("   - Jalan kaki pagi/sore keliling komplek (30 menit)")
    pdf.add_text("   - Bersepeda santai")
    pdf.add_text("   - Renang gaya bebas pelan")
    pdf.add_text("   - Yoga ringan (hindari pose terbalik/inversi)")
    pdf.add_text("   - Tai chi / senam lansia")
    pdf.add_text("   - Stretching pagi 15 menit")
    pdf.add_text("   Bukti: Mengurangi sekresi asam + meningkatkan imun")
    pdf.add_text("   Sumber: PubMed PMID 27282926", size=8)
    pdf.add_space(5)

    pdf.add_bold("2. Manajemen Stres (SANGAT PENTING - stres = 2.2x risiko!)", indent=5)
    pdf.add_text("   Contoh kegiatan stres-relief:")
    pdf.add_text("   - Meditasi mindfulness 15-20 menit/hari (pake app)")
    pdf.add_text("   - Deep breathing / napas perut 5 menit tiap 2 jam")
    pdf.add_text("   - Mendengarkan musik relaksasi / lo-fi")
    pdf.add_text("   - Journaling (tulis perasaan/pikiran)")
    pdf.add_text("   - Berkebun, memelihara tanaman")
    pdf.add_text("   - Ngobrol santai dengan teman/keluarga")
    pdf.add_text("   - Nonton film comedy ringan")
    pdf.add_text("   - Mandi air hangat 15-20 menit")
    pdf.add_text("   Sumber: PubMed PMID 25111233; 34691208", size=8)
    pdf.add_space(5)

    pdf.add_bold("3. Progressive Muscle Relaxation (PMR)", indent=5)
    pdf.add_text("   - Tegang-kan otot 5 detik lalu lepaskan, dari kaki ke kepala")
    pdf.add_text("   - Lakukan 10-15 menit sebelum tidur")
    pdf.add_text("   Bukti: Mengurangi paparan asam esofagus (PMID 8020690)")
    pdf.add_space(10)

    pdf.add_heading("AKTIVITAS YANG HARUS DIHINDARI:")
    pdf.add_space(3)
    pdf.add_text("  X Angkat besi / gym berat")
    pdf.add_text("  X HIIT / CrossFit / olahraga intensitas tinggi")
    pdf.add_text("  X Lari sprint / marathon")
    pdf.add_text("  X Sit-up/crunch berlebihan saat lambung sakit")
    pdf.add_text("  X Begadang / kerja shift malam")
    pdf.add_text("  X MEROKOK (melemahkan mukosa, perlambat sembuh)")
    pdf.add_text("  X Makan sambil stress/terburu-buru/kerja")
    pdf.add_text("  X Langsung tidur setelah makan (tunggu 2-3 jam!)")
    pdf.add_text("  X Minum obat NSAID: Ibuprofen, Aspirin, Piroxicam,")
    pdf.add_text("    Asam Mefenamat, Naproxen -> PENYEBAB UTAMA #2 tukak!")

    # ==================== G. POLA TIDUR ====================
    pdf.new_page()
    pdf.add_title("G. POLA TIDUR (Sangat Berpengaruh!)", 16)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("BUKTI ILMIAH:")
    pdf.add_text("- Insomnia meningkatkan risiko tukak 19% (PMC8487841)")
    pdf.add_text("- Tidur lama + berkualitas = risiko tukak TURUN (MedSci 2025)")
    pdf.add_text("- Tidur buruk = kekambuhan tukak meningkat (Nature 2019)")
    pdf.add_text("- Stres + kurang tidur = risiko 2.9x lipat (PMID 1558442)")
    pdf.add_space(8)

    pdf.add_heading("JADWAL TIDUR IDEAL:")
    pdf.add_bold("Durasi: 7-8 jam per malam (MINIMUM)", indent=5)
    pdf.add_text("Jam tidur: 21:30 - 22:00 WIB")
    pdf.add_text("Jam bangun: 05:00 - 06:00 WIB")
    pdf.add_space(8)

    pdf.add_heading("ATURAN TIDUR PENDERITA TUKAK:")
    pdf.add_text("1. JANGAN makan 2-3 jam sebelum tidur")
    pdf.add_text("   (Makan terakhir maksimal jam 19:00-19:30)")
    pdf.add_text("2. Tinggikan kepala tempat tidur 15-20 cm")
    pdf.add_text("   (Ganjal bantal tambahan atau kayu di kaki ranjang)")
    pdf.add_text("3. Tidur miring ke KIRI (mengurangi refluks asam)")
    pdf.add_text("4. Hindari kafein setelah jam 14:00 siang")
    pdf.add_text("5. Matikan HP/layar 30 menit sebelum tidur")
    pdf.add_text("6. Kamar gelap + sejuk (22-24 derajat C)")
    pdf.add_text("7. Jadwal konsisten setiap hari (termasuk weekend)")
    pdf.add_text("8. Boleh minum teh chamomile 30 menit sebelum tidur")
    pdf.add_space(8)

    pdf.add_heading("JIKA TERBANGUN KARENA NYERI MALAM:")
    pdf.add_text("- Minum antasida cair (Mylanta/Promag) langsung")
    pdf.add_text("- Minum air hangat sedikit-sedikit")
    pdf.add_text("- Duduk/semi-duduk, JANGAN langsung rebahan")
    pdf.add_text("- Makan 1-2 keping biskuit crackers")
    pdf.add_text("- Napas dalam perlahan 5-10 kali")
    pdf.add_text("- Jangan lihat HP (cahaya biru ganggu tidur)")

    # ==================== H. SAAT KUMAT ====================
    pdf.new_page()
    pdf.add_title("H. SAAT KUMAT: Hilangkan Nyeri", 16)
    pdf.add_title("   Agar Bisa Makan Dengan Tenang", 13)
    pdf.add_line()
    pdf.add_space(5)

    pdf.add_heading("LANGKAH DARURAT (Ikuti urutan ini):")
    pdf.add_space(5)

    pdf.add_bold("LANGKAH 1: Minum Antasida (efek 3-5 menit)")
    pdf.add_text("  - Mylanta cair 10-20 ml, ATAU")
    pdf.add_text("  - Promag tablet 1-2 (kunyah sampai halus), ATAU")
    pdf.add_text("  - Polysilane 1-2 sendok takar")
    pdf.add_text("  -> Langsung menetralkan asam yang menyerang luka")
    pdf.add_space(5)

    pdf.add_bold("LANGKAH 2: Minum Sucralfate (efek 15-30 menit)")
    pdf.add_text("  - Inpepsa/Ulsafate suspensi 10 ml (1 sachet), ATAU")
    pdf.add_text("  - Sucralfate tablet 1 gram")
    pdf.add_text("  -> Melapisi luka agar tidak perih saat makan nanti")
    pdf.add_text("  -> Minum 1 JAM sebelum rencana makan")
    pdf.add_space(5)

    pdf.add_bold("LANGKAH 3: Tunggu 15-30 menit")
    pdf.add_text("  - Duduk tegak/sedikit condong ke depan")
    pdf.add_text("  - Napas perut dalam: tarik 4dtk, tahan 4dtk, buang 6dtk")
    pdf.add_text("  - Kompres hangat di ulu hati jika perlu")
    pdf.add_text("  - Longgarkan celana/ikat pinggang")
    pdf.add_space(5)

    pdf.add_bold("LANGKAH 4: BARU Mulai Makan (pilih menu ini):")
    pdf.add_text("  Menu aman saat nyeri:")
    pdf.add_text("  * Bubur nasi hangat + telur rebus halus")
    pdf.add_text("  * Roti tawar + madu (selai tipis)")
    pdf.add_text("  * Pisang matang 2-3 buah")
    pdf.add_text("  * Oatmeal + pisang iris")
    pdf.add_text("  * Sup ayam bening hangat + kentang")
    pdf.add_text("  * Kentang rebus halus + sedikit garam")
    pdf.add_text("  * Biskuit crackers (Marie, Regal) + air hangat")
    pdf.add_space(3)
    pdf.add_text("  ATURAN MAKAN SAAT KUMAT:")
    pdf.add_text("  - Porsi KECIL (setengah dari biasa)")
    pdf.add_text("  - Kunyah PELAN 20-30x per suapan")
    pdf.add_text("  - Makan SERING 5-6x sehari (jgn biarkan kosong)")
    pdf.add_text("  - Suhu makanan HANGAT (bukan panas/dingin)")
    pdf.add_space(8)

    pdf.add_heading("YANG TIDAK BOLEH DILAKUKAN SAAT KUMAT:")
    pdf.add_text("  X Minum susu sapi (rebound acid!)")
    pdf.add_text("  X Minum Ibuprofen/Aspirin untuk hilangkan nyeri!")
    pdf.add_text("    (Gunakan PARACETAMOL jika butuh obat nyeri)")
    pdf.add_text("  X Makan pedas/asam/gorengan")
    pdf.add_text("  X Minum kopi/soda/alkohol")
    pdf.add_text("  X Langsung rebahan/tidur")
    pdf.add_text("  X Makan porsi besar sekaligus")
    pdf.add_space(8)

    pdf.add_heading("TANDA BAHAYA - HARUS KE IGD:")
    pdf.add_bold("!! Muntah darah (merah segar atau hitam seperti kopi)")
    pdf.add_bold("!! BAB hitam pekat seperti aspal (melena)")
    pdf.add_bold("!! Nyeri SANGAT hebat tidak hilang > 2 jam")
    pdf.add_bold("!! Perut kaku keras seperti papan")
    pdf.add_bold("!! Demam tinggi + nyeri perut hebat")
    pdf.add_bold("!! Pusing berat + lemas + pucat (tanda perdarahan)")

    # ==================== I. JADWAL HARIAN ====================
    pdf.new_page()
    pdf.add_title("I. JADWAL HARIAN IDEAL (Contoh)", 16)
    pdf.add_line()
    pdf.add_space(5)

    schedule = [
        ("05:30", "Bangun, minum air hangat + 1 sdm madu"),
        ("05:45", "Omeprazole 20mg (perut kosong)"),
        ("06:00", "Jus kubis segar 200 ml [gelas-1]"),
        ("06:15", "Jalan kaki / olahraga ringan 30 menit"),
        ("07:00", "SARAPAN: Oatmeal + pisang + madu"),
        ("09:00", "Snack: Yogurt plain + biskuit Regal"),
        ("09:30", "Jus kubis 200 ml [gelas-2]"),
        ("10:00", "Aktivitas / kerja (jaga stres rendah)"),
        ("12:00", "Jus kubis 200 ml [gelas-3]"),
        ("12:30", "MAKAN SIANG: Nasi + ikan kukus + bayam rebus"),
        ("      ", "  + sup wortel + pisang"),
        ("15:00", "Snack: Roti + alpukat + teh chamomile"),
        ("15:30", "Jus kubis 200 ml [gelas-4]"),
        ("16:00", "Kunyit 600 mg (2 kapsul)"),
        ("18:00", "Jus kubis 200 ml [gelas-5]"),
        ("18:30", "MAKAN MALAM: Bubur + telur + tahu kukus + pepaya"),
        ("19:00", "DGL 760 mg tablet kunyah"),
        ("19:30", "Aloe vera 15 ml"),
        ("20:00", "Relaksasi / meditasi 15 menit"),
        ("20:30", "Kunyit 600 mg (sebelum tidur)"),
        ("21:00", "Air madu hangat + teh chamomile"),
        ("21:30", "Matikan HP, persiapan tidur"),
        ("22:00", "TIDUR (miring kiri, target 7-8 jam)"),
    ]

    for time_str, activity in schedule:
        pdf.add_text(f"  {time_str}  |  {activity}")

    pdf.add_space(10)
    pdf.add_heading("PRINSIP POLA MAKAN:")
    pdf.add_text("- Makan 5-6x sehari (3 utama + 2-3 snack)")
    pdf.add_text("- Porsi kecil-sedang (JANGAN sampai kekenyangan)")
    pdf.add_text("- Kunyah 20-30x per suapan")
    pdf.add_text("- Makan dalam keadaan TENANG (jangan sambil kerja/HP)")
    pdf.add_text("- Jangan biarkan lambung kosong > 3-4 jam")
    pdf.add_text("- Jangan makan 2-3 jam sebelum tidur")

    # ==================== REFERENSI ====================
    pdf.new_page()
    pdf.add_title("REFERENSI JURNAL ILMIAH", 16)
    pdf.add_line()
    pdf.add_space(5)

    refs = [
        "1.  Peptic Ulcer Disease (2024). PubMed PMID 39466269",
        "2.  Peptic Ulcer Disease: A Review. JAMA 2024;332(19)",
        "3.  Evidence-based guidelines PUD 2020. J Gastroenterol 2021",
        "4.  Phase II trial turmeric on peptic ulcer. PMID 11485087",
        "5.  Adjunctive Therapy Curcumin for PU (RCT). UWA 2016",
        "6.  Aloe vera syrup for GERD (RCT). PMID 26742306",
        "7.  Manuka honey in GERD treatment. PMID 38268884",
        "8.  Manuka honey safety UMF20+. Cambridge J Nutrition 2010",
        "9.  H. pylori sensitivity to manuka honey. PMID 8308841",
        "10. Sucralfate protective mechanisms. PMID 2190304",
        "11. Antacid mechanism. NCBI Books NBK526049",
        "12. DGL double-blind trial gastric ulcer. BMJ Gut 1973;14(9)",
        "13. DGL 78% ulcer reduction. PubMed PMID 4584640",
        "14. Vitamin U cabbage juice - Cheney. PMID 18104715",
        "15. Vitamin U 100 patients peptic ulcer. PMC1521464",
        "16. Propolis anti-H.pylori mechanisms. PMID 40944192",
        "17. Probiotics adjuvant H.pylori eradication. PMID 39351739",
        "18. Physical activity & peptic ulcer. PMID 27282926",
        "19. Stress increases ulcer risk 2.2x. PMID 25111233",
        "20. Mindfulness for gastric patients. PMID 34691208",
        "21. Insomnia causes PUD (Mendelian). PMC8487841",
        "22. Sleep quality & PUD recurrence. Nature 2019",
        "23. Lifestyle & Peptic Ulcer Disease. PMID 29745325",
        "24. Long sleep reduces PUD incidence. MedSci 2025",
        "25. Herbal drugs review for PUD. PMID 36515023",
    ]

    for ref in refs:
        pdf.add_text(ref, size=9)

    pdf.add_space(20)
    pdf.add_line()
    pdf.add_bold("DISCLAIMER")
    pdf.add_text("Dokumen ini disusun dari jurnal ilmiah untuk tujuan EDUKATIF.")
    pdf.add_text("Obat herbal = PENDUKUNG, bukan pengganti terapi utama (PPI+AB).")
    pdf.add_text("Konsultasikan dengan dokter gastroenterologi Anda untuk")
    pdf.add_text("penanganan yang sesuai kondisi individual.")
    pdf.add_space(5)
    pdf.add_text("Content rephrased for compliance with licensing restrictions.", size=8)


def main():
    pdf = PDFWriter()
    build_content(pdf)
    pdf.save("/projects/sandbox/Panduan_Penyembuhan_Tukak_Lambung.pdf")


if __name__ == "__main__":
    main()
