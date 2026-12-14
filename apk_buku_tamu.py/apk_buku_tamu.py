import csv
import sqlite3
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

DB_NAME = "buku_tamu.db"


class ApkBukuTamu:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Buku Tamu (SQLite)")
        self.root.geometry("1040x590")
        self.root.configure(bg="#f1f5f9")

        self.selected_id = None
        self.init_db()
        self.isi_data_awal()
        self.buat_tampilan()
        self.muat_data()

    def koneksi(self):
        return sqlite3.connect(DB_NAME)

    def init_db(self):
        with self.koneksi() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tamu (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tanggal TEXT NOT NULL,
                    nama_tamu TEXT NOT NULL,
                    instansi TEXT NOT NULL,
                    tujuan TEXT NOT NULL,
                    bertemu_dengan TEXT,
                    no_hp TEXT,
                    status_kunjungan TEXT NOT NULL
                )
            """)
            conn.commit()

    def isi_data_awal(self):
        with self.koneksi() as conn:
            jumlah = conn.execute("SELECT COUNT(*) FROM tamu").fetchone()[0]
            if jumlah == 0:
                hari_ini = datetime.now().strftime("%Y-%m-%d")
                contoh = [
                    (hari_ini, "Budi Santoso", "Dinas Kominfo", "Koordinasi Kegiatan", "Pak Andi", "081234560001", "Selesai"),
                    (hari_ini, "Dewi Lestari", "Universitas Negeri", "Pengumpulan Berkas", "Ibu Doris", "081234560002", "Sedang Berkunjung"),
                    (hari_ini, "Rizky Pratama", "CV Mitra Karya", "Penawaran Layanan", "Bagian Umum", "081234560003", "Selesai"),
                    (hari_ini, "Ayu Maharani", "Mandiri", "Konsultasi Administrasi", "Pak Erwin", "081234560004", "Terjadwal"),
                ]
                conn.executemany("""
                    INSERT INTO tamu (
                        tanggal, nama_tamu, instansi, tujuan, bertemu_dengan, no_hp, status_kunjungan
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, contoh)
                conn.commit()

    def buat_tampilan(self):
        header = tk.Frame(self.root, bg="#0f172a", pady=12)
        header.pack(fill="x")

        tk.Label(
            header,
            text="APLIKASI BUKU TAMU",
            font=("Segoe UI", 15, "bold"),
            bg="#0f172a",
            fg="white"
        ).pack()

        tk.Label(
            header,
            text="Database Lokal SQLite (buku_tamu.db)",
            font=("Segoe UI", 9),
            bg="#0f172a",
            fg="#94a3b8"
        ).pack()

        container = tk.Frame(self.root, bg="#f1f5f9", padx=14, pady=12)
        container.pack(fill="both", expand=True)

        # Panel Form Input (Kiri)
        form_card = tk.LabelFrame(
            container,
            text=" Form Data Tamu ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#1e293b",
            padx=14,
            pady=12
        )
        form_card.pack(side="left", fill="y", padx=(0, 12))

        tanggal_default = datetime.now().strftime("%Y-%m-%d")
        self.entry_tanggal = self._buat_input(form_card, "Tanggal Kunjungan *", default=tanggal_default)
        self.entry_nama = self._buat_input(form_card, "Nama Lengkap Tamu *")
        self.entry_instansi = self._buat_input(form_card, "Instansi / Asal *")
        self.entry_tujuan = self._buat_input(form_card, "Keperluan / Tujuan *")
        self.entry_bertemu = self._buat_input(form_card, "Bertemu Dengan")
        self.entry_hp = self._buat_input(form_card, "No. HP / WhatsApp")

        tk.Label(form_card, text="Status Kunjungan", bg="white", fg="#334155", anchor="w").pack(fill="x")
        self.combo_status = ttk.Combobox(
            form_card,
            values=["Sedang Berkunjung", "Selesai", "Terjadwal"],
            state="readonly",
            width=27
        )
        self.combo_status.set("Sedang Berkunjung")
        self.combo_status.pack(fill="x", pady=(2, 14))

        btn_grid = tk.Frame(form_card, bg="white")
        btn_grid.pack(fill="x")

        tk.Button(
            btn_grid, text="Simpan Tamu", bg="#16a34a", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.tambah_data
        ).grid(row=0, column=0, padx=3, pady=3, sticky="ew")

        tk.Button(
            btn_grid, text="Update Data", bg="#2563eb", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.update_data
        ).grid(row=0, column=1, padx=3, pady=3, sticky="ew")

        tk.Button(
            btn_grid, text="Hapus Data", bg="#dc2626", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.hapus_data
        ).grid(row=1, column=0, padx=3, pady=3, sticky="ew")

        tk.Button(
            btn_grid, text="Reset Form", bg="#64748b", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.bersihkan_form
        ).grid(row=1, column=1, padx=3, pady=3, sticky="ew")

        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        # Panel Kanan (Filter, Tabel, Ekspor)
        right_panel = tk.Frame(container, bg="#f1f5f9")
        right_panel.pack(side="right", fill="both", expand=True)

        top_bar = tk.Frame(right_panel, bg="white", padx=10, pady=8)
        top_bar.pack(fill="x", pady=(0, 8))

        tk.Label(top_bar, text="Cari:", bg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.entry_cari = tk.Entry(top_bar, width=26)
        self.entry_cari.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_cari.bind("<KeyRelease>", lambda e: self.muat_data())

        tk.Label(top_bar, text="Status:", bg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.filter_status = ttk.Combobox(
            top_bar,
            values=["Semua", "Sedang Berkunjung", "Selesai", "Terjadwal"],
            state="readonly",
            width=16
        )
        self.filter_status.set("Semua")
        self.filter_status.pack(side="left", padx=(0, 8))
        self.filter_status.bind("<<ComboboxSelected>>", lambda e: self.muat_data())

        tk.Button(
            top_bar, text="Ekspor CSV", bg="#0f766e", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=2,
            command=self.ekspor_csv
        ).pack(side="right")

        table_frame = tk.Frame(right_panel, bg="white")
        table_frame.pack(fill="both", expand=True)

        kolom = ("id", "tanggal", "nama", "instansi", "tujuan", "bertemu", "hp", "status")
        self.tabel = ttk.Treeview(table_frame, columns=kolom, show="headings")

        konfig_kolom = {
            "id": ("No", 40, "center"),
            "tanggal": ("Tanggal", 90, "center"),
            "nama": ("Nama Tamu", 145, "w"),
            "instansi": ("Instansi / Asal", 130, "w"),
            "tujuan": ("Keperluan", 145, "w"),
            "bertemu": ("Bertemu", 105, "w"),
            "hp": ("No. HP", 105, "w"),
            "status": ("Status", 125, "center"),
        }

        for col, (judul, lebar, rata) in konfig_kolom.items():
            self.tabel.heading(col, text=judul)
            self.tabel.column(col, width=lebar, anchor=rata)

        scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll_y.set)

        self.tabel.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.tabel.bind("<<TreeviewSelect>>", self.pilih_baris)

        self.label_total = tk.Label(
            right_panel,
            text="Total Data Tamu: 0",
            bg="#f1f5f9",
            fg="#334155",
            font=("Segoe UI", 9, "bold"),
            anchor="w"
        )
        self.label_total.pack(fill="x", pady=(6, 0))

    def _buat_input(self, parent, label_teks, default=""):
        tk.Label(parent, text=label_teks, bg="white", fg="#334155", anchor="w").pack(fill="x")
        entry = tk.Entry(parent, width=30)
        if default:
            entry.insert(0, default)
        entry.pack(fill="x", pady=(2, 8))
        return entry

    def muat_data(self):
        keyword = self.entry_cari.get().strip()
        status_pilih = self.filter_status.get()

        for item in self.tabel.get_children():
            self.tabel.delete(item)

        query = """
            SELECT id, tanggal, nama_tamu, instansi, tujuan, bertemu_dengan, no_hp, status_kunjungan
            FROM tamu
            WHERE 1=1
        """
        params = []

        if keyword:
            pola = f"%{keyword}%"
            query += " AND (tanggal LIKE ? OR nama_tamu LIKE ? OR instansi LIKE ? OR tujuan LIKE ? OR bertemu_dengan LIKE ?)"
            params.extend([pola, pola, pola, pola, pola])

        if status_pilih != "Semua":
            query += " AND status_kunjungan = ?"
            params.append(status_pilih)

        query += " ORDER BY id ASC"

        with self.koneksi() as conn:
            rows = conn.execute(query, params).fetchall()

        for r in rows:
            self.tabel.insert("", "end", values=r)

        self.label_total.config(text=f"Total Data Ditampilkan: {len(rows)} tamu")

    def tambah_data(self):
        tanggal = self.entry_tanggal.get().strip()
        nama = self.entry_nama.get().strip()
        instansi = self.entry_instansi.get().strip()
        tujuan = self.entry_tujuan.get().strip()
        bertemu = self.entry_bertemu.get().strip()
        hp = self.entry_hp.get().strip()
        status = self.combo_status.get().strip()

        if not tanggal or not nama or not instansi or not tujuan:
            messagebox.showwarning("Data Belum Lengkap", "Tanggal, Nama Tamu, Instansi, dan Keperluan wajib diisi.")
            return

        with self.koneksi() as conn:
            conn.execute("""
                INSERT INTO tamu (
                    tanggal, nama_tamu, instansi, tujuan, bertemu_dengan, no_hp, status_kunjungan
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (tanggal, nama, instansi, tujuan, bertemu, hp, status))
            conn.commit()

        messagebox.showinfo("Berhasil", f"Kunjungan '{nama}' berhasil dicatat ke SQLite.")
        self.bersihkan_form()
        self.muat_data()

    def pilih_baris(self, event):
        terpilih = self.tabel.selection()
        if not terpilih:
            return
        data = self.tabel.item(terpilih[0], "values")
        self.selected_id = data[0]

        self.entry_tanggal.delete(0, tk.END)
        self.entry_tanggal.insert(0, data[1])

        self.entry_nama.delete(0, tk.END)
        self.entry_nama.insert(0, data[2])

        self.entry_instansi.delete(0, tk.END)
        self.entry_instansi.insert(0, data[3])

        self.entry_tujuan.delete(0, tk.END)
        self.entry_tujuan.insert(0, data[4])

        self.entry_bertemu.delete(0, tk.END)
        self.entry_bertemu.insert(0, data[5])

        self.entry_hp.delete(0, tk.END)
        self.entry_hp.insert(0, data[6])

        self.combo_status.set(data[7])

    def update_data(self):
        if not self.selected_id:
            messagebox.showwarning("Pilih Data", "Klik salah satu baris pada tabel terlebih dahulu.")
            return

        tanggal = self.entry_tanggal.get().strip()
        nama = self.entry_nama.get().strip()
        instansi = self.entry_instansi.get().strip()
        tujuan = self.entry_tujuan.get().strip()
        bertemu = self.entry_bertemu.get().strip()
        hp = self.entry_hp.get().strip()
        status = self.combo_status.get().strip()

        if not tanggal or not nama or not instansi or not tujuan:
            messagebox.showwarning("Data Belum Lengkap", "Tanggal, Nama Tamu, Instansi, dan Keperluan wajib diisi.")
            return

        with self.koneksi() as conn:
            conn.execute("""
                UPDATE tamu
                SET tanggal = ?, nama_tamu = ?, instansi = ?, tujuan = ?,
                    bertemu_dengan = ?, no_hp = ?, status_kunjungan = ?
                WHERE id = ?
            """, (tanggal, nama, instansi, tujuan, bertemu, hp, status, self.selected_id))
            conn.commit()

        messagebox.showinfo("Berhasil", "Data tamu berhasil diperbarui.")
        self.bersihkan_form()
        self.muat_data()

    def hapus_data(self):
        if not self.selected_id:
            messagebox.showwarning("Pilih Data", "Klik salah satu baris pada tabel yang ingin dihapus.")
            return

        if messagebox.askyesno("Konfirmasi Hapus", "Yakin ingin menghapus data tamu ini?"):
            with self.koneksi() as conn:
                conn.execute("DELETE FROM tamu WHERE id = ?", (self.selected_id,))
                conn.commit()
            messagebox.showinfo("Terhapus", "Data tamu berhasil dihapus.")
            self.bersihkan_form()
            self.muat_data()

    def bersihkan_form(self):
        self.selected_id = None
        self.entry_tanggal.delete(0, tk.END)
        self.entry_tanggal.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_nama.delete(0, tk.END)
        self.entry_instansi.delete(0, tk.END)
        self.entry_tujuan.delete(0, tk.END)
        self.entry_bertemu.delete(0, tk.END)
        self.entry_hp.delete(0, tk.END)
        self.combo_status.set("Sedang Berkunjung")
        self.tabel.selection_remove(self.tabel.selection())

    def ekspor_csv(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv")],
            initialfile="laporan_buku_tamu.csv"
        )
        if not file_path:
            return

        with self.koneksi() as conn:
            rows = conn.execute("""
                SELECT id, tanggal, nama_tamu, instansi, tujuan, bertemu_dengan, no_hp, status_kunjungan
                FROM tamu
                ORDER BY id ASC
            """).fetchall()

        with open(file_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["No", "Tanggal", "Nama Tamu", "Instansi", "Keperluan", "Bertemu", "No. HP", "Status"])
            writer.writerows(rows)

        messagebox.showinfo("Ekspor Selesai", f"Data berhasil diekspor ke:\n{file_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ApkBukuTamu(root)
    root.mainloop()