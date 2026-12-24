import os
import customtkinter as ctk
from PIL import Image
from ui.playfair_tab import PlayfairTab
from ui.rsa_tab import RSATab
from ui.symmetric_tab import SymmetricTab
from PIL import Image, ImageDraw, ImageFont

FONT = "Roboto"

# Semantic color tokens (Light, Dark)
COLORS = {
    "bg_app": ("#F8FAFC", "#020617"),
    "bg_sidebar": ("#FFFFFF", "#0B1120"),
    "bg_active": ("#EFF6FF", "#1E293B"),
    "bg_hover": ("#F1F5F9", "#1E293B"),
    "border": ("#E2E8F0", "#1E293B"),
    "text_primary": ("#0F172A", "#F8FAFC"),
    "text_secondary": ("#475569", "#CBD5E1"),
    "text_muted": ("#64748B", "#94A3B8"),  # Contrast >= 4.5:1 trên cả 2 nền
    "accent": ("#2563EB", "#60A5FA"),
    "accent_solid": "#2563EB",
    "toggle_off": "#CBD5E1",
    "toggle_on": "#2563EB",
    "sun": "#D97706",
    "moon": "#0F172A",
}


class ThemeToggle(ctk.CTkLabel):
    """Nút gạt Dark/Light mode vẽ bằng PIL (khử răng cưa mịn, không bao giờ tràn viền)."""

    def __init__(self, master, command=None, initial_dark=False):
        self.is_dark = initial_dark
        self.command = command
        self.w, self.h = 64, 34

        self.img_light = self._render(dark=False)
        self.img_dark = self._render(dark=True)

        super().__init__(
            master,
            text="",
            image=self.img_dark if self.is_dark else self.img_light,
            cursor="hand2",
        )
        self.bind("<Button-1>", self.toggle)

    def _render(self, dark: bool) -> ctk.CTkImage:
        scale = 4  # Render gấp 4 lần rồi thu nhỏ để nét mịn tuyệt đối
        W, H = self.w * scale, self.h * scale
        pad = 3 * scale
        r = H // 2

        bg_hex = "#2563EB" if dark else "#CBD5E1"
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        # Vỏ pill
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=bg_hex)

        # Nút tròn trắng
        knob_d = H - pad * 2
        kx = (W - pad - knob_d) if dark else pad
        ky = pad
        d.ellipse([kx, ky, kx + knob_d, ky + knob_d], fill="#FFFFFF")

        # Vẽ icon mặt trời / mặt trăng ngay chính giữa nút tròn
        cx = kx + knob_d // 2
        cy = ky + knob_d // 2

        if dark:
            # Mặt trăng lưỡi liềm (2 hình tròn lồng nhau)
            mr = int(knob_d * 0.28)
            d.ellipse([cx - mr, cy - mr, cx + mr, cy + mr], fill="#0F172A")
            d.ellipse(
                [cx - int(mr * 0.35), cy - int(mr * 1.15), cx + int(mr * 1.15), cy + int(mr * 0.65)],
                fill="#FFFFFF",
            )
        else:
            # Mặt trời (hình tròn + 8 tia)
            import math
            sr = int(knob_d * 0.16)
            sun_color = "#D97706"
            d.ellipse([cx - sr, cy - sr, cx + sr, cy + sr], fill=sun_color)
            r1, r2 = int(knob_d * 0.23), int(knob_d * 0.33)
            lw = max(2, int(scale * 1.8))
            for i in range(8):
                ang = i * math.pi / 4
                x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
                x2, y2 = cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)
                d.line([x1, y1, x2, y2], fill=sun_color, width=lw)

        img = img.resize((self.w, self.h), Image.Resampling.LANCZOS)
        return ctk.CTkImage(light_image=img, dark_image=img, size=(self.w, self.h))

    def toggle(self, event=None):
        self.is_dark = not self.is_dark
        self.configure(image=self.img_dark if self.is_dark else self.img_light)
        if self.command:
            self.command(self.is_dark)

class CryptoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("CryptoLab — Modern Cryptography Suite")
        self.geometry("1160x740")
        self.minsize(1000, 640)

        self.grid_columnconfigure(0, weight=0, minsize=256)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.build_main_area()

        self.show_page("playfair")

    def build_sidebar(self):
        sidebar_wrap = ctk.CTkFrame(self, width=256, corner_radius=0, fg_color=COLORS["bg_sidebar"])
        sidebar_wrap.grid(row=0, column=0, sticky="nsew")
        sidebar_wrap.grid_propagate(False)

        ctk.CTkFrame(sidebar_wrap, width=1, fg_color=COLORS["border"]).pack(side="right", fill="y")

        sidebar = ctk.CTkFrame(sidebar_wrap, fg_color="transparent")
        sidebar.pack(side="left", fill="both", expand=True)

        # Brand Header
        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(26, 26))

        logo_path = os.path.join(os.path.dirname(__file__), "logo.jpg")
        if os.path.exists(logo_path):
            pil_img = Image.open(logo_path)
            self.logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(40, 40))
            logo = ctk.CTkLabel(brand, image=self.logo_img, text="")
        else:
            logo = ctk.CTkLabel(
                brand,
                text="CL",
                width=40,
                height=40,
                corner_radius=10,
                fg_color=("#0F172A", COLORS["accent_solid"]),
                text_color="#FFFFFF",
                font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            )
        logo.pack(side="left", padx=(0, 12))

        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left")

        ctk.CTkLabel(
            brand_text,
            text="CryptoLab",
            font=ctk.CTkFont(family=FONT, size=18, weight="bold"),
            text_color=COLORS["text_primary"],
            height=22,
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_text,
            text="Security Workbench",
            font=ctk.CTkFont(family=FONT, size=12),
            text_color=COLORS["text_muted"],
            height=16,
        ).pack(anchor="w")

        self.nav_buttons = {}

        self._add_section_label(sidebar, "MÃ HOÁ CỔ ĐIỂN")
        self._add_nav_button(sidebar, "playfair", "Playfair Cipher")

        self._add_section_label(sidebar, "MÃ HOÁ HIỆN ĐẠI", top_pad=20)
        self._add_nav_button(sidebar, "symmetric", "DES & AES")
        self._add_nav_button(sidebar, "rsa", "RSA Asymmetric")

    def _add_section_label(self, parent, text, top_pad=8):
        ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", padx=24, pady=(top_pad, 8))

    def _add_nav_button(self, parent, key, label):
        btn = ctk.CTkButton(
            parent,
            text=f"  {label}",
            anchor="w",
            height=44,
            corner_radius=9,
            font=ctk.CTkFont(family=FONT, size=14, weight="normal"),
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_hover"],
            command=lambda k=key: self.show_page(k),
        )
        btn.pack(fill="x", padx=14, pady=4)
        self.nav_buttons[key] = btn

    def build_main_area(self):
        main_wrapper = ctk.CTkFrame(self, corner_radius=0, fg_color=COLORS["bg_app"])
        main_wrapper.grid(row=0, column=1, sticky="nsew")
        main_wrapper.grid_columnconfigure(0, weight=1)
        main_wrapper.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(main_wrapper, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=32, pady=(24, 16))
        header.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(family=FONT, size=22, weight="bold"),
            text_color=COLORS["text_primary"],
            fg_color="transparent",
        )
        self.page_title.grid(row=0, column=0, sticky="w")

        self.theme_toggle = ThemeToggle(header, command=self.toggle_theme, initial_dark=False)
        self.theme_toggle.grid(row=0, column=1, sticky="e")

        self.content = ctk.CTkFrame(main_wrapper, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew", padx=32, pady=(0, 26))
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.pages = {
            "playfair": PlayfairTab(self.content),
            "symmetric": SymmetricTab(self.content),
            "rsa": RSATab(self.content),
        }

        self.page_titles = {
            "playfair": "Playfair Cipher",
            "symmetric": "DES & AES",
            "rsa": "RSA Asymmetric",
        }

    def show_page(self, key):
        for page in self.pages.values():
            page.grid_forget()
        self.pages[key].grid(row=0, column=0, sticky="nsew")

        self.page_title.configure(text=self.page_titles[key])

        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(
                    fg_color=COLORS["bg_active"],
                    text_color=COLORS["accent"],
                    font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS["text_secondary"],
                    font=ctk.CTkFont(family=FONT, size=14, weight="normal"),
                )

    def toggle_theme(self, is_dark: bool):
        ctk.set_appearance_mode("dark" if is_dark else "light")


if __name__ == "__main__":
    app = CryptoApp()
    app.mainloop()