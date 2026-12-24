import os
import customtkinter as ctk
from ciphers import des_cipher, aes_cipher

FONT = "Roboto"


class SymmetricTab(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.default_border = ("#CBD5E1", "#334155")
        self.error_border = "#EF4444"

        card = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=("#FFFFFF", "#0F172A"),
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        card.pack(fill="both", expand=True, pady=2)

        lbl_font = ctk.CTkFont(family=FONT, size=12, weight="bold")
        entry_font = ctk.CTkFont(family="Consolas", size=13)
        menu_font = ctk.CTkFont(family=FONT, size=12, weight="bold")
        btn_font = ctk.CTkFont(family=FONT, size=13, weight="bold")

        seg_style = dict(
            height=36,
            corner_radius=6,
            font=menu_font,
            bg_color="transparent",
            fg_color=("#E2E8F0", "#0F172A"),
            selected_color=("#FFFFFF", "#334155"),
            selected_hover_color=("#F8FAFC", "#475569"),
            unselected_color=("#E2E8F0", "#0F172A"),
            unselected_hover_color=("#CBD5E1", "#1E293B"),
            text_color=("#0F172A", "#F8FAFC"),
            dynamic_resizing=True,
        )

        # Thanh cấu hình kiểu web toolbar (toàn bộ dùng SegmentedButton)
        toolbar = ctk.CTkFrame(
            card,
            corner_radius=10,
            fg_color=("#F8FAFC", "#1E293B"),
            border_width=1,
            border_color=("#E2E8F0", "#334155"),
        )
        toolbar.pack(fill="x", padx=22, pady=(20, 14))

        top = ctk.CTkFrame(toolbar, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=12)

        # 1. Giải thuật (DES / AES - nổi bật xanh)
        alg_col = ctk.CTkFrame(top, fg_color="transparent")
        alg_col.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(alg_col, text="Giải thuật", font=lbl_font, text_color=("#475569", "#94A3B8")).pack(
            anchor="w", pady=(0, 4)
        )
        self.alg_seg = ctk.CTkSegmentedButton(
            alg_col,
            values=["DES", "AES"],
            height=36,
            width=120,
            corner_radius=6,
            font=menu_font,
            bg_color="transparent",
            fg_color=("#E2E8F0", "#0F172A"),
            selected_color="#2563EB",
            selected_hover_color="#1D4ED8",
            unselected_color=("#E2E8F0", "#0F172A"),
            unselected_hover_color=("#CBD5E1", "#334155"),
            text_color=("#0F172A", "#F8FAFC"),
            dynamic_resizing=True,
            command=self.on_alg_change,
        )
        self.alg_seg.set("AES")
        self.alg_seg.pack(anchor="w")

        # 2. Chế độ (ECB / CBC)
        mode_col = ctk.CTkFrame(top, fg_color="transparent")
        mode_col.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(mode_col, text="Chế độ", font=lbl_font, text_color=("#475569", "#94A3B8")).pack(
            anchor="w", pady=(0, 4)
        )
        self.mode_menu = ctk.CTkSegmentedButton(mode_col, values=["ECB", "CBC"], width=116, **seg_style)
        self.mode_menu.set("CBC")
        self.mode_menu.pack(anchor="w")

        # 3. Định dạng (Hex / Base64)
        fmt_col = ctk.CTkFrame(top, fg_color="transparent")
        fmt_col.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(fmt_col, text="Định dạng", font=lbl_font, text_color=("#475569", "#94A3B8")).pack(
            anchor="w", pady=(0, 4)
        )
        self.fmt_menu = ctk.CTkSegmentedButton(
            fmt_col, values=["Hex", "Base64"], width=132, command=self.on_fmt_change, **seg_style
        )
        self.fmt_menu.set("Hex")
        self.fmt_menu.pack(anchor="w")

        # 4a. Kiểu khoá cho DES (Hex / UTF-8)
        self.des_keytype_col = ctk.CTkFrame(top, fg_color="transparent")
        ctk.CTkLabel(self.des_keytype_col, text="Kiểu khoá", font=lbl_font, text_color=("#475569", "#94A3B8")).pack(
            anchor="w", pady=(0, 4)
        )
        self.des_keytype_menu = ctk.CTkSegmentedButton(
            self.des_keytype_col,
            values=["Hex", "UTF-8"],
            width=128,
            command=self.on_des_keytype_change,
            **seg_style,
        )
        self.des_keytype_menu.set("Hex")
        self.des_keytype_menu.pack(anchor="w")

        # 4b. Độ dài khoá cho AES (128 / 192 / 256 bits)
        self.bits_col = ctk.CTkFrame(top, fg_color="transparent")
        self.bits_col.pack(side="left")
        ctk.CTkLabel(self.bits_col, text="Độ dài khoá", font=lbl_font, text_color=("#475569", "#94A3B8")).pack(
            anchor="w", pady=(0, 4)
        )
        self.bits_menu = ctk.CTkSegmentedButton(
            self.bits_col,
            values=["128 bits", "192 bits", "256 bits"],
            width=216,
            command=self.on_bits_change,
            **seg_style,
        )
        self.bits_menu.set("128 bits")
        self.bits_menu.pack(anchor="w")

        # Hàng nhập khoá + nút Sinh khoá
        self.key_label = ctk.CTkLabel(
            card,
            text="Khoá bí mật Hex (0-9, A-F • 16 bytes / 32 ký tự hex)",
            font=lbl_font,
            text_color=("#334155", "#CBD5E1"),
        )
        self.key_label.pack(anchor="w", padx=22, pady=(0, 5))

        key_row = ctk.CTkFrame(card, fg_color="transparent")
        key_row.pack(fill="x", padx=22)
        key_row.grid_columnconfigure(0, weight=1)

        self.key_entry = ctk.CTkEntry(
            key_row,
            placeholder_text="00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
            height=40,
            corner_radius=8,
            font=entry_font,
            fg_color=("#F8FAFC", "#020617"),
            placeholder_text_color=("#94A3B8", "#475569"),
            border_color=self.default_border,
        )
        self.key_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.rand_btn = ctk.CTkButton(
            key_row,
            text="Sinh khoá",
            width=100,
            height=40,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
            fg_color=("#F1F5F9", "#1E293B"),
            hover_color=("#E2E8F0", "#334155"),
            text_color=("#0F172A", "#F8FAFC"),
            command=self.on_random_key,
        )
        self.rand_btn.grid(row=0, column=1)

        self.key_err = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(family=FONT, size=11), text_color="#EF4444", height=16
        )
        self.key_err.pack(anchor="w", padx=24, pady=(2, 8))

        # Văn bản vào
        self.input_label = ctk.CTkLabel(
            card,
            text="Văn bản vào (Plaintext để mã hoá / Hex để giải mã)",
            font=lbl_font,
            text_color=("#334155", "#CBD5E1"),
        )
        self.input_label.pack(anchor="w", padx=22, pady=(0, 5))
        self.input_text = ctk.CTkTextbox(
            card,
            height=115,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=13),
            fg_color=("#F8FAFC", "#020617"),
            border_width=1,
            border_color=self.default_border,
        )
        self.input_text.pack(fill="x", padx=22)

        self.input_err = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(family=FONT, size=11), text_color="#EF4444", height=16
        )
        self.input_err.pack(anchor="w", padx=24, pady=(2, 10))

        self.key_entry.bind("<KeyRelease>", lambda e: self._clear_field_error(self.key_entry, self.key_err))
        self.input_text.bind("<KeyRelease>", lambda e: self._clear_field_error(self.input_text, self.input_err))

        # Hàng nút đồng bộ (Primary / Secondary / Outline / Ghost)
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(anchor="w", padx=22, pady=(0, 14))

        ctk.CTkButton(
            btns,
            text="Mã hoá",
            width=112,
            height=38,
            corner_radius=8,
            font=btn_font,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            text_color="#FFFFFF",
            command=self.on_encrypt,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btns,
            text="Giải mã",
            width=112,
            height=38,
            corner_radius=8,
            font=btn_font,
            fg_color=("#F1F5F9", "#1E293B"),
            hover_color=("#E2E8F0", "#334155"),
            text_color=("#0F172A", "#F8FAFC"),
            command=self.on_decrypt,
        ).pack(side="left", padx=(0, 8))

        self.copy_btn = ctk.CTkButton(
            btns,
            text="Sao chép",
            width=102,
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=13, weight="normal"),
            fg_color=("#FFFFFF", "#0F172A"),
            hover_color=("#F8FAFC", "#1E293B"),
            text_color=("#334155", "#CBD5E1"),
            border_width=1,
            border_color=("#CBD5E1", "#334155"),
            command=self.on_copy,
        )
        self.copy_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btns,
            text="Xoá",
            width=76,
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=13, weight="normal"),
            fg_color="transparent",
            hover_color=("#FEE2E2", "#450A0A"),
            text_color=("#64748B", "#94A3B8"),
            border_width=0,
            command=self.on_clear,
        ).pack(side="left")

        ctk.CTkLabel(card, text="Kết quả", font=lbl_font, text_color=("#334155", "#CBD5E1")).pack(
            anchor="w", padx=22, pady=(0, 5)
        )
        self.output_text = ctk.CTkTextbox(
            card,
            height=115,
            corner_radius=8,
            font=entry_font,
            fg_color=("#F8FAFC", "#020617"),
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        self.output_text.pack(fill="x", padx=22, pady=(0, 20))

    def _get_selected_bits(self) -> int:
        return int(self.bits_menu.get().split()[0])

    def _clear_field_error(self, widget, label):
        label.configure(text="")
        widget.configure(border_color=self.default_border)

    def clear_errors(self):
        self.key_err.configure(text="")
        self.input_err.configure(text="")
        self.key_entry.configure(border_color=self.default_border)
        self.input_text.configure(border_color=self.default_border)

    def on_fmt_change(self, fmt):
        self.clear_errors()
        self.input_label.configure(text=f"Văn bản vào (Plaintext để mã hoá / {fmt} để giải mã)")

    def on_alg_change(self, alg):
        self.clear_errors()
        self.key_entry.delete(0, "end")
        if alg == "DES":
            self.bits_col.pack_forget()
            self.des_keytype_col.pack(side="left")
            self._update_des_key_label(self.des_keytype_menu.get())
        else:
            self.des_keytype_col.pack_forget()
            self.bits_col.pack(side="left")
            self.on_bits_change(self.bits_menu.get())

    def _update_des_key_label(self, key_type):
        if key_type == "Hex":
            self.key_label.configure(text="Khoá bí mật DES Hex (64 bits / 56 bits hiệu dụng • 16 ký tự hex)")
            self.key_entry.configure(placeholder_text="00 00 00 00 00 00 00 00")
        else:
            self.key_label.configure(text="Khoá bí mật DES UTF-8 (64 bits / 56 bits hiệu dụng • đúng 8 ký tự)")
            self.key_entry.configure(placeholder_text="Nhập khoá 8 ký tự (VD: 12345678)")

    def on_des_keytype_change(self, new_type):
        self.clear_errors()
        current = self.key_entry.get().strip()
        self._update_des_key_label(new_type)
        if not current:
            return
        try:
            if new_type == "Hex":
                hex_str = " ".join(f"{b:02X}" for b in current.encode("utf-8"))
                self.key_entry.delete(0, "end")
                self.key_entry.insert(0, hex_str)
            else:
                raw = bytes.fromhex(current.replace(" ", ""))
                self.key_entry.delete(0, "end")
                self.key_entry.insert(0, raw.decode("utf-8"))
        except Exception:
            pass

    def on_bits_change(self, choice):
        self.clear_errors()
        bits = int(choice.split()[0])
        num_bytes = bits // 8
        hex_len = num_bytes * 2
        self.key_label.configure(text=f"Khoá bí mật Hex (0-9, A-F • {num_bytes} bytes / {hex_len} ký tự hex)")
        self.key_entry.configure(placeholder_text=" ".join(["00"] * min(num_bytes, 16)) + (" ..." if num_bytes > 16 else ""))
        self.key_entry.delete(0, "end")

    def on_random_key(self):
        self.clear_errors()
        self.key_entry.delete(0, "end")
        if self.alg_seg.get() == "DES":
            if self.des_keytype_menu.get() == "Hex":
                self.key_entry.insert(0, " ".join(f"{b:02X}" for b in os.urandom(8)))
            else:
                self.key_entry.insert(0, "".join(chr(65 + (b % 26)) for b in os.urandom(8)))
        else:
            num_bytes = self._get_selected_bits() // 8
            self.key_entry.insert(0, " ".join(f"{b:02X}" for b in os.urandom(num_bytes)))

    def on_copy(self):
        val = self.output_text.get("1.0", "end").strip()
        if not val:
            self.input_err.configure(text="Chưa có kết quả để sao chép.")
            return
        self.clipboard_clear()
        self.clipboard_append(val)
        self.copy_btn.configure(
            text="Đã chép ✓",
            fg_color=("#ECFDF5", "#064E3B"),
            text_color=("#059669", "#6EE7B7"),
            border_color=("#6EE7B7", "#047857"),
        )
        self.after(
            1500,
            lambda: self.copy_btn.configure(
                text="Sao chép",
                fg_color=("#FFFFFF", "#0F172A"),
                text_color=("#334155", "#CBD5E1"),
                border_color=("#CBD5E1", "#334155"),
            ),
        )

    def on_clear(self):
        self.clear_errors()
        self.key_entry.delete(0, "end")
        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")

    def validate(self):
        self.clear_errors()
        alg = self.alg_seg.get()
        mode = self.mode_menu.get()
        fmt = self.fmt_menu.get()
        key = self.key_entry.get().strip()
        text = self.input_text.get("1.0", "end").strip()
        ok = True
        if not key:
            self.key_err.configure(text="Vui lòng nhập khoá bí mật.")
            self.key_entry.configure(border_color=self.error_border)
            ok = False
        if not text:
            self.input_err.configure(text="Vui lòng nhập văn bản cần xử lý.")
            self.input_text.configure(border_color=self.error_border)
            ok = False
        return ok, alg, mode, fmt, key, text

    def on_encrypt(self):
        ok, alg, mode, fmt, key, text = self.validate()
        if not ok:
            return
        try:
            if alg == "DES":
                res = des_cipher.encrypt(text, key, mode=mode, out_format=fmt, key_type=self.des_keytype_menu.get())
            else:
                res = aes_cipher.encrypt(text, key, self._get_selected_bits(), mode=mode, out_format=fmt)
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", res)
        except Exception as ex:
            self.key_err.configure(text=str(ex))
            self.key_entry.configure(border_color=self.error_border)

    def on_decrypt(self):
        ok, alg, mode, fmt, key, text = self.validate()
        if not ok:
            return
        try:
            if alg == "DES":
                res = des_cipher.decrypt(text, key, mode=mode, out_format=fmt, key_type=self.des_keytype_menu.get())
            else:
                res = aes_cipher.decrypt(text, key, self._get_selected_bits(), mode=mode, out_format=fmt)
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", res)
        except Exception as ex:
            self.input_err.configure(text=f"Lỗi giải mã: {ex}")
            self.input_text.configure(border_color=self.error_border)