import customtkinter as ctk
from ciphers import rsa

FONT = "Roboto"


class RSATab(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.default_border = ("#CBD5E1", "#334155")
        self.error_border = "#EF4444"

        card = ctk.CTkScrollableFrame(
            self,
            corner_radius=12,
            fg_color=("#FFFFFF", "#0F172A"),
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        card.pack(fill="both", expand=True, pady=2)

        lbl_font = ctk.CTkFont(family=FONT, size=12, weight="bold")
        mono_font = ctk.CTkFont(family="Consolas", size=13)
        btn_font = ctk.CTkFont(family=FONT, size=13, weight="bold")

        # 1. Chọn chế độ khoá
        mode_box = ctk.CTkFrame(
            card,
            corner_radius=10,
            fg_color=("#F8FAFC", "#1E293B"),
            border_width=1,
            border_color=("#E2E8F0", "#334155"),
        )
        mode_box.pack(fill="x", padx=20, pady=(16, 12))

        self.key_mode_var = ctk.StringVar(value="full")
        ctk.CTkRadioButton(
            mode_box,
            text="Dùng đầy đủ p, q (tính N, φ(N), e, d)",
            variable=self.key_mode_var,
            value="full",
            font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
            command=self.on_key_mode_change,
        ).pack(side="left", padx=16, pady=12)

        ctk.CTkRadioButton(
            mode_box,
            text="Chỉ dùng Public Key (N, e)",
            variable=self.key_mode_var,
            value="public_only",
            font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
            command=self.on_key_mode_change,
        ).pack(side="left", padx=16, pady=12)

        # 2. Nhập p, q
        self.pq_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.pq_frame.pack(fill="x", padx=20, pady=(0, 8))
        self.pq_frame.grid_columnconfigure(1, weight=1)
        self.pq_frame.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(self.pq_frame, text="Prime p", font=lbl_font, text_color=("#334155", "#CBD5E1")).grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        self.p_entry = ctk.CTkEntry(
            self.pq_frame,
            placeholder_text="VD: 151",
            height=38,
            corner_radius=8,
            font=mono_font,
            fg_color=("#F8FAFC", "#020617"),
            placeholder_text_color=("#94A3B8", "#475569"),
            border_color=self.default_border,
        )
        self.p_entry.grid(row=0, column=1, sticky="ew", padx=(0, 14))

        ctk.CTkLabel(self.pq_frame, text="Prime q", font=lbl_font, text_color=("#334155", "#CBD5E1")).grid(
            row=0, column=2, sticky="w", padx=(0, 8)
        )
        self.q_entry = ctk.CTkEntry(
            self.pq_frame,
            placeholder_text="VD: 359",
            height=38,
            corner_radius=8,
            font=mono_font,
            fg_color=("#F8FAFC", "#020617"),
            placeholder_text_color=("#94A3B8", "#475569"),
            border_color=self.default_border,
        )
        self.q_entry.grid(row=0, column=3, sticky="ew", padx=(0, 14))

        ctk.CTkButton(
            self.pq_frame,
            text="Sinh p, q",
            width=110,
            height=38,
            corner_radius=8,
            font=btn_font,
            fg_color=("#F1F5F9", "#1E293B"),
            hover_color=("#E2E8F0", "#334155"),
            text_color=("#0F172A", "#F8FAFC"),
            command=self.on_random_keys,
        ).grid(row=0, column=4)

        # 3. Các tham số RSA
        params_box = ctk.CTkFrame(
            card,
            corner_radius=10,
            fg_color=("#F8FAFC", "#1E293B"),
            border_width=1,
            border_color=("#E2E8F0", "#334155"),
        )
        params_box.pack(fill="x", padx=20, pady=(4, 4))
        params_box.grid_columnconfigure(1, weight=1)

        entry_kw = dict(
            height=34,
            corner_radius=8,
            font=mono_font,
            fg_color=("#FFFFFF", "#0F172A"),
            border_color=self.default_border,
        )

        ctk.CTkLabel(params_box, text="RSA modulus N (public)", font=lbl_font, text_color=("#334155", "#CBD5E1")).grid(
            row=0, column=0, sticky="w", padx=14, pady=6
        )
        self.n_entry = ctk.CTkEntry(params_box, **entry_kw)
        self.n_entry.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=6)

        ctk.CTkLabel(params_box, text="φ(N) = (p-1)(q-1) (secret)", font=lbl_font, text_color=("#334155", "#CBD5E1")).grid(
            row=1, column=0, sticky="w", padx=14, pady=6
        )
        self.phi_entry = ctk.CTkEntry(params_box, **entry_kw)
        self.phi_entry.grid(row=1, column=1, sticky="ew", padx=(0, 14), pady=6)

        ctk.CTkLabel(params_box, text="Public key e", font=lbl_font, text_color=("#334155", "#CBD5E1")).grid(
            row=2, column=0, sticky="w", padx=14, pady=6
        )
        self.e_entry = ctk.CTkEntry(params_box, placeholder_text="2^16+1", **entry_kw)
        self.e_entry.insert(0, "2^16+1")
        self.e_entry.grid(row=2, column=1, sticky="ew", padx=(0, 14), pady=6)

        ctk.CTkLabel(params_box, text="Private key d (secret)", font=lbl_font, text_color=("#334155", "#CBD5E1")).grid(
            row=3, column=0, sticky="w", padx=14, pady=(6, 12)
        )
        self.d_entry = ctk.CTkEntry(params_box, **entry_kw)
        self.d_entry.grid(row=3, column=1, sticky="ew", padx=(0, 14), pady=(6, 12))

        self.calc_btn = ctk.CTkButton(
            params_box,
            text="Cập nhật tham số",
            width=150,
            height=38,
            corner_radius=8,
            font=btn_font,
            fg_color=("#FFFFFF", "#0F172A"),
            hover_color=("#F1F5F9", "#334155"),
            text_color=("#0F172A", "#F8FAFC"),
            border_width=1,
            border_color=("#CBD5E1", "#334155"),
            command=self.on_calc_keys,
        )
        self.calc_btn.grid(row=2, column=2, rowspan=2, padx=(0, 14))

        self.param_err = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(family=FONT, size=11), text_color="#EF4444", height=16
        )
        self.param_err.pack(anchor="w", padx=22, pady=(0, 6))

        # 4. Chế độ nhập text / numbers
        input_header = ctk.CTkFrame(card, fg_color="transparent")
        input_header.pack(fill="x", padx=20, pady=(0, 5))
        ctk.CTkLabel(input_header, text="Input as:", font=lbl_font, text_color=("#334155", "#CBD5E1")).pack(
            side="left", padx=(0, 12)
        )
        self.input_mode_var = ctk.StringVar(value="text")
        ctk.CTkRadioButton(
            input_header, text="text", variable=self.input_mode_var, value="text", font=ctk.CTkFont(family=FONT, size=12)
        ).pack(side="left", padx=(0, 14))
        ctk.CTkRadioButton(
            input_header, text="numbers", variable=self.input_mode_var, value="numbers", font=ctk.CTkFont(family=FONT, size=12)
        ).pack(side="left")

        self.input_text = ctk.CTkTextbox(
            card,
            height=90,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=13),
            fg_color=("#F8FAFC", "#020617"),
            border_width=1,
            border_color=self.default_border,
        )
        self.input_text.pack(fill="x", padx=20)

        self.input_err = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(family=FONT, size=11), text_color="#EF4444", height=16
        )
        self.input_err.pack(anchor="w", padx=22, pady=(2, 10))

        for w in (self.p_entry, self.q_entry, self.n_entry, self.e_entry, self.d_entry):
            w.bind("<KeyRelease>", lambda e, widget=w: self._clear_field_error(widget, self.param_err))
        self.input_text.bind("<KeyRelease>", lambda e: self._clear_field_error(self.input_text, self.input_err))

        # 5. Hàng nút đồng bộ (Primary / Secondary / Outline / Ghost)
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(anchor="w", padx=20, pady=(0, 14))

        ctk.CTkButton(
            btns,
            text="Mã hoá (e, N)",
            width=128,
            height=38,
            corner_radius=8,
            font=btn_font,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            text_color="#FFFFFF",
            command=self.on_encrypt,
        ).pack(side="left", padx=(0, 8))

        self.decrypt_btn = ctk.CTkButton(
            btns,
            text="Giải mã (d, N)",
            width=128,
            height=38,
            corner_radius=8,
            font=btn_font,
            fg_color=("#F1F5F9", "#1E293B"),
            hover_color=("#E2E8F0", "#334155"),
            text_color=("#0F172A", "#F8FAFC"),
            command=self.on_decrypt,
        )
        self.decrypt_btn.pack(side="left", padx=(0, 8))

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
            anchor="w", padx=20, pady=(0, 5)
        )
        self.output_text = ctk.CTkTextbox(
            card,
            height=95,
            corner_radius=8,
            font=mono_font,
            fg_color=("#F8FAFC", "#020617"),
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        self.output_text.pack(fill="x", padx=20, pady=(0, 16))

    def _clear_field_error(self, widget, label):
        label.configure(text="")
        widget.configure(border_color=self.default_border)

    def clear_errors(self):
        self.param_err.configure(text="")
        self.input_err.configure(text="")
        for w in (self.p_entry, self.q_entry, self.n_entry, self.e_entry, self.d_entry, self.input_text):
            w.configure(border_color=self.default_border)

    def on_key_mode_change(self):
        self.clear_errors()
        if self.key_mode_var.get() == "public_only":
            self.pq_frame.pack_forget()
            self.phi_entry.configure(state="disabled")
            self.d_entry.configure(state="disabled")
            self.calc_btn.configure(state="disabled")
            self.decrypt_btn.configure(state="disabled")
        else:
            self.pq_frame.pack(fill="x", padx=20, pady=(0, 8), before=self.param_err)
            self.phi_entry.configure(state="normal")
            self.d_entry.configure(state="normal")
            self.calc_btn.configure(state="normal")
            self.decrypt_btn.configure(state="normal")

    def _set_entry(self, entry, value):
        entry.configure(state="normal")
        entry.delete(0, "end")
        entry.insert(0, str(value))

    def on_calc_keys(self):
        self.clear_errors()
        p_str = self.p_entry.get().strip()
        q_str = self.q_entry.get().strip()
        e_str = self.e_entry.get().strip()

        if not p_str or not q_str:
            self.param_err.configure(text="Vui lòng nhập p và q (hoặc bấm 'Sinh p, q').")
            if not p_str:
                self.p_entry.configure(border_color=self.error_border)
            if not q_str:
                self.q_entry.configure(border_color=self.error_border)
            return
        try:
            e_val = rsa.parse_exponent(e_str) if e_str else None
            k = rsa.generate_keys(int(p_str), int(q_str), e_val)
            self._set_entry(self.n_entry, k["n"])
            self._set_entry(self.phi_entry, k["phi"])
            self._set_entry(self.e_entry, k["e"])
            self._set_entry(self.d_entry, k["d"])
        except Exception as ex:
            self.param_err.configure(text=str(ex))

    def on_random_keys(self):
        self.clear_errors()
        k = rsa.generate_keys()
        self._set_entry(self.p_entry, k["p"])
        self._set_entry(self.q_entry, k["q"])
        self._set_entry(self.n_entry, k["n"])
        self._set_entry(self.phi_entry, k["phi"])
        self._set_entry(self.e_entry, k["e"])
        self._set_entry(self.d_entry, k["d"])

    def on_encrypt(self):
        self.clear_errors()
        msg = self.input_text.get("1.0", "end").strip()
        if not msg:
            self.input_err.configure(text="Vui lòng nhập dữ liệu cần mã hoá.")
            self.input_text.configure(border_color=self.error_border)
            return
        try:
            n = int(self.n_entry.get().strip())
            e = rsa.parse_exponent(self.e_entry.get().strip())
            res = rsa.encrypt(msg, e, n, self.input_mode_var.get())
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", res)
        except Exception as ex:
            self.input_err.configure(text=f"Lỗi mã hoá: {ex}")

    def on_decrypt(self):
        self.clear_errors()
        ct = self.input_text.get("1.0", "end").strip()
        if not ct:
            self.input_err.configure(text="Vui lòng nhập bản mã cần giải mã.")
            self.input_text.configure(border_color=self.error_border)
            return
        try:
            n = int(self.n_entry.get().strip())
            d = int(self.d_entry.get().strip())
            res = rsa.decrypt(ct, d, n, self.input_mode_var.get())
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", res)
        except Exception as ex:
            self.input_err.configure(text=f"Lỗi giải mã: {ex}")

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
        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")