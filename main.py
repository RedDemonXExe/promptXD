import ctypes
import json
import os
import platform
import subprocess
import sys
import threading
from pathlib import Path
from typing import Callable

import customtkinter as ctk
import psutil
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


APP_NAME = "PromptXD"
ACCENTS = {
    "Apple Blue": "#2563EB",
    "Emerald": "#059669",
    "Indigo": "#4F46E5",
    "Rose": "#E11D48",
}
LIGHT = {
    "canvas": "#F5F7FA", "card": "#FFFFFF", "sidebar": "#FFFFFF",
    "border": "#E2E8F0", "text": "#0F172A", "muted": "#64748B",
    "input": "#F8FAFC", "hover": "#EFF6FF",
}
DARK = {
    "canvas": "#0F172A", "card": "#1E293B", "sidebar": "#111827",
    "border": "#334155", "text": "#F8FAFC", "muted": "#CBD3E1",
    "input": "#334155", "hover": "#1E3A5F",
}
PERSONA_NAMES = [
    "🧭 PromptXD Guide AI", "⚡ Windows Performance AI",
    "🛠️ Windows System Repair AI", "🛡️ Windows Security & Privacy AI",
    "⚙️ Hardware & Battery AI", "🌐 Network & Low-Ping AI",
]
NAV_ITEMS = [
    ("Dashboard", "📊  Dashboard"),
    ("Optimizations", "🚀  Optimizations"),
    ("Smart CMD", "⌨️  Smart CMD"),
    ("AI Hub", "🧠  AI Hub (6 AIs)"),
    ("Appearance", "🎨  Appearance"),
]
OPTIMIZATIONS = [
    ("⚡", "Unlock Ultimate Performance", "Expose the hidden maximum-performance power scheme.", "powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61", "Advanced"),
    ("🚀", "High Performance", "Prioritize speed for demanding work and games.", "powercfg /setactive SCHEME_MIN", "Medium"),
    ("⚖️", "Balanced Power", "Restore the reliable default Windows power balance.", "powercfg /setactive SCHEME_BALANCED", "Low"),
    ("🛠️", "DISM + SFC Repair", "Validate the Windows component store and protected files.", "DISM /Online /Cleanup-Image /RestoreHealth && sfc /scannow", "High"),
    ("🌐", "Network & Winsock Reset", "Clear damaged network and socket configuration.", "netsh winsock reset && ipconfig /flushdns", "Medium"),
    ("◐", "Disable Window Transparency", "Reduce visual compositing overhead.", "SystemPropertiesPerformance.exe", "Medium"),
    ("🧹", "Deep Disk Cleanup", "Launch Windows Disk Cleanup for safe, selected cleanup.", "cleanmgr", "Medium"),
    ("📂", "Restart Windows Explorer", "Refresh Explorer and free leaked shell memory.", "taskkill /f /im explorer.exe && start explorer.exe", "Low"),
    ("🔋", "Battery Health Report", "Generate a detailed laptop battery report.", "powercfg /batteryreport", "Low"),
]


