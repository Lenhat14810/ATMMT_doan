import customtkinter as ctk
from ciphers import playfair

FONT = "Roboto"


class PlayfairTab(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.default_border = ("#CBD5E1", "#334155")
        self.error_border = "#EF4444"

        card_style = dict(
            corner_radius=12,
            fg_color=("#FFFFFF", "#0F172A"),
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        lbl_font = ctk.CTkFont(family=FONT, size=12, weight="bold")

        # Card trái: Form nhập/xuất
        left = ctk.CTkFrame(self, **card_style)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14), pady=2)
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text="Khoá (Key)", font=lbl_font, text_color=("#334155", "#CBD5E1")).pack(
            anchor="w", padx=22, pady=(20, 5)
        )
        self.key_entry = ctk.CTkEntry(
            left,
            placeholder_text="Ví dụ: PLAYFAIR",
            height=40,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=13),
            fg_color=("#F8FAFC", "#020617"),
            placeholder_text_color=("#94A3B8", "#475569"),
            border_color=self.default_border,
        )
        self.key_entry.pack(fill="x", padx=22)
        self.key_err = ctk.CTkLabel(
            left, text="", font=ctk.CTkFont(family=FONT, size=11), text_color="#EF4444", height=16
        )
        self.key_err.pack(anchor="w", padx=24, pady=(2, 8))

        ctk.CTkLabel(left, text="Văn bản vào", font=lbl_font, text_color=("#334155", "#CBD5E1")).pack(
            anchor="w", padx=22, pady=(0, 5)
        )
        self.input_text = ctk.CTkTextbox(
            left,
            height=120,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=13),
            fg_color=("#F8FAFC", "#020617"),
            border_width=1,
            border_color=self.default_border,
        )
        self.input_text.pack(fill="x", padx=22)
        self.input_err = ctk.CTkLabel(
            left, text="", font=ctk.CTkFont(family=FONT, size=11), text_color="#EF4444", height=16
        )
        self.input_err.pack(anchor="w", padx=24, pady=(2, 10))

        self.key_entry.bind("<KeyRelease>", self.on_key_change)
        self.input_text.bind("<KeyRelease>", lambda e: self._clear_field_error(self.input_text, self.input_err))

        # Hàng nút đồng bộ (Primary / Secondary / Outline / Ghost)
        btns = ctk.CTkFrame(left, fg_color="transparent")
        btns.pack(anchor="w", padx=22, pady=(0, 14))

        ctk.CTkButton(
            btns,
            text="Mã hoá",
            width=112,
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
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
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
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

        ctk.CTkLabel(left, text="Kết quả", font=lbl_font, text_color=("#334155", "#CBD5E1")).pack(
            anchor="w", padx=22, pady=(0, 5)
        )
        self.output_text = ctk.CTkTextbox(
            left,
            height=120,
            corner_radius=8,
            font=ctk.CTkFont(family="Consolas", size=13),
            fg_color=("#F8FAFC", "#020617"),
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        self.output_text.pack(fill="x", padx=22, pady=(0, 20))

        # Card phải: Ma trận khoá 5x5 tối giản (không khung xám, không số hàng/cột)
        right = ctk.CTkFrame(self, **card_style)
        right.grid(row=0, column=1, sticky="n", pady=2)

        header = ctk.CTkFrame(right, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=(20, 14))

        ctk.CTkLabel(
            header,
            text="Ma trận khoá 5×5",
            font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            text_color=("#0F172A", "#F8FAFC"),
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="I / J",
            width=44,
            height=22,
            corner_radius=11,
            fg_color=("#EFF6FF", "#1E293B"),
            text_color=("#2563EB", "#60A5FA"),
            font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
        ).pack(side="right")

        grid = ctk.CTkFrame(right, fg_color="transparent")
        grid.pack(padx=22, pady=(0, 16))

        cell_font = ctk.CTkFont(family="Consolas", size=16, weight="bold")

        self.matrix_cells = []
        for r in range(5):
            row_cells = []
            for c in range(5):
                tile = ctk.CTkFrame(
                    grid,
                    width=48,
                    height=48,
                    corner_radius=8,
                    fg_color=("#FFFFFF", "#0F172A"),
                    border_width=1,
                    border_color=("#E2E8F0", "#1E293B"),
                )
                tile.grid(row=r, column=c, padx=3, pady=3)
                tile.grid_propagate(False)

                lbl = ctk.CTkLabel(
                    tile,
                    text="–",
                    font=cell_font,
                    text_color=("#CBD5E1", "#334155"),
                    fg_color="transparent",
                )
                lbl.place(relx=0.5, rely=0.5, anchor="center")
                row_cells.append((tile, lbl))
            self.matrix_cells.append(row_cells)

        ctk.CTkLabel(
            right,
            text="Tự động cập nhật khi nhập khoá",
            font=ctk.CTkFont(family=FONT, size=11),
            text_color=("#64748B", "#94A3B8"),
        ).pack(pady=(0, 20))

    def _clear_field_error(self, widget, label):
        label.configure(text="")
        widget.configure(border_color=self.default_border)

    def clear_errors(self):
        self.key_err.configure(text="")
        self.input_err.configure(text="")
        self.key_entry.configure(border_color=self.default_border)
        self.input_text.configure(border_color=self.default_border)

    def on_key_change(self, event=None):
        self._clear_field_error(self.key_entry, self.key_err)
        key = self.key_entry.get().strip()
        if not key:
            for r in range(5):
                for c in range(5):
                    tile, lbl = self.matrix_cells[r][c]
                    tile.configure(
                        fg_color=("#FFFFFF", "#0F172A"),
                        border_color=("#E2E8F0", "#1E293B"),
                    )
                    lbl.configure(
                        text="–",
                        text_color=("#CBD5E1", "#334155"),
                    )
            return

        try:
            # Dùng hàm tạo ma trận có sẵn trong ciphers/playfair.py
            matrix = playfair.create_matrix(key)
            self.show_matrix(matrix)
        except AttributeError:
            # Phòng trường hợp hàm trong ciphers/playfair.py đặt tên khác (như generate_matrix)
            _, matrix = playfair.encrypt("A", key)
            self.show_matrix(matrix)
        except Exception:
            pass

    def show_matrix(self, matrix):
        for r in range(5):
            for c in range(5):
                tile, lbl = self.matrix_cells[r][c]
                tile.configure(
                    fg_color=("#EFF6FF", "#1E293B"),
                    border_color=("#BFDBFE", "#3B82F6"),
                )
                lbl.configure(
                    text=matrix[r][c],
                    text_color=("#1D4ED8", "#60A5FA"),
                )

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
        for r in range(5):
            for c in range(5):
                tile, lbl = self.matrix_cells[r][c]
                tile.configure(
                    fg_color=("#FFFFFF", "#0F172A"),
                    border_color=("#E2E8F0", "#1E293B"),
                )
                lbl.configure(
                    text="–",
                    text_color=("#CBD5E1", "#334155"),
                )

    def validate(self):
        self.clear_errors()
        key = self.key_entry.get().strip()
        text = self.input_text.get("1.0", "end").strip()
        ok = True
        if not key:
            self.key_err.configure(text="Vui lòng nhập khoá (Key).")
            self.key_entry.configure(border_color=self.error_border)
            ok = False
        if not text:
            self.input_err.configure(text="Vui lòng nhập văn bản cần xử lý.")
            self.input_text.configure(border_color=self.error_border)
            ok = False
        return ok, key, text

    def on_encrypt(self):
        ok, key, text = self.validate()
        if not ok:
            return
        try:
            res, matrix = playfair.encrypt(text, key)
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", res)
            self.show_matrix(matrix)
        except Exception as ex:
            self.input_err.configure(text=str(ex))
            self.input_text.configure(border_color=self.error_border)

    def on_decrypt(self):
        ok, key, text = self.validate()
        if not ok:
            return
        try:
            res, matrix = playfair.decrypt(text, key)
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", res)
            self.show_matrix(matrix)
        except Exception as ex:
            self.input_err.configure(text=str(ex))
            self.input_text.configure(border_color=self.error_border)