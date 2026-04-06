"""Base App Follow Bot - GUI

Sade Tkinter, Canvas yok, doğrudan pack.
Durdurma: ESC tuşu

Çalıştır: python3 gui.py
"""

import tkinter as tk
import threading
import json
import os
import gc

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Base Follow Bot")
        self.geometry("480x700")
        self.minsize(440, 650)

        self.is_running = False
        self.stop_event = threading.Event()
        self.settings = self._load_settings()

        self._build_ui()
        self.bind("<Escape>", lambda e: self._stop_bot())
        self.after(500, self._check_connection)

    def _build_ui(self):
        pad = {"padx": 16, "pady": 4}

        # ── BASLIK ──
        tk.Label(self, text="Base Follow Bot", font=("Helvetica", 22, "bold")
                 ).pack(anchor="w", padx=16, pady=(12, 8))

        # ── DURUM ──
        sep = tk.Frame(self, height=1, bg="#888888")
        sep.pack(fill="x", padx=16, pady=4)

        tk.Label(self, text="DURUM", font=("Helvetica", 11, "bold"),
                 fg="gray").pack(anchor="w", padx=16, pady=(4, 2))

        f = tk.Frame(self)
        f.pack(fill="x", **pad)
        tk.Label(f, text="BlueStacks:", font=("Helvetica", 13)).pack(side="left")
        self.conn_label = tk.Label(f, text="Kontrol ediliyor...",
                                   font=("Helvetica", 13), fg="orange")
        self.conn_label.pack(side="left", padx=(8, 0))

        f = tk.Frame(self)
        f.pack(fill="x", **pad)
        tk.Label(f, text="Bot:", font=("Helvetica", 13)).pack(side="left")
        self.status_label = tk.Label(f, text="Hazir",
                                     font=("Helvetica", 13, "bold"), fg="gray")
        self.status_label.pack(side="left", padx=(8, 0))

        # Progress
        self.progress_frame = tk.Frame(self, height=14, bg="#e0e0e0")
        self.progress_frame.pack(fill="x", padx=16, pady=(6, 2))
        self.progress_frame.pack_propagate(False)
        self.progress_bar = tk.Frame(self.progress_frame, bg="#2563eb", width=0)
        self.progress_bar.pack(side="left", fill="y")

        self.progress_text = tk.Label(self, text="0 / 0", font=("Helvetica", 11), fg="gray")
        self.progress_text.pack(pady=(0, 4))

        # ── AYARLAR ──
        sep = tk.Frame(self, height=1, bg="#888888")
        sep.pack(fill="x", padx=16, pady=4)

        tk.Label(self, text="AYARLAR", font=("Helvetica", 11, "bold"),
                 fg="gray").pack(anchor="w", padx=16, pady=(4, 2))

        # Kota
        f = tk.Frame(self)
        f.pack(fill="x", **pad)
        tk.Label(f, text="Takip Kotasi:", font=("Helvetica", 13)).pack(side="left")
        self.quota_val_label = tk.Label(f, text=str(self.settings["quota"]),
                                        font=("Helvetica", 14, "bold"), width=4)
        self.quota_val_label.pack(side="right")
        self.quota_scale = tk.Scale(
            f, from_=5, to=200, orient="horizontal",
            highlightthickness=0, showvalue=False,
            sliderlength=20, command=self._on_quota
        )
        self.quota_scale.set(self.settings["quota"])
        self.quota_scale.pack(side="right", fill="x", expand=True, padx=8)

        # Entry ayarları
        fields = [
            ("Min Bekleme (sn):", "min_delay"),
            ("Max Bekleme (sn):", "max_delay"),
            ("Scroll Bekleme (sn):", "scroll_delay"),
        ]
        self._vars = {}
        for label, key in fields:
            f = tk.Frame(self)
            f.pack(fill="x", **pad)
            tk.Label(f, text=label, font=("Helvetica", 13)).pack(side="left")
            v = tk.StringVar(value=str(self.settings[key]))
            self._vars[key] = v
            tk.Entry(f, textvariable=v, width=6, justify="center",
                     font=("Helvetica", 13), relief="solid", bd=1
                     ).pack(side="right")

        # ── LOG ──
        sep = tk.Frame(self, height=1, bg="#888888")
        sep.pack(fill="x", padx=16, pady=4)

        hdr = tk.Frame(self)
        hdr.pack(fill="x", padx=16, pady=(4, 2))
        tk.Label(hdr, text="KAYIT DEFTERI", font=("Helvetica", 11, "bold"),
                 fg="gray").pack(side="left")
        tk.Button(hdr, text="Temizle", font=("Helvetica", 11),
                  relief="flat", command=self._clear_log).pack(side="right")

        self.log_box = tk.Text(
            self, height=8, font=("Menlo", 11), relief="solid", bd=1,
            wrap="word", state="disabled"
        )
        self.log_box.pack(fill="both", expand=True, padx=16, pady=4)

        # ── BUTONLAR ──
        bf = tk.Frame(self)
        bf.pack(fill="x", padx=16, pady=(6, 4))

        self.start_btn = tk.Button(
            bf, text="Baslat", font=("Helvetica", 14, "bold"),
            bg="#059669", fg="white", activebackground="#047857",
            activeforeground="white", relief="flat", pady=8,
            command=self._start_bot
        )
        self.start_btn.pack(side="left", fill="x", expand=True, padx=(0, 3))

        self.stop_btn = tk.Button(
            bf, text="Durdur", font=("Helvetica", 14, "bold"),
            bg="#dc2626", fg="white", activebackground="#b91c1c",
            activeforeground="white", relief="flat", pady=8,
            state="disabled", command=self._stop_bot
        )
        self.stop_btn.pack(side="left", fill="x", expand=True, padx=3)

        self.test_btn = tk.Button(
            bf, text="Test Et", font=("Helvetica", 14, "bold"),
            bg="#2563eb", fg="white", activebackground="#1d4ed8",
            activeforeground="white", relief="flat", pady=8,
            command=self._run_test
        )
        self.test_btn.pack(side="left", fill="x", expand=True, padx=(3, 0))

        # Footer
        tk.Label(self, text="Durdurmak icin ESC tusuna bas",
                 font=("Helvetica", 11), fg="gray").pack(pady=(2, 8))

    # ══════════════════
    # CALLBACKS
    # ══════════════════
    def _on_quota(self, val):
        self.quota_val_label.configure(text=str(int(float(val))))

    def _check_connection(self):
        def _check():
            from mac_utils import get_bluestacks_window
            win = get_bluestacks_window()
            if win:
                self.conn_label.configure(text=f"Bagli ({win[2]}x{win[3]})", fg="green")
            else:
                self.conn_label.configure(text="Baglanti yok", fg="red")
        threading.Thread(target=_check, daemon=True).start()

    def _log_append(self, msg):
        self.log_box.after(0, self._log_ui, msg)

    def _log_ui(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _clear_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def _set_progress(self, cur, total):
        self.progress_bar.after(0, self._progress_ui, cur, total)

    def _progress_ui(self, cur, total):
        pct = cur / total if total else 0
        parent_w = self.progress_frame.winfo_width()
        bar_w = max(1, int(parent_w * pct))
        self.progress_bar.configure(width=bar_w)
        self.progress_text.configure(text=f"{cur} / {total}")

    def _set_running(self, running):
        self.is_running = running
        if running:
            self.start_btn.configure(state="disabled")
            self.stop_btn.configure(state="normal")
            self.test_btn.configure(state="disabled")
            self.status_label.configure(text="Calisiyor...", fg="green")
        else:
            self.start_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")
            self.test_btn.configure(state="normal")
            self.status_label.configure(text="Hazir", fg="gray")
            self._check_connection()
            gc.collect()

    def _get_settings(self):
        try: q = int(float(self.quota_scale.get()))
        except: q = 50
        try: mn = float(self._vars["min_delay"].get())
        except: mn = 3.0
        try: mx = float(self._vars["max_delay"].get())
        except: mx = 8.0
        try: sc = float(self._vars["scroll_delay"].get())
        except: sc = 2.0
        return {"quota": q, "min_delay": mn, "max_delay": mx, "scroll_delay": sc}

    # ══════════════════
    # BOT
    # ══════════════════
    def _start_bot(self):
        self.stop_event.clear()
        self._set_running(True)
        self._save_settings()
        s = self._get_settings()
        self._set_progress(0, s["quota"])

        def _run():
            from bot import run_bot
            try:
                run_bot(
                    quota=s["quota"], min_delay=s["min_delay"],
                    max_delay=s["max_delay"], scroll_delay=s["scroll_delay"],
                    stop_event=self.stop_event,
                    log_cb=self._log_append, progress_cb=self._set_progress,
                )
            except Exception as e:
                self._log_append(f"[HATA] {e}")
            finally:
                self.after(0, self._set_running, False)
                gc.collect()

        threading.Thread(target=_run, daemon=True).start()

    def _stop_bot(self):
        if not self.is_running:
            return
        self.stop_event.set()
        self.status_label.configure(text="Durduruluyor...", fg="orange")
        self._log_append("[BILGI] Durdurma sinyali gonderildi (ESC)")

    def _run_test(self):
        self._set_running(True)
        self.status_label.configure(text="Test ediliyor...", fg="blue")

        def _test():
            from bot import test_mode
            try:
                count = test_mode(log_cb=self._log_append)
                self._log_append(f"Test tamamlandi: {count} buton bulundu.")
            except Exception as e:
                self._log_append(f"[HATA] {e}")
            finally:
                self.after(0, self._set_running, False)
                gc.collect()

        threading.Thread(target=_test, daemon=True).start()

    def _load_settings(self):
        d = {"quota": 50, "min_delay": 3.0, "max_delay": 8.0, "scroll_delay": 2.0}
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    d.update(json.load(f))
            except: pass
        return d

    def _save_settings(self):
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(self._get_settings(), f, indent=2)
        except: pass


if __name__ == "__main__":
    app = App()
    app.mainloop()
