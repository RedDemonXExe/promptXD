"""PromptXD v3.0 - AI Control Center and Windows Package Manager."""

from __future__ import annotations

import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path
from typing import Any
from urllib.parse import quote

import customtkinter as ctk
import psutil
import requests
from PIL import Image, ImageTk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

try:
    import matplotlib

    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
except ImportError:
    FigureCanvasTkAgg = None
    Figure = None


APP_NAME = "PromptXD"
APP_VERSION = "v3.0"
ACCENTS = {
    "Apple Blue": "#2563EB",
    "Emerald": "#059669",
    "Indigo": "#4F46E5",
    "Rose": "#E11D48",
}
LIGHT = {
    "canvas": "#F5F7FA",
    "card": "#FFFFFF",
    "sidebar": "#FFFFFF",
    "border": "#E2E8F0",
    "text": "#0F172A",
    "muted": "#64748B",
    "input": "#F8FAFC",
    "hover": "#EFF6FF",
}
DARK = {
    "canvas": "#0F172A",
    "card": "#1E293B",
    "sidebar": "#111827",
    "border": "#334155",
    "text": "#F8FAFC",
    "muted": "#CBD3E1",
    "input": "#334155",
    "hover": "#1E3A5F",
}
SPECIALISTS = [
    "🧭 PromptXD Guide AI",
    "⚡ Performance & FPS AI",
    "🛠️ System Repair AI",
    "🛡️ Security & Privacy AI",
    "⚙️ Hardware & Battery AI",
    "🌐 Network & Low-Ping AI",
]
NAV_ITEMS = [
    ("Dashboard", "📊  Dashboard"),
    ("App Manager", "📦  App Manager"),
    ("Optimizations", "🚀  Optimizations"),
    ("Smart CMD", "⌨️  Smart CMD"),
    ("AI Hub", "🧠  AI Hub"),
    ("Appearance", "🎨  Appearance"),
]
APP_STORE = [
    ("Google.Chrome", "Google Chrome", "Fast, modern web browser", "🌐"),
    ("Mozilla.Firefox", "Mozilla Firefox", "Private, open web browser", "🦊"),
    ("7zip.7zip", "7-Zip", "Fast file compression utility", "📦"),
    ("VideoLAN.VLC", "VLC Media Player", "Universal media player", "▶️"),
    ("Discord.Discord", "Discord", "Communicate with communities", "💬"),
    ("Valve.Steam", "Steam", "PC game library and launcher", "🎮"),
    ("Microsoft.VisualStudioCode", "Visual Studio Code", "Modern code editor", "⌨️"),
    ("Git.Git", "Git", "Distributed version control", "🔀"),
    ("OBSProject.OBSStudio", "OBS Studio", "Live streaming and recording", "🎥"),
    ("Notepad++.Notepad++", "Notepad++", "Fast source code editor", "📝"),
    ("Spotify.Spotify", "Spotify", "Music streaming", "🎵"),
    ("Bitwarden.Bitwarden", "Bitwarden", "Open-source password manager", "🔐"),
]
OPTIMIZATION_TWEAKS = [
    ("Ultimate Performance", "Enable the hidden maximum-performance power scheme.", "powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61", "High"),
    ("DISM + SFC Repair", "Repair the Windows component store and protected system files.", "DISM /Online /Cleanup-Image /RestoreHealth && sfc /scannow", "High"),
    ("Network & Winsock Reset", "Reset Winsock and flush stale DNS configuration.", "netsh winsock reset && ipconfig /flushdns", "Medium"),
    ("Disable Transparency", "Open Performance Options for compositing adjustments.", "SystemPropertiesPerformance.exe", "Low"),
    ("Deep Disk Cleanup", "Launch Windows Disk Cleanup for review and selection.", "cleanmgr", "Medium"),
    ("Restart Windows Explorer", "Refresh Explorer and recover leaked shell memory.", "taskkill /f /im explorer.exe && start explorer.exe", "Low"),
    ("Battery Health Report", "Generate a detailed battery report.", "powercfg /batteryreport", "Low"),
    ("Flush DNS", "Clear cached DNS resolver entries.", "ipconfig /flushdns", "Low"),
    ("Disable Hibernation", "Disable Windows hibernation and remove the hibernation file.", "powercfg -h off", "Medium"),
    ("Winget Update All", "Upgrade all packages managed by Winget.", "winget upgrade --all", "Medium"),
]