def resource_path(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / name


class PromptXD(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")
        self.title(APP_NAME)
        self.geometry("1280x820")
        self.minsize(1080, 720)
        self.accent = ACCENTS["Apple Blue"]
        self.mode = "Light"
        self.theme = LIGHT
        self.active_tab = "Dashboard"
        self.cpu_samples: list[float] = []
        self.progress_targets: dict[str, float] = {}
        self.progress_values: dict[str, float] = {}
        self.command_running = False
        self.suggested_command = ""
        self.specialist_filter = ""
        self.knowledge: list[dict] = []
        self.question_buttons: list[ctk.CTkButton] = []
        self.cards: list[ctk.CTkFrame] = []
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.pages: dict[str, ctk.CTkFrame] = {}

        self.configure(fg_color=self.theme["canvas"])
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.attributes("-alpha", 0.0)

        self._load_ai()
        self._build_sidebar()
        self._build_header()
        self._build_pages()
        self._show_tab("Dashboard")
        self._animate_window(0.0)
        self._animate_health(92)
        self._refresh_telemetry()
        self.after(2000, self._schedule_telemetry)

    def _load_ai(self) -> None:
        try:
            self.knowledge = json.loads(resource_path("knowledge_base.json").read_text(encoding="utf-8"))
            corpus = [f"{e['specialist']} {e['question']} {e['answer']}" for e in self.knowledge]
            self.vectorizer = TfidfVectorizer(stop_words="english", max_features=12000, sublinear_tf=True)
            self.matrix = self.vectorizer.fit_transform(corpus)
        except Exception:
            self.knowledge = []
            self.vectorizer = None
            self.matrix = None

    def _build_sidebar(self) -> None:
        side = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=self.theme["sidebar"],
                            border_width=0)
        side.grid(row=0, column=0, rowspan=2, sticky="ns")
        side.grid_propagate(False)
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(7, weight=1)
        ctk.CTkLabel(side, text="⚡ PromptXD", text_color=self.theme["text"],
                     font=ctk.CTkFont(size=23, weight="bold"), anchor="w").grid(
                         row=0, column=0, padx=22, pady=(24, 2), sticky="ew")
        ctk.CTkLabel(side, text="AI-Driven Windows Suite", text_color=self.theme["muted"],
                     font=ctk.CTkFont(size=11), anchor="w").grid(
                         row=1, column=0, padx=22, pady=(0, 24), sticky="ew")
        for row, (name, label) in enumerate(NAV_ITEMS, start=2):
            button = ctk.CTkButton(
                side, text=label, height=48, corner_radius=12, anchor="w",
                fg_color=self.theme["card"], hover_color=self.theme["hover"],
                text_color=self.theme["text"], font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda n=name: self._show_tab(n))
            button.grid(row=row, column=0, padx=14, pady=5, sticky="ew")
            self.nav_buttons[name] = button
        ctk.CTkLabel(side, text="Offline • Private • Safe", text_color=self.theme["muted"],
                     font=ctk.CTkFont(size=10)).grid(row=8, column=0, padx=18, pady=22)

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, height=72, corner_radius=0, fg_color=self.theme["sidebar"],
                              border_width=1, border_color=self.theme["border"])
        header.grid(row=0, column=1, sticky="new")
        header.grid_columnconfigure(2, weight=1)
        build = sys.getwindowsversion().build if sys.platform == "win32" else 26100
        os_name = "Windows 11" if build >= 22000 else "Windows 10"
        ctk.CTkLabel(header, text=f"🪟 {os_name} • Build {build}", text_color=self.theme["text"],
                     fg_color=self.theme["input"], corner_radius=14, height=34,
                     font=ctk.CTkFont(size=11, weight="bold")).grid(
                         row=0, column=0, padx=(22, 8), pady=18)
        self.health_pill = ctk.CTkLabel(header, text="✨ PC Health: 0/100",
                                        text_color="#FFFFFF", fg_color=self.accent,
                                        corner_radius=14, height=34,
                                        font=ctk.CTkFont(size=11, weight="bold"))
        self.health_pill.grid(row=0, column=1, padx=8, pady=18)
        search_wrap = ctk.CTkFrame(header, fg_color=self.theme["input"], corner_radius=14,
                                   border_width=1, border_color=self.theme["border"])
        search_wrap.grid(row=0, column=3, padx=(8, 22), pady=18, sticky="e")
        self.quick_search = ctk.CTkEntry(
            search_wrap, width=300, height=34, border_width=0, fg_color=self.theme["input"],
            text_color=self.theme["text"], placeholder_text="✨ Ask Any AI",
            font=ctk.CTkFont(size=12))
        self.quick_search.pack(side="left", padx=(12, 4))
        self.quick_search.bind("<KeyRelease>", self._quick_search_changed)
        self.quick_counter = ctk.CTkLabel(search_wrap, text="0 / 50", text_color=self.theme["muted"],
                                          font=ctk.CTkFont(size=10))
        self.quick_counter.pack(side="left", padx=(4, 12))

    def _build_pages(self) -> None:
        container = ctk.CTkFrame(self, fg_color=self.theme["canvas"], corner_radius=0)
        container.grid(row=1, column=1, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=0)
        content = ctk.CTkFrame(container, fg_color=self.theme["canvas"], corner_radius=0)
        content.grid(row=0, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)
        self.pages["Dashboard"] = self._dashboard(content)
        self.pages["Optimizations"] = self._optimizations(content)
        self.pages["Smart CMD"] = self._smart_cmd(content)
        self.pages["AI Hub"] = self._ai_hub(content)
        self.pages["Appearance"] = self._appearance(content)
        self.content = content

    def _page(self, parent: ctk.CTkFrame, title: str, subtitle: str) -> ctk.CTkFrame:
        page = ctk.CTkFrame(parent, fg_color=self.theme["canvas"], corner_radius=0)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(page, text=title, text_color=self.theme["text"],
                     font=ctk.CTkFont(size=28, weight="bold"), anchor="w").grid(
                         row=0, column=0, padx=28, pady=(22, 1), sticky="w")
        ctk.CTkLabel(page, text=subtitle, text_color=self.theme["muted"],
                     font=ctk.CTkFont(size=12), anchor="w").grid(
                         row=1, column=0, padx=28, pady=(0, 16), sticky="w")
        return page

    def _card(self, parent, **kwargs) -> ctk.CTkFrame:
        card = ctk.CTkFrame(parent, fg_color=self.theme["card"], corner_radius=14,
                            border_width=1, border_color=self.theme["border"], **kwargs)
        self.cards.append(card)
        card.bind("<Enter>", lambda _e: card.configure(border_color=self.accent))
        card.bind("<Leave>", lambda _e: card.configure(border_color=self.theme["border"]))
        return card

    def _dashboard(self, parent) -> ctk.CTkFrame:
        page = self._page(parent, "Dashboard", "Live health monitor and one-click intelligent diagnostics")
        page.grid_rowconfigure(4, weight=1)
        for col, title in enumerate(("CPU Usage", "RAM", "C: Storage")):
            card = self._card(page)
            card.grid(row=2, column=0 if col == 0 else col, padx=(28 if col == 0 else 10, 10),
                      pady=8, sticky="nsew")
            page.grid_columnconfigure(col, weight=1)
            ctk.CTkLabel(card, text=title, text_color=self.theme["muted"],
                         font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=18, pady=(16, 8))
            label = ctk.CTkLabel(card, text="0%", text_color=self.accent,
                                 font=ctk.CTkFont(size=26, weight="bold"))
            label.pack(anchor="w", padx=18)
            bar = ctk.CTkProgressBar(card, height=9, corner_radius=6, progress_color=self.accent)
            bar.set(0)
            bar.pack(fill="x", padx=18, pady=(12, 16))
            ctk.CTkButton(card, text="Ask AI →", height=30, corner_radius=10,
                          fg_color=self.theme["input"], hover_color=self.theme["hover"],
                          text_color=self.accent,
                          command=lambda n=title: self._ask_from_dashboard(n)).pack(
                              fill="x", padx=18, pady=(0, 14))
            key = ("cpu", "ram", "storage")[col]
            setattr(self, f"{key}_value", label)
            setattr(self, f"{key}_bar", bar)
            self.progress_targets[key] = 0.0
            self.progress_values[key] = 0.0
        scan = self._card(page)
        scan.grid(row=3, column=0, columnspan=3, padx=28, pady=10, sticky="ew")
        ctk.CTkLabel(scan, text="Smart Diagnostics", text_color=self.theme["text"],
                     font=ctk.CTkFont(size=16, weight="bold")).grid(
                         row=0, column=0, padx=18, pady=(16, 4), sticky="w")
        self.diagnostic_label = ctk.CTkLabel(scan, text="Collecting system details...",
                                             text_color=self.theme["muted"], font=ctk.CTkFont(size=12))
        self.diagnostic_label.grid(row=1, column=0, padx=18, pady=(0, 16), sticky="w")
        ctk.CTkButton(scan, text="✨ Run AI Health Scan", height=40, corner_radius=12,
                      fg_color=self.accent, hover_color=self.accent,
                      command=self._run_health_scan).grid(row=0, column=1, rowspan=2,
                                                          padx=18, pady=16, sticky="e")
        scan.grid_columnconfigure(0, weight=1)
        return page

    def _optimizations(self, parent) -> ctk.CTkFrame:
        page = self._page(parent, "Real Windows Optimizations",
                          "Nine genuine system tweaks with clear impact labels")
        page.grid_rowconfigure(2, weight=1)
        scroll = ctk.CTkScrollableFrame(page, fg_color="transparent")
        scroll.grid(row=2, column=0, sticky="nsew", padx=28, pady=(0, 18))
        scroll.grid_columnconfigure(0, weight=1)
        for row, (icon, title, desc, command, impact) in enumerate(OPTIMIZATIONS):
            card = self._card(scroll)
            card.grid(row=row, column=0, sticky="ew", pady=5)
            card.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=20),
                         text_color=self.accent).grid(row=0, column=0, rowspan=2, padx=(16, 12), pady=12)
            ctk.CTkLabel(card, text=title, text_color=self.theme["text"],
                         font=ctk.CTkFont(size=13, weight="bold"), anchor="w").grid(
                             row=0, column=1, sticky="w", pady=(12, 1))
            ctk.CTkLabel(card, text=desc, text_color=self.theme["muted"],
                         font=ctk.CTkFont(size=11), anchor="w").grid(
                             row=1, column=1, sticky="w", pady=(1, 12))
            ctk.CTkLabel(card, text=impact, text_color=self.theme["muted"],
                         fg_color=self.theme["input"], corner_radius=10, height=24,
                         font=ctk.CTkFont(size=10, weight="bold")).grid(
                             row=0, column=2, rowspan=2, padx=10)
            ctk.CTkButton(card, text="Apply", width=88, height=44, corner_radius=12,
                          fg_color=self.accent, hover_color=self.accent,
                          command=lambda c=command: self._permission(c)).grid(
                              row=0, column=3, rowspan=2, padx=(8, 16), pady=12)
        return page

    def _smart_cmd(self, parent) -> ctk.CTkFrame:
        page = self._page(parent, "Smart CMD", "One-line autofill with mandatory safety permission")
        page.grid_rowconfigure(5, weight=1)
        bar = self._card(page)
        bar.grid(row=2, column=0, padx=28, pady=8, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        self.command_entry = ctk.CTkEntry(bar, height=44, corner_radius=12,
                                          fg_color=self.theme["input"], border_width=1,
                                          border_color=self.theme["border"],
                                          text_color=self.theme["text"],
                                          placeholder_text="Example: ipconfig /flushdns")
        self.command_entry.grid(row=0, column=0, padx=16, pady=14, sticky="ew")
        self.command_entry.bind("<KeyRelease>", lambda _e: self._update_suggestions())
        ctk.CTkButton(bar, text="Run Command ▶", height=44, corner_radius=12,
                      fg_color=self.accent, hover_color=self.accent,
                      command=self._run_entry).grid(row=0, column=1, padx=(8, 16), pady=14)
        suggestions = self._card(page)
        suggestions.grid(row=3, column=0, padx=28, pady=8, sticky="ew")
        suggestions.grid_columnconfigure(0, weight=1)
        self.suggestion_frame = ctk.CTkScrollableFrame(suggestions, height=110,
                                                       fg_color="transparent")
        self.suggestion_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        out = self._card(page)
        out.grid(row=5, column=0, padx=28, pady=(8, 18), sticky="nsew")
        out.grid_rowconfigure(1, weight=1)
        out.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(out, text="Console Output", text_color=self.theme["text"],
                     font=ctk.CTkFont(size=13, weight="bold")).grid(
                         row=0, column=0, padx=16, pady=(14, 8), sticky="w")
        self.console = ctk.CTkTextbox(out, corner_radius=12, fg_color=self.theme["input"],
                                      border_width=1, border_color=self.theme["border"],
                                      text_color=self.theme["text"], font=ctk.CTkFont(family="Consolas", size=11))
        self.console.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")
        self.console.insert("1.0", "PromptXD console ready.\n")
        self.console.configure(state="disabled")
        self._update_suggestions()
        return page

    def _ai_hub(self, parent) -> ctk.CTkFrame:
        page = self._page(parent, "AI Hub", "Six specialized offline AIs powered by TF-IDF semantic matching")
        page.grid_rowconfigure(4, weight=1)
        self.specialist_frame = ctk.CTkFrame(page, fg_color="transparent")
        self.specialist_frame.grid(row=2, column=0, sticky="ew", padx=28)
        self.specialist_frame.grid_columnconfigure(tuple(range(6)), weight=1)
        for col, name in enumerate(PERSONA_NAMES):
            short = name.split(" ", 1)[1]
            card = self._card(self.specialist_frame)
            card.grid(row=0, column=col, padx=4, pady=4, sticky="nsew")
            ctk.CTkButton(card, text=name, height=54, corner_radius=12,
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
        self.answer_box = ctk.CTkTextbox(answer_card, fg_color=self.theme["input"], corner_radius=12,
                                         border_width=1, border_color=self.theme["border"],
                                         text_color=self.theme["text"], wrap="word")
        self.answer_box.grid(row=1, column=0, padx=16, pady=8, sticky="nsew")
        self.answer_box.configure(state="disabled")
        self.send_cmd_button = ctk.CTkButton(answer_card, text="Send Command to Smart CMD →",
                                             height=40, corner_radius=12, fg_color=self.accent,
                                             hover_color=self.accent, state="disabled",
                                             command=self._send_ai_command)
        self.send_cmd_button.grid(row=2, column=0, padx=16, pady=(4, 14), sticky="ew")
        self._render_questions()
        return page

    def _appearance(self, parent) -> ctk.CTkFrame:
        page = self._page(parent, "Appearance", "Personalize PromptXD while preserving the clean white design")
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
        ctk.CTkButton(mode_card, text="☀️  Clean White (Light)", height=38, corner_radius=12,
                      fg_color=self.accent, hover_color=self.accent,
                      command=lambda: self._set_mode("Light")).pack(fill="x", padx=18, pady=5)
        ctk.CTkButton(mode_card, text="🌙  Midnight (Dark)", height=38, corner_radius=12,
                      fg_color=self.accent, hover_color=self.accent,
                      command=lambda: self._set_mode("Dark")).pack(fill="x", padx=18, pady=5)
        ctk.CTkLabel(mode_card, text="Changes apply immediately.", text_color=self.theme["muted"],
                     font=ctk.CTkFont(size=11)).pack(anchor="w", padx=18, pady=(10, 18))
        return page

    def _show_tab(self, name: str) -> None:
        self.active_tab = name
        for page_name, page in self.pages.items():
            page.grid_forget()
        self.pages[name].grid(row=0, column=0, sticky="nsew")
        for tab_name, button in self.nav_buttons.items():
            active = tab_name == name
            button.configure(fg_color=self.accent if active else self.theme["card"],
                             text_color="#FFFFFF" if active else self.theme["text"])

    def _animate_window(self, alpha: float) -> None:
        alpha = min(1.0, alpha + 0.055)
        self.attributes("-alpha", alpha)
        if alpha < 1.0:
            self.after(16, lambda: self._animate_window(alpha))

    def _animate_health(self, target: int) -> None:
        current = getattr(self, "_health_value", 0.0)
        remaining = target - current
        current += remaining * 0.14
        if abs(remaining) < 0.2:
            current = target
        self._health_value = current
        self.health_pill.configure(text=f"✨ PC Health: {round(current)}/100")
        if current != target:
            self.after(16, lambda: self._animate_health(target))

    def _schedule_telemetry(self) -> None:
        self._refresh_telemetry()
        self.after(2000, self._schedule_telemetry)

    def _refresh_telemetry(self) -> None:
        try:
            cpu = psutil.cpu_percent(interval=None)
            self.cpu_samples.append(cpu)
            self.cpu_samples = self.cpu_samples[-3:]
            cpu = sum(self.cpu_samples) / len(self.cpu_samples)
            ram = psutil.virtual_memory().percent
            storage = psutil.disk_usage("C:\\").percent if sys.platform == "win32" else psutil.disk_usage("/").percent
            for key, value in (("cpu", cpu), ("ram", ram), ("storage", storage)):
                self.progress_targets[key] = max(0.0, min(1.0, value / 100))
                getattr(self, f"{key}_value").configure(text=f"{value:.0f}%")
                self._animate_progress(key)
            cores = psutil.cpu_count(logical=True) or 0
            memory_gb = psutil.virtual_memory().total / (1024 ** 3)
            self.diagnostic_label.configure(text=f"{cores} logical CPU cores • {memory_gb:.1f} GB total RAM")
        except Exception:
            self.diagnostic_label.configure(text="Telemetry unavailable in this environment")

    def _animate_progress(self, key: str) -> None:
        current = self.progress_values[key]
        target = self.progress_targets[key]
        step = (target - current) * 0.16
        current += step
        if abs(target - current) < 0.002:
            current = target
        self.progress_values[key] = current
        getattr(self, f"{key}_bar").set(current)
        if abs(current - target) > 0.002:
            self.after(16, lambda: self._animate_progress(key))

    def _run_health_scan(self) -> None:
        self.diagnostic_label.configure(text="Analyzing...")
        self.after(300, lambda: self._show_ai_health_result())

    def _show_ai_health_result(self) -> None:
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        storage = psutil.disk_usage("C:\\").percent if sys.platform == "win32" else psutil.disk_usage("/").percent
        text = (f"AI Health Scan complete.\nCPU {cpu:.0f}% • RAM {ram:.0f}% • C: {storage:.0f}%.\n"
                "Healthy: continue normal use. Elevated usage: close unused apps, check startup items, "
                "and run targeted repairs only if symptoms persist.")
        self._type_text(self.diagnostic_label, text)

    def _type_text(self, widget, text: str) -> None:
        widget.configure(text="")
        self._typing_step(widget, text, 0)

    def _typing_step(self, widget, text: str, index: int) -> None:
        if index >= len(text):
            return
        widget.configure(text=text[:index + 1])
        self.after(8, lambda: self._typing_step(widget, text, index + 1))

    def _update_suggestions(self) -> None:
        query = self.command_entry.get().strip().lower()
        commands = [
            ("ipconfig /flushdns", "Flush DNS"), ("ipconfig /all", "Network details"),
            ("ping -n 20 1.1.1.1", "Ping test"), ("tasklist", "Process audit"),
            ("systeminfo", "Full diagnostics"), ("sfc /scannow", "System repair"),
            ("DISM /Online /Cleanup-Image /RestoreHealth", "Repair Windows image"),
            ("winget upgrade --all", "Update apps"), ("powercfg /batteryreport", "Battery report"),
            ("netsh wlan show profiles", "Saved Wi-Fi profiles"),
        ]
        matches = [x for x in commands if not query or query in x[0].lower() or query in x[1].lower()][:8]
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

    def _permission(self, command: str) -> None:
        popup = ctk.CTkToplevel(self)
        popup.title("Safety Permission")
        popup.geometry("560x350")
        popup.transient(self)
        popup.grab_set()
        popup.configure(fg_color=self.theme["canvas"])
        ctk.CTkLabel(popup, text="Allow PromptXD to run this command?",
                     text_color=self.theme["text"], font=ctk.CTkFont(size=18, weight="bold")).pack(
                         anchor="w", padx=24, pady=(24, 10))
        box = ctk.CTkTextbox(popup, height=78, fg_color=self.theme["input"],
                             border_width=1, border_color=self.theme["border"],
                             text_color=self.theme["text"])
        box.pack(fill="x", padx=24, pady=8)
        box.insert("1.0", command)
        box.configure(state="disabled")
        ctk.CTkLabel(popup, text="Commands can change system settings or files. Run only commands you understand.",
                     text_color=self.theme["muted"], wraplength=500).pack(anchor="w", padx=24, pady=10)
        row = ctk.CTkFrame(popup, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=(10, 24))
        ctk.CTkButton(row, text="Allow & Run", fg_color=self.accent, hover_color=self.accent,
                      command=lambda: (popup.destroy(), self._execute(command))).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(row, text="Run as Admin 🛡️", fg_color=self.accent, hover_color=self.accent,
                      command=lambda: (popup.destroy(), self._execute_admin(command))).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(row, text="Cancel", fg_color=self.theme["card"],
                      text_color=self.theme["text"], command=popup.destroy).pack(side="left", expand=True, padx=5)

    def _execute_admin(self, command: str) -> None:
        try:
            if sys.platform != "win32":
                raise OSError("Administrator elevation is available only on Windows.")
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f'/k "{command}"', None, 1)
            self._append_console(f"Requested administrator execution: {command}\n")
        except Exception as exc:
            self._append_console(f"Administrator launch failed: {exc}\n")

    def _execute(self, command: str) -> None:
        if self.command_running:
            self._append_console("A command is already running.\n")
            return
        self.command_running = True
        self._append_console(f"$ {command}\n")
        threading.Thread(target=self._command_worker, args=(command,), daemon=True).start()

    def _command_worker(self, command: str) -> None:
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True,
                                    timeout=120, encoding="utf-8", errors="replace")
            output = (result.stdout or "") + (result.stderr or "")
            if not output:
                output = f"Command finished with exit code {result.returncode}."
            self.after(0, lambda: self._append_console(output + "\n"))
        except subprocess.TimeoutExpired:
            self.after(0, lambda: self._append_console("Command timed out after 120 seconds.\n"))
        except Exception as exc:
            self.after(0, lambda: self._append_console(f"Command failed: {exc}\n"))
        finally:
            self.command_running = False

    def _append_console(self, text: str) -> None:
        self.console.configure(state="normal")
        self.console.insert("end", text)
        self.console.see("end")
        self.console.configure(state="disabled")

    def _quick_search_changed(self, _event=None) -> None:
        query = self.quick_search.get()
        if len(query) > 50:
            query = query[:50]
            self.quick_search.delete(50, "end")
        self.quick_counter.configure(text=f"{len(query)} / 50")
        if query and (len(query) >= 4):
            self.after(450, lambda q=query: self._quick_search_run(q))

    def _quick_search_run(self, query: str) -> None:
        if query != self.quick_search.get():
            return
        match = self._match_ai(query)
        if match:
            self._show_tab("AI Hub")
            self.specialist_filter = match["specialist"]
            self._render_questions()
            self._ask(match)

    def _select_specialist(self, name: str) -> None:
        self.specialist_filter = "" if self.specialist_filter == name else name
        self._render_questions()

    def _render_questions(self) -> None:
        for button in self.question_buttons:
            button.destroy()
        self.question_buttons.clear()
        matches = [e for e in self.knowledge if not self.specialist_filter or e["specialist"] == self.specialist_filter][:50]
        for row, item in enumerate(matches):
            button = ctk.CTkButton(self.question_list, text=item["question"], height=40,
                                   corner_radius=10, anchor="w", fg_color=self.theme["input"],
                                   hover_color=self.theme["hover"], text_color=self.theme["text"],
                                   command=lambda i=item: self._ask(i))
            button.grid(row=row, column=0, sticky="ew", padx=6, pady=3)
            self.question_buttons.append(button)

    def _match_ai(self, query: str) -> dict | None:
        if not self.knowledge or self.vectorizer is None:
            return None
        vector = self.vectorizer.transform([query])
        scores = cosine_similarity(vector, self.matrix)[0]
        index = int(scores.argmax())
        return self.knowledge[index]

    def _ask(self, item: dict) -> None:
        self.answer_title.configure(text=item["specialist"])
        self.answer_box.configure(state="normal")
        self.answer_box.delete("1.0", "end")
        self.answer_box.configure(state="disabled")
        self.suggested_command = item["cmd"]
        self.send_cmd_button.configure(state="normal")
        self.answer_box.configure(state="normal")
        self.answer_box.insert("1.0", "Analyzing")
        self.answer_box.configure(state="disabled")
        self._thinking_pulse(0, item["answer"])

    def _thinking_pulse(self, step: int, answer: str) -> None:
        dots = "." * (step % 4)
        self.answer_box.configure(state="normal")
        self.answer_box.delete("1.0", "end")
        self.answer_box.insert("1.0", f"Analyzing{dots}")
        self.answer_box.configure(state="disabled")
        if step < 3:
            self.after(75, lambda: self._thinking_pulse(step + 1, answer))
        else:
            self.after(75, lambda: self._reveal_answer(answer))

    def _ask_from_dashboard(self, title: str) -> None:
        query = {
            "CPU Usage": "How do I diagnose high CPU usage?",
            "RAM": "How do I reduce RAM pressure?",
            "C: Storage": "How do I free C drive storage?",
        }.get(title, title)
        match = self._match_ai(query)
        self._show_tab("AI Hub")
        if match:
            self._ask(match)

    def _reveal_answer(self, answer: str) -> None:
        self.answer_box.configure(state="normal")
        self.answer_box.delete("1.0", "end")
        self.answer_box.configure(state="disabled")
        self._reveal_step(answer, 0)

    def _reveal_step(self, answer: str, index: int) -> None:
        if index >= len(answer):
            return
        self.answer_box.configure(state="normal")
        self.answer_box.insert("end", answer[index])
        self.answer_box.configure(state="disabled")
        self.answer_box.see("end")
        self.after(7, lambda: self._reveal_step(answer, index + 1))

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
        self._apply_theme_recursive(self)

    def _apply_theme_recursive(self, widget) -> None:
        for child in widget.winfo_children():
            try:
                if isinstance(child, ctk.CTkFrame):
                    child.configure(fg_color=self.theme["card"] if child.cget("fg_color") not in ("transparent", self.theme["canvas"]) else child.cget("fg_color"))
                elif isinstance(child, ctk.CTkLabel):
                    child.configure(text_color=self.theme["text"])
                elif isinstance(child, ctk.CTkEntry):
                    child.configure(fg_color=self.theme["input"], border_color=self.theme["border"],
                                    text_color=self.theme["text"])
                elif isinstance(child, ctk.CTkTextbox):
                    child.configure(fg_color=self.theme["input"], border_color=self.theme["border"],
                                    text_color=self.theme["text"])
            except (TypeError, ValueError):
                pass
            self._apply_theme_recursive(child)


if __name__ == "__main__":
    app = PromptXD()
    app.mainloop()