def resource_path(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / name


def windows_only() -> bool:
    return sys.platform == "win32"


class PromptXD(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")
        self.title(f"{APP_NAME} {APP_VERSION}")
        self.geometry("1440x920")
        self.minsize(1180, 780)
        self.accent = ACCENTS["Apple Blue"]
        self.mode = "Light"
        self.theme = LIGHT
        self.active_tab = "Dashboard"
        self.online_mode = ctk.BooleanVar(value=False)
        self.browser_process: subprocess.Popen[Any] | None = None
        self.browser_profile = Path(os.environ.get("TEMP", ".")) / "PromptXD_Browser"
        self.cpu_history: list[float] = []
        self.ram_history: list[float] = []
        self.storage_history: list[float] = []
        self.progress_values: dict[str, float] = {}
        self.command_running = False
        self.app_command_running = False
        self.suggested_command = ""
        self.specialist_filter = ""
        self.knowledge: list[dict[str, Any]] = []
        self.vectorizer: TfidfVectorizer | None = None
        self.matrix: Any = None
        self.cards: list[ctk.CTkFrame] = []
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.pages: dict[str, ctk.CTkFrame] = {}
        self.stream_token = 0
        self.stream_text = ""
        self.stream_cursor = False
        self.stream_generation = 0
        self._load_icon()
        self.configure(fg_color=self.theme["canvas"])
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self._load_ai()
        self._build_sidebar()
        self._build_header()
        self._build_pages()
        self._show_tab("Dashboard")
        self.after(100, self._refresh_telemetry)
        self.after(1000, self._schedule_telemetry)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_icon(self) -> None:
        logo = resource_path("promptxd_logo.png")
        ico = resource_path("promptxd.ico")
        try:
            if logo.exists():
                image = Image.open(logo)
                self.logo_image = ctk.CTkImage(light_image=image, dark_image=image, size=(42, 42))
                photo = ImageTk.PhotoImage(image)
                self.iconphoto(True, photo)
                self._title_icon = photo
            if windows_only() and ico.exists():
                self.iconbitmap(default=str(ico))
        except Exception:
            self.logo_image = None

    def _load_ai(self) -> None:
        try:
            path = resource_path("knowledge_base.json")
            self.knowledge = json.loads(path.read_text(encoding="utf-8"))
            corpus = [
                f"{item['specialist']} {item['question']} {item['answer']}"
                for item in self.knowledge
            ]
            self.vectorizer = TfidfVectorizer(
                stop_words="english", max_features=18000, sublinear_tf=True
            )
            self.matrix = self.vectorizer.fit_transform(corpus)
        except Exception:
            self.knowledge = []
            self.vectorizer = None
            self.matrix = None

    def _build_sidebar(self) -> None:
        side = ctk.CTkFrame(
            self,
            width=248,
            corner_radius=0,
            fg_color=self.theme["sidebar"],
            border_width=0,
        )
        side.grid(row=0, column=0, rowspan=2, sticky="ns")
        side.grid_propagate(False)
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(8, weight=1)
        brand = ctk.CTkFrame(side, fg_color="transparent")
        brand.grid(row=0, column=0, padx=18, pady=(22, 18), sticky="ew")
        if getattr(self, "logo_image", None):
            ctk.CTkLabel(brand, text="", image=self.logo_image).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(
            brand,
            text=f"{APP_NAME}\n{APP_VERSION}",
            text_color=self.theme["text"],
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w",
            justify="left",
        ).pack(side="left")
        for row, (name, label) in enumerate(NAV_ITEMS, start=1):
            button = ctk.CTkButton(
                side,
                text=label,
                height=48,
                corner_radius=12,
                anchor="w",
                fg_color=self.theme["card"],
                hover_color=self.theme["hover"],
                text_color=self.theme["text"],
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda n=name: self._show_tab(n),
            )
            button.grid(row=row, column=0, padx=14, pady=4, sticky="ew")
            self.nav_buttons[name] = button
        ctk.CTkLabel(
            side,
            text="Offline • Private • Safe",
            text_color=self.theme["muted"],
            font=ctk.CTkFont(size=10),
        ).grid(row=9, column=0, padx=18, pady=22)

    def _build_header(self) -> None:
        header = ctk.CTkFrame(
            self,
            height=74,
            corner_radius=0,
            fg_color=self.theme["sidebar"],
            border_width=1,
            border_color=self.theme["border"],
        )
        header.grid(row=0, column=1, sticky="new")
        header.grid_columnconfigure(3, weight=1)
        build = sys.getwindowsversion().build if windows_only() else 26100
        os_name = "Windows 11" if build >= 22000 else "Windows 10"
        ctk.CTkLabel(
            header,
            text=f"🪟 {os_name}",
            text_color=self.theme["text"],
            fg_color=self.theme["input"],
            corner_radius=14,
            height=36,
            font=ctk.CTkFont(size=11, weight="bold"),
        ).grid(row=0, column=0, padx=(22, 8), pady=18)
        self.health_pill = ctk.CTkLabel(
            header,
            text="✨ AI Health: --",
            text_color="#FFFFFF",
            fg_color=self.accent,
            corner_radius=14,
            height=36,
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.health_pill.grid(row=0, column=1, padx=8, pady=18)
        ctk.CTkSwitch(
            header,
            text="🌐 Live Online AI",
            variable=self.online_mode,
            onvalue=True,
            offvalue=False,
            progress_color=self.accent,
            fg_color=self.theme["border"],
            text_color=self.theme["text"],
            font=ctk.CTkFont(size=11, weight="bold"),
        ).grid(row=0, column=2, padx=10, pady=18)
        quick = ctk.CTkFrame(
            header,
            fg_color=self.theme["input"],
            corner_radius=14,
            border_width=1,
            border_color=self.theme["border"],
        )
        quick.grid(row=0, column=4, padx=(8, 22), pady=18, sticky="e")
        self.quick_search = ctk.CTkEntry(
            quick,
            width=330,
            height=36,
            border_width=0,
            fg_color=self.theme["input"],
            text_color=self.theme["text"],
            placeholder_text="✨ Ask any AI — unlimited length",
        )
        self.quick_search.pack(side="left", padx=(12, 4))
        self.quick_search.bind("<KeyRelease>", self._quick_search_changed)
        ctk.CTkButton(
            quick,
            text="Ask",
            width=58,
            height=34,
            corner_radius=11,
            fg_color=self.accent,
            hover_color=self.accent,
            command=lambda: self._quick_search_run(self.quick_search.get()),
        ).pack(side="left", padx=(4, 8))

    def _build_pages(self) -> None:
        container = ctk.CTkFrame(self, fg_color=self.theme["canvas"], corner_radius=0)
        container.grid(row=1, column=1, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)
        self.pages["Dashboard"] = self._dashboard(container)
        self.pages["App Manager"] = self._app_manager(container)
        self.pages["Optimizations"] = self._optimizations(container)
        self.pages["Smart CMD"] = self._smart_cmd(container)
        self.pages["AI Hub"] = self._ai_hub(container)
        self.pages["Appearance"] = self._appearance(container)

    def _page(self, parent: ctk.CTkFrame, title: str, subtitle: str) -> ctk.CTkFrame:
        page = ctk.CTkFrame(parent, fg_color=self.theme["canvas"], corner_radius=0)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            page,
            text=title,
            text_color=self.theme["text"],
            font=ctk.CTkFont(size=28, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=28, pady=(22, 1), sticky="w")
        ctk.CTkLabel(
            page,
            text=subtitle,
            text_color=self.theme["muted"],
            font=ctk.CTkFont(size=12),
            anchor="w",
        ).grid(row=1, column=0, padx=28, pady=(0, 16), sticky="w")
        return page

    def _card(self, parent: Any, **kwargs: Any) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            parent,
            fg_color=self.theme["card"],
            corner_radius=14,
            border_width=1,
            border_color=self.theme["border"],
            **kwargs,
        )
        self.cards.append(card)
        return card

    def _dashboard(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = self._page(parent, "Dashboard", "Live system telemetry and intelligent diagnostics")
        page.grid_rowconfigure(5, weight=1)
        metrics = ("CPU", "RAM", "Storage")
        for col, title in enumerate(metrics):
            card = self._card(page)
            card.grid(row=2, column=col, padx=(28 if col == 0 else 10, 10), pady=8, sticky="nsew")
            page.grid_columnconfigure(col, weight=1)
            ctk.CTkLabel(
                card,
                text=title,
                text_color=self.theme["muted"],
                font=ctk.CTkFont(size=12, weight="bold"),
            ).pack(anchor="w", padx=18, pady=(16, 8))
            value = ctk.CTkLabel(
                card,
                text="--",
                text_color=self.accent,
                font=ctk.CTkFont(size=26, weight="bold"),
            )
            value.pack(anchor="w", padx=18)
            bar = ctk.CTkProgressBar(card, height=9, progress_color=self.accent)
            bar.set(0)
            bar.pack(fill="x", padx=18, pady=(12, 16))
            setattr(self, f"{title.lower()}_value", value)
            setattr(self, f"{title.lower()}_bar", bar)
            self.progress_values[title.lower()] = 0.0
        graph_card = self._card(page)
        graph_card.grid(row=3, column=0, columnspan=3, padx=28, pady=10, sticky="nsew")
        graph_card.grid_rowconfigure(1, weight=1)
        graph_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            graph_card,
            text="60-second CPU / RAM telemetry",
            text_color=self.theme["text"],
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, padx=18, pady=(14, 4), sticky="w")
        self._build_graph(graph_card)
        actions = self._card(page)
        actions.grid(row=4, column=0, columnspan=3, padx=28, pady=(8, 18), sticky="ew")
        ctk.CTkButton(
            actions,
            text="✨ One-Click AI System Tune-Up",
            height=42,
            corner_radius=12,
            fg_color=self.accent,
            hover_color=self.accent,
            command=self._system_tune_up,
        ).pack(side="left", padx=18, pady=16)
        ctk.CTkButton(
            actions,
            text="🌐 Open in Browser (Chrome First)",
            height=42,
            corner_radius=12,
            fg_color=self.theme["input"],
            hover_color=self.theme["hover"],
            text_color=self.accent,
            command=self._open_isolated_browser,
        ).pack(side="left", padx=8, pady=16)
        ctk.CTkButton(
            actions,
            text="🧹 Free Browser RAM Now",
            height=42,
            corner_radius=12,
            fg_color=self.theme["input"],
            hover_color=self.theme["hover"],
            text_color=self.accent,
            command=self._cleanup_browser,
        ).pack(side="left", padx=8, pady=16)
        self.diagnostic_label = ctk.CTkLabel(
            actions,
            text="Collecting telemetry...",
            text_color=self.theme["muted"],
        )
        self.diagnostic_label.pack(side="right", padx=18)
        return page

    def _build_graph(self, parent: Any) -> None:
        if Figure is None:
            ctk.CTkLabel(parent, text="Matplotlib unavailable").grid(row=1, column=0)
            return
        figure = Figure(figsize=(9, 2.2), dpi=100, facecolor=self.theme["card"])
        figure.subplots_adjust(left=0.05, right=0.99, bottom=0.18, top=0.92)
        self.telemetry_axis = figure.add_subplot(111)
        self.telemetry_axis.set_facecolor(self.theme["card"])
        self.telemetry_axis.set_ylim(0, 100)
        self.telemetry_axis.grid(True, color=self.theme["border"], linewidth=0.6)
        self.telemetry_axis.tick_params(colors=self.theme["muted"], labelsize=8)
        self.telemetry_axis.set_ylabel("Utilization %", color=self.theme["muted"], fontsize=8)
        (self.cpu_line,) = self.telemetry_axis.plot([], [], color="#2563EB", label="CPU")
        (self.ram_line,) = self.telemetry_axis.plot([], [], color="#059669", label="RAM")
        self.telemetry_axis.legend(
            loc="upper right", facecolor=self.theme["card"], labelcolor=self.theme["text"], fontsize=8
        )
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().grid(row=1, column=0, padx=14, pady=(4, 14), sticky="nsew")
        self.telemetry_canvas = canvas

    def _app_manager(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = self._page(parent, "App Manager", "One-click Winget store and installed-app cleanup")
        page.grid_rowconfigure(3, weight=1)
        ctk.CTkLabel(
            page,
            text="One-Click Software Store",
            text_color=self.theme["text"],
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=2, column=0, padx=28, pady=(4, 8), sticky="w")
        store = ctk.CTkScrollableFrame(page, height=330, fg_color="transparent")
        store.grid(row=3, column=0, padx=28, pady=(0, 8), sticky="nsew")
        store.grid_columnconfigure((0, 1, 2, 3), weight=1)
        for index, (package_id, name, description, icon) in enumerate(APP_STORE):
            card = self._card(store)
            row, col = divmod(index, 4)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            ctk.CTkLabel(card, text=f"{icon}  {name}", text_color=self.theme["text"],
                         font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(fill="x", padx=14, pady=(14, 2))
            ctk.CTkLabel(card, text=description, text_color=self.theme["muted"], font=ctk.CTkFont(size=10),
                         anchor="w").pack(fill="x", padx=14)
            ctk.CTkLabel(card, text=package_id, text_color=self.theme["muted"], font=ctk.CTkFont(size=9),
                         anchor="w").pack(fill="x", padx=14, pady=(2, 8))
            ctk.CTkButton(card, text="Install", height=34, corner_radius=10, fg_color=self.accent,
                          hover_color=self.accent,
                          command=lambda p=package_id: self._winget_permission("install", p)).pack(
                              fill="x", padx=14, pady=(0, 14))
        bottom = self._card(page)
        bottom.grid(row=4, column=0, padx=28, pady=(8, 18), sticky="ew")
        bottom.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(bottom, text="🔍 Scan Installed Apps", height=38, corner_radius=10,
                      fg_color=self.theme["input"], hover_color=self.theme["hover"],
                      text_color=self.accent, command=self._scan_installed).grid(
                          row=0, column=0, padx=14, pady=14, sticky="w")
        self.app_search = ctk.CTkEntry(bottom, height=38, placeholder_text="Search installed apps...")
        self.app_search.grid(row=0, column=1, padx=14, pady=14, sticky="ew")
        self.app_search.bind("<KeyRelease>", lambda _e: self._filter_installed())
        self.app_progress = ctk.CTkProgressBar(bottom, height=8, progress_color=self.accent)
        self.app_progress.set(0)
        self.app_progress.grid(row=1, column=0, columnspan=2, padx=14, pady=(0, 8), sticky="ew")
        self.app_log = ctk.CTkTextbox(bottom, height=120, fg_color=self.theme["input"],
                                      text_color=self.theme["text"], font=ctk.CTkFont(family="Consolas", size=10))
        self.app_log.grid(row=2, column=0, columnspan=2, padx=14, pady=(0, 14), sticky="ew")
        self.app_log.insert("1.0", "Winget output will appear here.\n")
        self.app_log.configure(state="disabled")
        self.installed_rows: list[tuple[str, str]] = []
        self.installed_frame: ctk.CTkScrollableFrame | None = None
        return page

    def _optimizations(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = self._page(parent, "Real Windows Optimizations", "Ten genuine tweaks with explicit permission")
        page.grid_rowconfigure(2, weight=1)
        scroll = ctk.CTkScrollableFrame(page, fg_color="transparent")
        scroll.grid(row=2, column=0, sticky="nsew", padx=28, pady=(0, 18))
        scroll.grid_columnconfigure(0, weight=1)
        for row, (title, desc, command, impact) in enumerate(OPTIMIZATION_TWEAKS):
            card = self._card(scroll)
            card.grid(row=row, column=0, sticky="ew", pady=5)
            card.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(card, text=title, text_color=self.theme["text"],
                         font=ctk.CTkFont(size=13, weight="bold"), anchor="w").grid(
                             row=0, column=1, padx=16, pady=(12, 1), sticky="w")
            ctk.CTkLabel(card, text=desc, text_color=self.theme["muted"],
                         font=ctk.CTkFont(size=11), anchor="w").grid(
                             row=1, column=1, padx=16, pady=(1, 12), sticky="w")
            ctk.CTkLabel(card, text=impact, fg_color=self.theme["input"],
                         text_color=self.theme["muted"], corner_radius=10).grid(
                             row=0, column=2, rowspan=2, padx=10)
            ctk.CTkButton(card, text="Apply", width=90, height=40, corner_radius=10,
                          fg_color=self.accent, hover_color=self.accent,
                          command=lambda c=command: self._permission(c)).grid(
                              row=0, column=3, rowspan=2, padx=(8, 16), pady=12)
        return page

    def _smart_cmd(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = self._page(parent, "Smart CMD", "Live autofill, safe confirmation, and console output")
        page.grid_rowconfigure(5, weight=1)
        bar = self._card(page)
        bar.grid(row=2, column=0, padx=28, pady=8, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        self.command_entry = ctk.CTkEntry(
            bar, height=44, corner_radius=12, fg_color=self.theme["input"],
            border_width=1, border_color=self.theme["border"], text_color=self.theme["text"],
            placeholder_text="Example: ipconfig /flushdns",
        )
        self.command_entry.grid(row=0, column=0, padx=16, pady=14, sticky="ew")
        self.command_entry.bind("<KeyRelease>", lambda _e: self._update_suggestions())
        ctk.CTkButton(bar, text="Run Command ▶", height=44, corner_radius=12,
                      fg_color=self.accent, hover_color=self.accent,
                      command=self._run_entry).grid(row=0, column=1, padx=(8, 16), pady=14)
        suggestions = self._card(page)
        suggestions.grid(row=3, column=0, padx=28, pady=8, sticky="ew")
        self.suggestion_frame = ctk.CTkScrollableFrame(suggestions, height=110, fg_color="transparent")
        self.suggestion_frame.pack(fill="x", padx=10, pady=10)
        output = self._card(page)
        output.grid(row=5, column=0, padx=28, pady=(8, 18), sticky="nsew")
        output.grid_rowconfigure(1, weight=1)
        output.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(output, text="Console Output", text_color=self.theme["text"],
                     font=ctk.CTkFont(size=13, weight="bold")).grid(
                         row=0, column=0, padx=16, pady=(14, 8), sticky="w")
        self.console = ctk.CTkTextbox(output, corner_radius=12, fg_color=self.theme["input"],
                                      text_color=self.theme["text"], font=ctk.CTkFont(family="Consolas", size=11))
        self.console.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")
        self.console.insert("1.0", "PromptXD console ready.\n")
        self.console.configure(state="disabled")
        self._update_suggestions()
        return page

    def _ai_hub(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = self._page(parent, "AI Hub", "Six specialists, 10,000 offline vectors, and live online fallback")
        page.grid_rowconfigure(4, weight=1)
        specialist_frame = ctk.CTkFrame(page, fg_color="transparent")
        specialist_frame.grid(row=2, column=0, sticky="ew", padx=28)
        specialist_frame.grid_columnconfigure(tuple(range(6)), weight=1)
        for col, name in enumerate(SPECIALISTS):
            card = self._card(specialist_frame)
            card.grid(row=0, column=col, padx=4, pady=4, sticky="nsew")
            ctk.CTkButton(card, text=name, height=58, corner_radius=12,
                          fg_color=self.theme["input"], hover_color=self.theme["hover"],
                          text_color=self.theme["text"], font=ctk.CTkFont(size=10, weight="bold"),
                          command=lambda n=name: self._select_specialist(n)).pack(fill="x", padx=6, pady=6)
        body = ctk.CTkFrame(page, fg_color="transparent")
        body.grid(row=4, column=0, sticky="nsew", padx=28, pady=12)
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)
        self.question_list = ctk.CTkScrollableFrame(body, fg_color=self.theme["card"],
                                                    corner_radius=14, border_width=1,
                                                    border_color=self.theme["border"])
        self.question_list.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self.question_list.grid_columnconfigure(0, weight=1)
        answer_card = self._card(body)
        answer_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        answer_card.grid_rowconfigure(1, weight=1)
        answer_card.grid_columnconfigure(0, weight=1)
        self.answer_title = ctk.CTkLabel(answer_card, text="AI Answer", text_color=self.theme["text"],
                                         font=ctk.CTkFont(size=15, weight="bold"))
        self.answer_title.grid(row=0, column=0, padx=16, pady=(14, 4), sticky="w")
        self.answer_box = ctk.CTkTextbox(answer_card, fg_color=self.theme["input"],
                                         corner_radius=12, text_color=self.theme["text"],
                                         font=ctk.CTkFont(size=12), wrap="word")
        self.answer_box.grid(row=1, column=0, padx=16, pady=8, sticky="nsew")
        self.answer_box.configure(state="disabled")
        self.send_cmd_button = ctk.CTkButton(answer_card, text="Send Command to Smart CMD →",
                                             height=40, corner_radius=12, fg_color=self.accent,
                                             hover_color=self.accent, state="disabled",
                                             command=self._send_ai_command)
        self.send_cmd_button.grid(row=2, column=0, padx=16, pady=(4, 14), sticky="ew")
        self._render_questions()
        return page

    def _appearance(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = self._page(parent, "Appearance", "Personalize PromptXD with pro themes")
        accent_card = self._card(page)
        accent_card.grid(row=2, column=0, padx=28, pady=10, sticky="ew")
        ctk.CTkLabel(accent_card, text="Accent color", text_color=self.theme["text"],
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=18, pady=(18, 10))
        for name, color in ACCENTS.items():
            ctk.CTkButton(accent_card, text=name, height=38, corner_radius=12,
                          fg_color=color, hover_color=color,
                          command=lambda n=name: self._set_accent(n)).pack(fill="x", padx=18, pady=5)
        mode_card = self._card(page)
        mode_card.grid(row=3, column=0, padx=28, pady=10, sticky="ew")
        ctk.CTkLabel(mode_card, text="Appearance mode", text_color=self.theme["text"],
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=18, pady=(18, 10))
        ctk.CTkButton(mode_card, text="☀️  Clean White", height=38, corner_radius=12,
                      fg_color=self.accent, hover_color=self.accent,
                      command=lambda: self._set_mode("Light")).pack(fill="x", padx=18, pady=5)
        ctk.CTkButton(mode_card, text="🌙  Midnight", height=38, corner_radius=12,
                      fg_color=self.accent, hover_color=self.accent,
                      command=lambda: self._set_mode("Dark")).pack(fill="x", padx=18, pady=5)
        return page

    def _show_tab(self, name: str) -> None:
        self.active_tab = name
        for page in self.pages.values():
            page.grid_forget()
        self.pages[name].grid(row=0, column=0, sticky="nsew")
        for tab_name, button in self.nav_buttons.items():
            active = tab_name == name
            button.configure(
                fg_color=self.accent if active else self.theme["card"],
                text_color="#FFFFFF" if active else self.theme["text"],
            )

    def _schedule_telemetry(self) -> None:
        self._refresh_telemetry()
        self.after(1000, self._schedule_telemetry)

    def _refresh_telemetry(self) -> None:
        try:
            cpu = float(psutil.cpu_percent(interval=None))
            ram = float(psutil.virtual_memory().percent)
            storage_path = "C:\\\\" if windows_only() else "/"
            storage = float(psutil.disk_usage(storage_path).percent)
            self.cpu_history.append(cpu)
            self.ram_history.append(ram)
            self.storage_history.append(storage)
            self.cpu_history = self.cpu_history[-60:]
            self.ram_history = self.ram_history[-60:]
            self.storage_history = self.storage_history[-60:]
            for name, value in (("cpu", cpu), ("ram", ram), ("storage", storage)):
                getattr(self, f"{name}_value").configure(text=f"{value:.0f}%")
                self.progress_values[name] = max(0.0, min(1.0, value / 100))
                getattr(self, f"{name}_bar").set(self.progress_values[name])
            if hasattr(self, "telemetry_axis"):
                self.cpu_line.set_data(range(len(self.cpu_history)), self.cpu_history)
                self.ram_line.set_data(range(len(self.ram_history)), self.ram_history)
                self.telemetry_axis.set_xlim(max(0, len(self.cpu_history) - 60), max(60, len(self.cpu_history)))
                self.telemetry_canvas.draw_idle()
            health = max(0, min(100, round(100 - (cpu * 0.35 + ram * 0.35 + storage * 0.30))))
            self.health_pill.configure(text=f"✨ AI Health: {health}/100")
            self.diagnostic_label.configure(
                text=f"{psutil.cpu_count(logical=True)} logical CPUs • "
                     f"{psutil.virtual_memory().total / (1024 ** 3):.1f} GB RAM"
            )
        except Exception as exc:
            self.diagnostic_label.configure(text=f"Telemetry unavailable: {exc}")

    def _system_tune_up(self) -> None:
        commands = [
            "powercfg /setactive SCHEME_BALANCED",
            "ipconfig /flushdns",
            "taskkill /f /im explorer.exe && start explorer.exe",
        ]
        self._permission(" && ".join(commands))

    def _open_isolated_browser(self) -> None:
        chrome = shutil.which("chrome.exe") or shutil.which("google-chrome")
        edge = shutil.which("msedge.exe")
        browser = chrome or edge
        if not browser:
            for candidate in (
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            ):
                if Path(candidate).exists():
                    browser = candidate
                    break
        if not browser:
            webbrowser.open("https://duckduckgo.com")
            self.diagnostic_label.configure(text="Opened default browser (Chrome/Edge not found)")
            return
        self.browser_profile.mkdir(parents=True, exist_ok=True)
        try:
            self.browser_process = subprocess.Popen(
                [browser, "--user-data-dir=" + str(self.browser_profile), "--new-window", "https://duckduckgo.com"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            self.diagnostic_label.configure(text="Isolated browser started")
        except Exception as exc:
            self.diagnostic_label.configure(text=f"Browser launch failed: {exc}")

    def _cleanup_browser(self) -> None:
        if self.browser_process:
            try:
                self.browser_process.terminate()
                self.browser_process.wait(timeout=5)
            except Exception:
                try:
                    self.browser_process.kill()
                except Exception:
                    pass
            self.browser_process = None
        if windows_only():
            subprocess.run(
                ["taskkill", "/f", "/t", "/fi", f'WINDOWTITLE eq PromptXD_Browser*'],
                capture_output=True,
                timeout=10,
            )
        try:
            shutil.rmtree(self.browser_profile, ignore_errors=True)
        except Exception:
            pass
        self.diagnostic_label.configure(text="Browser RAM and temporary profile cleaned")

    def _winget_permission(self, action: str, package_id: str) -> None:
        command = f"winget {action} --id {package_id} --exact --accept-source-agreements --accept-package-agreements"
        self._permission(command, f"Grant Permission & Continue", f"Winget {action.title()} Request")

    def _permission(self, command: str, confirm_text: str = "Allow & Run",
                    title: str = "Safety Permission") -> None:
        popup = ctk.CTkToplevel(self)
        popup.title(title)
        popup.geometry("620x390")
        popup.transient(self)
        popup.grab_set()
        popup.configure(fg_color=self.theme["canvas"])
        ctk.CTkLabel(popup, text=title, text_color=self.theme["text"],
                     font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=24, pady=(24, 10))
        ctk.CTkLabel(
            popup,
            text="Review the exact action below. Windows may show a UAC prompt for elevated operations.",
            text_color=self.theme["muted"],
            wraplength=560,
        ).pack(anchor="w", padx=24)
        box = ctk.CTkTextbox(popup, height=90, fg_color=self.theme["input"],
                             text_color=self.theme["text"], font=ctk.CTkFont(family="Consolas", size=11))
        box.pack(fill="x", padx=24, pady=12)
        box.insert("1.0", command)
        box.configure(state="disabled")
        ctk.CTkLabel(
            popup,
            text="Only continue if you understand the command and trust the package or system action.",
            text_color=self.theme["muted"],
            wraplength=560,
        ).pack(anchor="w", padx=24, pady=(2, 10))
        row = ctk.CTkFrame(popup, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=(10, 24))
        ctk.CTkButton(row, text=confirm_text, fg_color=self.accent, hover_color=self.accent,
                      command=lambda: (popup.destroy(), self._execute(command))).pack(
                          side="left", expand=True, padx=5)
        ctk.CTkButton(row, text="Run as Admin 🛡️", fg_color=self.accent, hover_color=self.accent,
                      command=lambda: (popup.destroy(), self._execute_admin(command))).pack(
                          side="left", expand=True, padx=5)
        ctk.CTkButton(row, text="Cancel", fg_color=self.theme["card"],
                      text_color=self.theme["text"], command=popup.destroy).pack(
                          side="left", expand=True, padx=5)

    def _execute(self, command: str) -> None:
        if command.startswith("winget "):
            self._run_app_command(command)
        elif self.command_running:
            self._append_console("A command is already running.\n")
        else:
            self.command_running = True
            self._append_console(f"$ {command}\n")
            threading.Thread(target=self._command_worker, args=(command,), daemon=True).start()

    def _execute_admin(self, command: str) -> None:
        if not windows_only():
            self._append_console("Administrator elevation is available only on Windows.\n")
            return
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f'/k "{command}"', None, 1)
            self._append_console(f"Requested administrator execution: {command}\n")
        except Exception as exc:
            self._append_console(f"Administrator launch failed: {exc}\n")

    def _command_worker(self, command: str) -> None:
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=300,
                encoding="utf-8", errors="replace",
            )
            output = (result.stdout or "") + (result.stderr or "")
            if not output:
                output = f"Command finished with exit code {result.returncode}."
            self.after(0, lambda: self._append_console(output + "\n"))
        except subprocess.TimeoutExpired:
            self.after(0, lambda: self._append_console("Command timed out after 300 seconds.\n"))
        except Exception as exc:
            self.after(0, lambda: self._append_console(f"Command failed: {exc}\n"))
        finally:
            self.command_running = False

    def _append_console(self, text: str) -> None:
        self.console.configure(state="normal")
        self.console.insert("end", text)
        self.console.see("end")
        self.console.configure(state="disabled")

    def _update_suggestions(self) -> None:
        query = self.command_entry.get().strip().lower()
        commands = [
            ("ipconfig /flushdns", "Flush DNS"),
            ("ipconfig /all", "Network details"),
            ("ping -n 20 1.1.1.1", "Ping test"),
            ("tasklist", "Process audit"),
            ("systeminfo", "Full diagnostics"),
            ("sfc /scannow", "System repair"),
            ("DISM /Online /Cleanup-Image /RestoreHealth", "Repair Windows image"),
            ("winget upgrade --all", "Update apps"),
            ("powercfg /batteryreport", "Battery report"),
            ("netsh wlan show profiles", "Saved Wi-Fi profiles"),
        ]
        matches = [item for item in commands if not query or query in item[0].lower()][:8]
        for child in self.suggestion_frame.winfo_children():
            child.destroy()
        for row, (command, title) in enumerate(matches):
            ctk.CTkButton(self.suggestion_frame, text=f"{command}  —  {title}",
                          height=34, corner_radius=9, anchor="w", fg_color=self.theme["input"],
                          hover_color=self.theme["hover"], text_color=self.theme["text"],
                          command=lambda c=command: self._fill_command(c)).grid(
                              row=row, column=0, sticky="ew", padx=5, pady=2)

    def _fill_command(self, command: str) -> None:
        self.command_entry.delete(0, "end")
        self.command_entry.insert(0, command)

    def _run_entry(self) -> None:
        command = self.command_entry.get().strip()
        if command:
            self._permission(command)

    def _scan_installed(self) -> None:
        if not windows_only():
            self._append_app_log("Winget is available only on Windows.\n")
            return
        self._append_app_log("Scanning installed applications...\n")
        threading.Thread(target=self._scan_installed_worker, daemon=True).start()

    def _scan_installed_worker(self) -> None:
        try:
            result = subprocess.run(
                ["winget", "list"], capture_output=True, text=True, timeout=120,
                encoding="utf-8", errors="replace",
            )
            rows: list[tuple[str, str]] = []
            for line in (result.stdout or "").splitlines():
                parts = [part.strip() for part in re.split(r"\s{2,}", line.strip())]
                if len(parts) >= 2 and "----" not in line:
                    name, package_id = parts[0], parts[1]
                    if package_id not in ("Id", "Version") and name not in ("Name", ""):
                        rows.append((name, package_id))
            self.installed_rows = rows
            self.after(0, self._render_installed)
        except Exception as exc:
            self.after(0, lambda: self._append_app_log(f"Scan failed: {exc}\n"))

    def _render_installed(self) -> None:
        if self.installed_frame:
            self.installed_frame.destroy()
        self.installed_frame = ctk.CTkScrollableFrame(
            self.pages["App Manager"], height=190, fg_color="transparent"
        )
        self.installed_frame.grid(row=5, column=0, padx=28, pady=(0, 18), sticky="nsew")
        self.installed_frame.grid_columnconfigure(0, weight=1)
        self._filter_installed()
        self._append_app_log(f"Found {len(self.installed_rows)} installed entries.\n")

    def _filter_installed(self) -> None:
        if not self.installed_frame:
            return
        query = self.app_search.get().strip().lower()
        for child in self.installed_frame.winfo_children():
            child.destroy()
        shown = 0
        for name, package_id in self.installed_rows:
            if query and query not in name.lower() and query not in package_id.lower():
                continue
            row = ctk.CTkFrame(self.installed_frame, fg_color=self.theme["card"],
                               corner_radius=10, border_width=1, border_color=self.theme["border"])
            row.grid(row=shown, column=0, sticky="ew", pady=3)
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(row, text=f"{name}  •  {package_id}", text_color=self.theme["text"],
                         anchor="w").grid(row=0, column=0, padx=12, pady=8, sticky="w")
            ctk.CTkButton(row, text="Uninstall", width=100, height=32, corner_radius=9,
                          fg_color="#DC2626", hover_color="#B91C1C",
                          command=lambda p=package_id: self._winget_permission("uninstall", p)).grid(
                              row=0, column=1, padx=12, pady=8)
            shown += 1
            if shown >= 100:
                break

    def _run_app_command(self, command: str) -> None:
        if self.app_command_running:
            self._append_app_log("Another package operation is already running.\n")
            return
        self.app_command_running = True
        self.app_progress.set(0.05)
        self._append_app_log(f"$ {command}\n")
        threading.Thread(target=self._app_worker, args=(command,), daemon=True).start()

    def _app_worker(self, command: str) -> None:
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=600,
                encoding="utf-8", errors="replace",
            )
            output = (result.stdout or "") + (result.stderr or "")
            self.after(0, lambda: self._append_app_log(output + "\n"))
            self.after(0, lambda: self.app_progress.set(1.0))
        except subprocess.TimeoutExpired:
            self.after(0, lambda: self._append_app_log("Winget operation timed out.\n"))
        except Exception as exc:
            self.after(0, lambda: self._append_app_log(f"Winget operation failed: {exc}\n"))
        finally:
            self.app_command_running = False

    def _append_app_log(self, text: str) -> None:
        self.app_log.configure(state="normal")
        self.app_log.insert("end", text)
        self.app_log.see("end")
        self.app_log.configure(state="disabled")

    def _quick_search_changed(self, _event: Any = None) -> None:
        query = self.quick_search.get().strip()
        if len(query) >= 4:
            self.after(450, lambda q=query: self._quick_search_run(q))

    def _quick_search_run(self, query: str) -> None:
        query = query.strip()
        if not query or query != self.quick_search.get().strip():
            return
        self._show_tab("AI Hub")
        self.specialist_filter = ""
        self._render_questions()
        match = self._match_ai(query)
        if match and self.online_mode.get():
            self._ask_online(query)
        elif match and float(match.get("score", 0.0)) >= 0.25:
            self._ask(match)
        else:
            self._ask_online(query)

    def _match_ai(self, query: str) -> dict[str, Any] | None:
        if not self.knowledge or self.vectorizer is None or self.matrix is None:
            return None
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        index = int(scores.argmax())
        match = dict(self.knowledge[index])
        match["score"] = float(scores[index])
        return match

    def _select_specialist(self, name: str) -> None:
        self.specialist_filter = "" if self.specialist_filter == name else name
        self._render_questions()

    def _render_questions(self) -> None:
        for child in self.question_list.winfo_children():
            child.destroy()
        matches = [
            item for item in self.knowledge
            if not self.specialist_filter or item["specialist"] == self.specialist_filter
        ][:60]
        for row, item in enumerate(matches):
            ctk.CTkButton(
                self.question_list,
                text=item["question"],
                height=38,
                corner_radius=9,
                anchor="w",
                fg_color=self.theme["input"],
                hover_color=self.theme["hover"],
                text_color=self.theme["text"],
                command=lambda i=item: self._ask(i),
            ).grid(row=row, column=0, sticky="ew", padx=6, pady=3)

    def _ask(self, item: dict[str, Any]) -> None:
        self.answer_title.configure(text=item["specialist"])
        self.suggested_command = item.get("cmd", "")
        self.send_cmd_button.configure(state="normal" if self.suggested_command else "disabled")
        answer = item.get("answer", "")
        command = item.get("cmd", "")
        if command:
            answer += f"\n\nSuggested command:\n{command}"
        self._stream_answer(answer)

    def _ask_online(self, query: str) -> None:
        self.answer_title.configure(text="🌐 Live Online AI")
        self.suggested_command = ""
        self.send_cmd_button.configure(state="disabled")
        self._stream_answer("Searching public sources...")
        threading.Thread(target=self._online_worker, args=(query,), daemon=True).start()

    def _online_worker(self, query: str) -> None:
        answer = ""
        try:
            response = requests.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
                timeout=12,
                headers={"User-Agent": "PromptXD/3.0"},
            )
            response.raise_for_status()
            data = response.json()
            abstract = str(data.get("AbstractText", "")).strip()
            answer_text = str(data.get("Answer", "")).strip()
            if abstract:
                answer = abstract
                if data.get("AbstractURL"):
                    answer += f"\n\nSource: {data['AbstractURL']}"
            elif answer_text:
                answer = answer_text
            else:
                wiki = requests.get(
                    "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(query),
                    timeout=12,
                    headers={"User-Agent": "PromptXD/3.0"},
                )
                if wiki.ok:
                    wiki_data = wiki.json()
                    answer = str(wiki_data.get("extract", "")).strip()
                    if wiki_data.get("content_urls", {}).get("desktop", {}).get("page"):
                        answer += "\n\nSource: " + wiki_data["content_urls"]["desktop"]["page"]
        except Exception as exc:
            answer = f"Live lookup could not complete: {exc}\n\nTry again or use the offline specialist database."
        if not answer:
            answer = "No public result was found. Rephrase the question or try the offline AI Hub."
        self.after(0, lambda: self._stream_answer(answer))

    def _stream_answer(self, text: str) -> None:
        self.stream_generation += 1
        generation = self.stream_generation
        self.stream_text = text
        self.stream_token = 0
        self.stream_cursor = True
        self.answer_box.configure(state="normal")
        self.answer_box.delete("1.0", "end")
        self.answer_box.configure(state="disabled")
        self._stream_step(generation)

    def _stream_step(self, generation: int) -> None:
        if generation != self.stream_generation:
            return
        words = self.stream_text.split(" ")
        self.answer_box.configure(state="normal")
        self.answer_box.delete("1.0", "end")
        shown = " ".join(words[: self.stream_token])
        cursor = "▌" if self.stream_cursor else ""
        self.answer_box.insert("1.0", shown + cursor)
        self.answer_box.configure(state="disabled")
        self.answer_box.see("end")
        self.stream_cursor = not self.stream_cursor
        if self.stream_token < len(words):
            self.stream_token += 1
            self.after(22, lambda: self._stream_step(generation))

    def _send_ai_command(self) -> None:
        if not self.suggested_command:
            return
        self.command_entry.delete(0, "end")
        self.command_entry.insert(0, self.suggested_command)
        self._show_tab("Smart CMD")

    def _set_accent(self, name: str) -> None:
        self.accent = ACCENTS[name]
        self._apply_theme()

    def _set_mode(self, mode: str) -> None:
        self.mode = mode
        self.theme = LIGHT if mode == "Light" else DARK
        ctk.set_appearance_mode(mode)
        self._apply_theme()

    def _apply_theme(self) -> None:
        self.configure(fg_color=self.theme["canvas"])
        self.health_pill.configure(fg_color=self.accent)
        for button in self.nav_buttons.values():
            button.configure(hover_color=self.theme["hover"])
        for card in self.cards:
            card.configure(fg_color=self.theme["card"], border_color=self.theme["border"])

    def _on_close(self) -> None:
        self._cleanup_browser()
        self.destroy()


if __name__ == "__main__":
    app = PromptXD()
    app.mainloop()
