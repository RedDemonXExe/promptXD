import ctypes
import platform
import subprocess
import threading
import time
from typing import Callable

import customtkinter as ctk
import psutil


APP_NAME = "PromptXD"
ACCENTS = {
    "Modern Blue": "#2563EB",
    "Emerald Green": "#059669",
    "Royal Purple": "#7C3AED",
    "Coral Orange": "#EA580C",
}

LIGHT = {
    "app": "#F5F7FA",
    "card": "#FFFFFF",
    "sidebar": "#FFFFFF",
    "border": "#E2E8F0",
    "text": "#0F172A",
    "muted": "#64748B",
    "input": "#F8FAFC",
    "hover": "#EFF6FF",
}

DARK = {
    "app": "#0F172A",
    "card": "#1E293B",
    "sidebar": "#111827",
    "border": "#334155",
    "text": "#F8FAFC",
    "muted": "#CBD5E1",
    "input": "#334155",
    "hover": "#1E3A5F",
}


def make_question_dataset() -> list[dict]:
    """Create 250 distinct questions with practical, beginner-friendly answers."""
    categories = {
        "Internet & Wi-Fi": [
            ("Why is my Wi-Fi slow?", "Restart the router and refresh Windows networking. This often clears a stuck connection.", "ipconfig /flushdns"),
            ("How do I refresh my internet connection?", "Refreshing DNS can remove stale internet address records.", "ipconfig /flushdns"),
            ("How can I check whether Wi-Fi is connected?", "This shows adapter addresses and whether an internet connection is active.", "ipconfig"),
            ("How do I reset broken network settings?", "A Winsock reset clears damaged network configuration after a restart.", "netsh winsock reset"),
            ("How do I test whether a website is reachable?", "Ping sends small test messages to check basic connectivity.", "ping google.com"),
            ("How do I show all network adapters?", "This lists active and inactive adapters and their status.", "netsh interface show interface"),
            ("How do I renew my IP address?", "Renewing asks the network for a fresh local IP address.", "ipconfig /renew"),
            ("How do I release my current IP address?", "Releasing removes the current local address before renewal.", "ipconfig /release"),
            ("How do I display my Wi-Fi password?", "This reveals the saved password for the selected Wi-Fi profile.", "netsh wlan show profile"),
            ("How do I see saved Wi-Fi networks?", "This displays the wireless profiles stored on this PC.", "netsh wlan show profiles"),
        ],
        "Speed & Gaming": [
            ("Which apps are using the most resources?", "Task Manager shows CPU, memory, disk, and network usage.", "taskmgr"),
            ("How do I see all running background apps?", "Tasklist provides a text list of processes currently running.", "tasklist"),
            ("How do I improve game performance?", "Set the Windows power plan to High Performance before playing.", "powercfg /setactive SCHEME_MIN"),
            ("How do I check startup applications?", "The Startup page in Task Manager helps identify apps that slow boot.", "taskmgr"),
            ("How do I view Windows performance information?", "System information includes processor, memory, and Windows details.", "systeminfo"),
            ("How do I stop a frozen app?", "Task Manager lets you select and end an app that stopped responding.", "taskmgr"),
            ("How do I check active processes?", "Tasklist shows process names and IDs for troubleshooting.", "tasklist"),
            ("How do I open the Windows services panel?", "Services lists background Windows components and their status.", "services.msc"),
            ("How do I check hardware resource usage?", "The Resource Monitor gives a detailed real-time view.", "resmon"),
            ("How do I restore smooth system performance?", "A clean restart closes stuck processes and frees temporary memory.", "shutdown /r /t 0"),
        ],
        "Storage & Cleanup": [
            ("How do I free up disk space?", "Disk Cleanup removes selected temporary and unnecessary files.", "cleanmgr"),
            ("How do I see free C: drive space?", "This displays disk capacity and available storage.", "wmic logicaldisk get size,freespace,caption"),
            ("How do I clean temporary junk files?", "Deleting temporary files removes safe, disposable cache data.", "del /q/f/s %TEMP%\\*"),
            ("How do I open Storage Settings?", "Storage Settings provides a friendly overview of drive usage.", "start ms-settings:storagesense"),
            ("How do I find large files?", "Windows search can locate large files by size after opening Explorer.", "start explorer"),
            ("How do I check drive errors?", "CHKDSK checks the selected drive for file-system errors.", "chkdsk C:"),
            ("How do I open Disk Management?", "Disk Management lets you view partitions and drive status.", "diskmgmt.msc"),
            ("How do I clear my recycle bin?", "Emptying the recycle bin permanently removes deleted files in it.", "powershell Clear-RecycleBin -Force"),
            ("How do I inspect drive health?", "The SMART status command asks the drive for health information.", "wmic diskdrive get status"),
            ("How do I open the Downloads folder?", "Explorer opens the folder where browser downloads are usually saved.", "start %USERPROFILE%\\Downloads"),
        ],
        "Windows Repairs": [
            ("How do I repair corrupted Windows files?", "System File Checker scans protected files and restores damaged copies.", "sfc /scannow"),
            ("How do I repair the Windows image?", "DISM repairs the component store used by Windows update and SFC.", "DISM /Online /Cleanup-Image /RestoreHealth"),
            ("How do I restart Windows Explorer?", "Restarting Explorer refreshes the taskbar and desktop shell.", "taskkill /f /im explorer.exe"),
            ("How do I check Windows system details?", "System information summarizes Windows, hardware, and boot details.", "systeminfo"),
            ("How do I open Windows Update?", "Windows Update checks for operating system fixes and improvements.", "start ms-settings:windowsupdate"),
            ("How do I run an app troubleshooter?", "The troubleshooting settings can help detect common app problems.", "start ms-settings:troubleshoot"),
            ("How do I check disk repair status?", "CHKDSK reports file-system problems and the repair status.", "chkdsk C:"),
            ("How do I open Device Manager?", "Device Manager shows installed hardware and driver problems.", "devmgmt.msc"),
            ("How do I check Windows drivers?", "The driver query lists installed drivers and their providers.", "driverquery"),
            ("How do I repair network components?", "Resetting Winsock restores Windows network programming components.", "netsh winsock reset"),
        ],
        "System & Battery": [
            ("How do I view full PC specifications?", "System information shows Windows, processor, memory, and BIOS details.", "systeminfo"),
            ("How do I check battery health?", "PowerCFG creates a detailed battery report for supported laptops.", "powercfg /batteryreport"),
            ("How do I view active power settings?", "PowerCFG shows the active power scheme and related settings.", "powercfg /getactivescheme"),
            ("How do I open Battery Settings?", "Battery settings lets you control battery saver and usage.", "start ms-settings:batterysaver"),
            ("How do I list installed apps?", "Winget lists applications that can be managed with Windows Package Manager.", "winget list"),
            ("How do I update installed apps?", "Winget upgrades supported apps from configured package sources.", "winget upgrade --all"),
            ("How do I check operating system version?", "The version command prints the Windows build and edition information.", "ver"),
            ("How do I view environment details?", "System information includes a broad summary of the current PC.", "systeminfo"),
            ("How do I open Windows About Settings?", "About Settings shows the Windows edition and device specifications.", "start ms-settings:about"),
            ("How do I create a power report?", "PowerCFG can generate a report that highlights power problems.", "powercfg /energy"),
        ],
    }

    prefixes = [
        ("", ""),
        ("Quickly, ", " A quick check can help you understand the result."),
        ("Beginner guide: ", " Follow the result carefully and only change what you understand."),
        ("In simple terms, ", " This is a safe place to start troubleshooting."),
        ("What should I do to ", " If the result looks unexpected, write it down before changing settings."),
    ]
    questions: list[dict] = []
    for category, templates in categories.items():
        for base_question, base_answer, command in templates:
            for variant_index, (prefix, suffix) in enumerate(prefixes):
                if variant_index == 0:
                    question = base_question
                elif variant_index == 4:
                    question = prefix + base_question[0].lower() + base_question[1:]
                else:
                    question = prefix + base_question
                answer = base_answer + suffix
                questions.append({
                    "category": category,
                    "question": question,
                    "answer": answer,
                    "command": command,
                })
    return questions


QUESTION_DATA = make_question_dataset()

COMMANDS = [
    ("ipconfig /flushdns", "Refresh internet connection"),
    ("ipconfig", "View network information"),
    ("ping google.com", "Test internet connection"),
    ("netsh winsock reset", "Reset network settings"),
    ("systeminfo", "View full PC specs"),
    ("tasklist", "Show all running background apps"),
    ("taskmgr", "Open Task Manager"),
    ("sfc /scannow", "Repair corrupted Windows files"),
    ("DISM /Online /Cleanup-Image /RestoreHealth", "Repair the Windows image"),
    ("winget upgrade --all", "Update all installed apps"),
    ("cleanmgr", "Open Windows Disk Cleanup"),
    ("powercfg /batteryreport", "Create a battery health report"),
    ("powercfg /energy", "Check power and battery problems"),
    ("chkdsk C:", "Check the C: drive"),
    ("driverquery", "List installed drivers"),
    ("start ms-settings:display", "Open Display Settings"),
    ("start ms-settings:network", "Open Network and Wi-Fi Settings"),
]


class PromptXD(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")
        self.title(APP_NAME)
        self.geometry("1280x800")
        self.minsize(1050, 700)
        self.accent = ACCENTS["Modern Blue"]
        self.previous_accent = self.accent
        self.mode = "Light"
        self.theme = LIGHT
        self.previous_theme = LIGHT
        self.active_tab = "PC Settings"
        self.suggested_command = ""
        self.command_running = False
        self.sidebar_cards: list[ctk.CTkFrame] = []
        self.action_cards: list[ctk.CTkFrame] = []
        self.stat_cards: list[ctk.CTkFrame] = []
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.progress_bars: list[ctk.CTkProgressBar] = []
        self.content_frames: dict[str, ctk.CTkFrame] = {}
        self.category_filter = "All"
        self.question_buttons: list[ctk.CTkButton] = []

        self.configure(fg_color=self.theme["app"])
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_content()
        self._show_tab("PC Settings")
        self._refresh_stats()
        self._schedule_stats()

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(
            self, width=260, corner_radius=0,
            fg_color=self.theme["sidebar"], border_width=0
        )
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(5, weight=1)
        title = ctk.CTkLabel(
            sidebar, text="⚡ PromptXD", font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.theme["text"], anchor="w"
        )
        title.grid(row=0, column=0, padx=24, pady=(28, 26), sticky="ew")
        nav_items = [
            ("PC Settings", "🖥️  PC Settings"),
            ("Smart CMD", "⌨️  Smart CMD"),
            ("Prompt AI", "✨  Prompt AI (Safe Chat)"),
            ("Customize UI", "🎨  Customize UI"),
        ]
        for row, (name, label) in enumerate(nav_items, start=1):
            button = ctk.CTkButton(
                sidebar, text=label, height=54, corner_radius=14,
                fg_color=self.theme["card"], hover_color=self.theme["hover"],
                text_color=self.theme["text"], font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w", command=lambda n=name: self._show_tab(n)
            )
            button.grid(row=row, column=0, padx=16, pady=7, sticky="ew")
            self.nav_buttons[name] = button
        footer = ctk.CTkLabel(
            sidebar, text="Offline • Private • Beginner-friendly",
            text_color=self.theme["muted"], font=ctk.CTkFont(size=11)
        )
        footer.grid(row=6, column=0, padx=20, pady=24)

    def _build_content(self) -> None:
        container = ctk.CTkFrame(
            self, fg_color=self.theme["app"], corner_radius=0
        )
        container.grid(row=0, column=1, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)
        self.content_container = container

        self.content_frames["PC Settings"] = self._build_pc_settings(container)
        self.content_frames["Smart CMD"] = self._build_smart_cmd(container)
        self.content_frames["Prompt AI"] = self._build_prompt_ai(container)
        self.content_frames["Customize UI"] = self._build_customize(container)

    def _make_page_header(self, parent: ctk.CTkFrame, title: str, subtitle: str) -> None:
        ctk.CTkLabel(
            parent, text=title, font=ctk.CTkFont(size=30, weight="bold"),
            text_color=self.theme["text"], anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=(26, 2))
        ctk.CTkLabel(
            parent, text=subtitle, font=ctk.CTkFont(size=13),
            text_color=self.theme["muted"], anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=(0, 18))

    def _build_pc_settings(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = ctk.CTkFrame(parent, fg_color=self.theme["app"], corner_radius=0)
        page.grid_columnconfigure((0, 1, 2), weight=1)
        page.grid_rowconfigure(4, weight=1)
        self._make_page_header(page, "PC Settings", "Live health monitor and safe quick controls")
        os_label = ctk.CTkLabel(
            page, text=f"Windows: {platform.platform()}",
            font=ctk.CTkFont(size=12), text_color=self.theme["muted"], anchor="e"
        )
        os_label.grid(row=0, column=1, columnspan=2, sticky="e", padx=24, pady=(26, 2))

        stats = [
            ("CPU Usage", "CPU", "0%"),
            ("Memory (RAM)", "RAM", "0%"),
            ("C: Drive Storage", "Storage", "0%"),
        ]
        for index, (title, key, value) in enumerate(stats):
            card = self._create_card(page)
            card.grid(row=2, column=index, padx=12, pady=10, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                card, text=title, font=ctk.CTkFont(size=14, weight="bold"),
                text_color=self.theme["text"]
            ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 8))
            value_label = ctk.CTkLabel(
                card, text=value, font=ctk.CTkFont(size=24, weight="bold"),
                text_color=self.accent
            )
            value_label.grid(row=1, column=0, sticky="w", padx=18)
            bar = ctk.CTkProgressBar(card, height=10, corner_radius=8)
            bar.set(0)
            bar.grid(row=2, column=0, sticky="ew", padx=18, pady=(12, 18))
            setattr(self, f"{key.lower()}_value", value_label)
            setattr(self, f"{key.lower()}_bar", bar)
            self.stat_cards.append(card)
            self.progress_bars.append(bar)

        actions = [
            ("High Performance Mode", "Prioritize speed for demanding tasks.", "powercfg /setactive SCHEME_MIN"),
            ("Balanced Power Mode", "Use a reliable balance of speed and power.", "powercfg /setactive SCHEME_BALANCED"),
            ("Flush DNS", "Refresh internet connection records.", "ipconfig /flushdns"),
            ("Clean Temporary Junk Files", "Remove disposable temporary files.", r'del /q/f/s %TEMP%\*'),
            ("Open Display Settings", "Change resolution, brightness, and displays.", "start ms-settings:display"),
            ("Open Network & Wi-Fi Settings", "Manage wireless and network connections.", "start ms-settings:network"),
        ]
        for index, (title, description, command) in enumerate(actions):
            row = 3 + index // 3
            col = index % 3
            card = self._create_card(page)
            card.grid(row=row, column=col, padx=12, pady=10, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                card, text=title, font=ctk.CTkFont(size=14, weight="bold"),
                text_color=self.theme["text"], wraplength=245, justify="left"
            ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 6))
            ctk.CTkLabel(
                card, text=description, font=ctk.CTkFont(size=12),
                text_color=self.theme["muted"], wraplength=245, justify="left"
            ).grid(row=1, column=0, sticky="w", padx=18)
            apply_button = ctk.CTkButton(
                card, text="Apply", height=34, corner_radius=10,
                fg_color=self.accent, hover_color=self.accent,
                command=lambda c=command: self._request_permission(c)
            )
            apply_button.grid(row=2, column=0, sticky="ew", padx=18, pady=(12, 16))
            self.action_cards.append(card)
        return page

    def _build_smart_cmd(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = ctk.CTkFrame(parent, fg_color=self.theme["app"], corner_radius=0)
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(5, weight=1)
        self._make_page_header(page, "Smart CMD", "Type a command or choose a safe suggestion")

        entry_card = self._create_card(page)
        entry_card.grid(row=2, column=0, sticky="ew", padx=12, pady=8)
        entry_card.grid_columnconfigure(0, weight=1)
        self.command_entry = ctk.CTkEntry(
            entry_card, height=48, placeholder_text="Example: ipconfig /flushdns",
            font=ctk.CTkFont(size=14), corner_radius=12,
            fg_color=self.theme["input"], border_color=self.theme["border"],
            text_color=self.theme["text"]
        )
        self.command_entry.grid(row=0, column=0, padx=(16, 8), pady=16, sticky="ew")
        self.command_entry.bind("<KeyRelease>", lambda _event: self._update_suggestions())
        run_button = ctk.CTkButton(
            entry_card, text="Run Command ▶", height=48, corner_radius=12,
            fg_color=self.accent, hover_color=self.accent,
            command=self._run_entry_command
        )
        run_button.grid(row=0, column=1, padx=(8, 16), pady=16)

        suggestion_card = self._create_card(page)
        suggestion_card.grid(row=3, column=0, sticky="ew", padx=12, pady=8)
        suggestion_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            suggestion_card, text="Live suggestions", font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.theme["text"]
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 8))
        self.suggestion_frame = ctk.CTkScrollableFrame(
            suggestion_card, height=135, fg_color=self.theme["card"],
            scrollbar_button_color=self.theme["border"]
        )
        self.suggestion_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.suggestion_frame.grid_columnconfigure(0, weight=1)

        output_card = self._create_card(page)
        output_card.grid(row=5, column=0, sticky="nsew", padx=12, pady=(8, 18))
        output_card.grid_rowconfigure(1, weight=1)
        output_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            output_card, text="Command Output", font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.theme["text"]
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 8))
        self.command_output = ctk.CTkTextbox(
            output_card, height=210, corner_radius=12, wrap="word",
            fg_color=self.theme["input"], border_color=self.theme["border"],
            text_color=self.theme["text"], font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.command_output.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.command_output.insert("1.0", "Output will appear here.\n")
        self.command_output.configure(state="disabled")
        self._update_suggestions()
        return page

    def _build_prompt_ai(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = ctk.CTkFrame(parent, fg_color=self.theme["app"], corner_radius=0)
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(5, weight=1)
        self._make_page_header(page, "Prompt AI", "100% offline safe chat with beginner-friendly answers")

        category_row = ctk.CTkFrame(page, fg_color="transparent")
        category_row.grid(row=2, column=0, sticky="ew", padx=12)
        categories = ["All", "Internet & Wi-Fi", "Speed & Gaming", "Storage & Cleanup", "Windows Repairs", "System & Battery"]
        for category in categories:
            button = ctk.CTkButton(
                category_row, text=category, height=32, corner_radius=16,
                fg_color=self.theme["card"], hover_color=self.theme["hover"],
                text_color=self.theme["text"], font=ctk.CTkFont(size=11),
                command=lambda c=category: self._select_category(c)
            )
            button.pack(side="left", padx=4, pady=4)

        search_card = self._create_card(page)
        search_card.grid(row=3, column=0, sticky="ew", padx=12, pady=8)
        search_card.grid_columnconfigure(0, weight=1)
        self.search_entry = ctk.CTkEntry(
            search_card, height=40, placeholder_text="Search 250+ PC questions...",
            corner_radius=12, fg_color=self.theme["input"], border_color=self.theme["border"],
            text_color=self.theme["text"]
        )
        self.search_entry.grid(row=0, column=0, padx=(16, 8), pady=12, sticky="ew")
        self.search_entry.bind("<KeyRelease>", lambda _event: self._on_search_change())
        self.search_counter = ctk.CTkLabel(
            search_card, text="0 / 50", font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.theme["muted"]
        )
        self.search_counter.grid(row=0, column=1, padx=(8, 16), pady=12)

        body = ctk.CTkFrame(page, fg_color="transparent")
        body.grid(row=5, column=0, sticky="nsew", padx=12, pady=8)
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)
        self.question_list = ctk.CTkScrollableFrame(
            body, fg_color=self.theme["card"], corner_radius=16,
            scrollbar_button_color=self.theme["border"]
        )
        self.question_list.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.question_list.grid_columnconfigure(0, weight=1)

        chat_card = self._create_card(body)
        chat_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        chat_card.grid_rowconfigure(0, weight=1)
        chat_card.grid_columnconfigure(0, weight=1)
        self.chat_box = ctk.CTkTextbox(
            chat_card, corner_radius=12, wrap="word",
            fg_color=self.theme["input"], border_color=self.theme["border"],
            text_color=self.theme["text"], font=ctk.CTkFont(size=13)
        )
        self.chat_box.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
        self.chat_box.insert("1.0", "Prompt AI is ready. Choose a question to begin.\n")
        self.chat_box.configure(state="disabled")
        self.use_command_button = ctk.CTkButton(
            chat_card, text="Use Suggested CMD →", height=40, corner_radius=12,
            fg_color=self.accent, hover_color=self.accent, state="disabled",
            command=self._use_suggested_command
        )
        self.use_command_button.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 14))
        self._render_questions()
        return page

    def _build_customize(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        page = ctk.CTkFrame(parent, fg_color=self.theme["app"], corner_radius=0)
        page.grid_columnconfigure((0, 1), weight=1)
        self._make_page_header(page, "Customize UI", "Make PromptXD feel exactly right for you")

        accent_card = self._create_card(page)
        accent_card.grid(row=2, column=0, sticky="nsew", padx=12, pady=12)
        ctk.CTkLabel(
            accent_card, text="Accent color", font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.theme["text"]
        ).pack(anchor="w", padx=18, pady=(18, 12))
        for name, color in ACCENTS.items():
            ctk.CTkButton(
                accent_card, text=name, height=42, corner_radius=12,
                fg_color=color, hover_color=color,
                command=lambda n=name: self._set_accent(n)
            ).pack(fill="x", padx=18, pady=6)

        mode_card = self._create_card(page)
        mode_card.grid(row=2, column=1, sticky="nsew", padx=12, pady=12)
        ctk.CTkLabel(
            mode_card, text="Appearance", font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.theme["text"]
        ).pack(anchor="w", padx=18, pady=(18, 12))
        ctk.CTkButton(
            mode_card, text="☀️  Clean White (Light)", height=42, corner_radius=12,
            fg_color=self.accent, hover_color=self.accent,
            command=lambda: self._set_mode("Light")
        ).pack(fill="x", padx=18, pady=6)
        ctk.CTkButton(
            mode_card, text="🌙  Sleek Dark", height=42, corner_radius=12,
            fg_color=self.accent, hover_color=self.accent,
            command=lambda: self._set_mode("Dark")
        ).pack(fill="x", padx=18, pady=6)
        ctk.CTkLabel(
            mode_card, text="Changes apply immediately to every section.",
            text_color=self.theme["muted"], wraplength=300
        ).pack(anchor="w", padx=18, pady=18)
        return page

    def _create_card(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            parent, fg_color=self.theme["card"], corner_radius=16,
            border_width=1, border_color=self.theme["border"]
        )
        self.sidebar_cards.append(card)
        return card

    def _show_tab(self, name: str) -> None:
        self.active_tab = name
        for tab_name, frame in self.content_frames.items():
            frame.grid_forget()
        frame = self.content_frames.get(name)
        if frame:
            frame.grid(row=0, column=0, sticky="nsew")
        for tab_name, button in self.nav_buttons.items():
            if tab_name == name:
                button.configure(fg_color=self.accent, text_color="#FFFFFF")
            else:
                button.configure(fg_color=self.theme["card"], text_color=self.theme["text"])

    def _schedule_stats(self) -> None:
        self.after(2000, self._refresh_stats)
        self.after(2000, self._schedule_stats)

    def _refresh_stats(self) -> None:
        try:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            storage = psutil.disk_usage("C:\\").percent
            values = (cpu, ram, storage)
            for key, value in zip(("cpu", "ram", "storage"), values):
                getattr(self, f"{key}_value").configure(text=f"{value:.0f}%")
                getattr(self, f"{key}_bar").set(max(0.0, min(1.0, value / 100)))
        except Exception as exc:
            self.command_output.configure(state="normal")
            self.command_output.insert("end", f"Monitor error: {exc}\n")
            self.command_output.configure(state="disabled")

    def _update_suggestions(self) -> None:
        query = self.command_entry.get().strip().lower()
        matches = [
            item for item in COMMANDS
            if not query or query in item[0].lower() or query in item[1].lower()
        ][:8]
        for widget in self.suggestion_frame.winfo_children():
            widget.destroy()
        if not matches:
            ctk.CTkLabel(
                self.suggestion_frame, text="No matching commands. You can still run a custom command.",
                text_color=self.theme["muted"]
            ).grid(row=0, column=0, sticky="w", padx=12, pady=8)
            return
        for row, (command, explanation) in enumerate(matches):
            button = ctk.CTkButton(
                self.suggestion_frame,
                text=f"{command}  —  {explanation}",
                height=36, corner_radius=9, anchor="w",
                fg_color=self.theme["input"], hover_color=self.theme["hover"],
                text_color=self.theme["text"], font=ctk.CTkFont(size=12),
                command=lambda c=command: self._fill_command(c)
            )
            button.grid(row=row, column=0, sticky="ew", padx=6, pady=3)

    def _fill_command(self, command: str) -> None:
        self.command_entry.delete(0, "end")
        self.command_entry.insert(0, command)

    def _run_entry_command(self) -> None:
        command = self.command_entry.get().strip()
        if command:
            self._request_permission(command)

    def _request_permission(self, command: str) -> None:
        popup = ctk.CTkToplevel(self)
        popup.title("Safety Permission")
        popup.geometry("560x360")
        popup.minsize(520, 340)
        popup.transient(self)
        popup.grab_set()
        popup.configure(fg_color=self.theme["app"])
        popup.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            popup, text="Allow PromptXD to Run This Command?",
            font=ctk.CTkFont(size=20, weight="bold"), text_color=self.theme["text"]
        ).grid(row=0, column=0, padx=24, pady=(24, 12), sticky="w")
        command_box = ctk.CTkTextbox(
            popup, height=80, corner_radius=12, fg_color=self.theme["input"],
            border_color=self.theme["border"], text_color=self.theme["text"]
        )
        command_box.grid(row=1, column=0, padx=24, pady=8, sticky="ew")
        command_box.insert("1.0", command)
        command_box.configure(state="disabled")
        ctk.CTkLabel(
            popup,
            text="Commands can change system settings or files. Run only commands you understand.",
            text_color=self.theme["muted"], wraplength=500, justify="left"
        ).grid(row=2, column=0, padx=24, pady=(8, 16), sticky="w")
        button_row = ctk.CTkFrame(popup, fg_color="transparent")
        button_row.grid(row=3, column=0, padx=24, pady=(8, 24), sticky="ew")
        button_row.grid_columnconfigure((0, 1, 2), weight=1)
        ctk.CTkButton(
            button_row, text="Allow & Run", fg_color=self.accent, hover_color=self.accent,
            command=lambda: (popup.destroy(), self._execute_command(command))
        ).grid(row=0, column=0, padx=5)
        ctk.CTkButton(
            button_row, text="Run as Admin 🛡️", fg_color=self.accent, hover_color=self.accent,
            command=lambda: (popup.destroy(), self._execute_admin(command))
        ).grid(row=0, column=1, padx=5)
        ctk.CTkButton(
            button_row, text="Cancel", fg_color=self.theme["card"],
            text_color=self.theme["text"], command=popup.destroy
        ).grid(row=0, column=2, padx=5)

    def _execute_admin(self, command: str) -> None:
        try:
            if not hasattr(ctypes, "windll"):
                raise OSError("Administrator elevation is available only on Windows.")
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", "cmd.exe", f'/k "{command}"', None, 1
            )
            self._append_output(f"Requested administrator execution: {command}\n")
        except Exception as exc:
            self._append_output(f"Administrator launch failed: {exc}\n")

    def _execute_command(self, command: str) -> None:
        if self.command_running:
            self._append_output("A command is already running. Please wait.\n")
            return
        self.command_running = True
        self._append_output(f"$ {command}\n")
        thread = threading.Thread(
            target=self._run_command_worker, args=(command,), daemon=True
        )
        thread.start()

    def _run_command_worker(self, command: str) -> None:
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True,
                timeout=120, encoding="utf-8", errors="replace"
            )
            output = (result.stdout or "") + (result.stderr or "")
            if not output:
                output = f"Command finished with exit code {result.returncode}."
            self.after(0, lambda: self._append_output(output + "\n"))
        except subprocess.TimeoutExpired:
            self.after(0, lambda: self._append_output("Command timed out after 120 seconds.\n"))
        except Exception as exc:
            self.after(0, lambda: self._append_output(f"Command failed: {exc}\n"))
        finally:
            self.command_running = False

    def _append_output(self, text: str) -> None:
        self.command_output.configure(state="normal")
        self.command_output.insert("end", text)
        self.command_output.see("end")
        self.command_output.configure(state="disabled")

    def _select_category(self, category: str) -> None:
        self.category_filter = category
        self._render_questions()

    def _on_search_change(self) -> None:
        query = self.search_entry.get()
        if len(query) > 50:
            query = query[:50]
            self.search_entry.delete(50, "end")
        self.search_counter.configure(text=f"{len(query)} / 50")
        self._render_questions()

    def _render_questions(self) -> None:
        query = self.search_entry.get().strip().lower()
        for button in self.question_buttons:
            button.destroy()
        self.question_buttons.clear()
        matches = [
            item for item in QUESTION_DATA
            if (self.category_filter == "All" or item["category"] == self.category_filter)
            and (not query or query in item["question"].lower())
        ]
        for row, item in enumerate(matches):
            button = ctk.CTkButton(
                self.question_list, text=item["question"], height=42, corner_radius=10,
                fg_color=self.theme["input"], hover_color=self.theme["hover"],
                text_color=self.theme["text"], anchor="w",
                command=lambda i=item: self._ask_question(i)
            )
            button.grid(row=row, column=0, sticky="ew", padx=6, pady=3)
            self.question_buttons.append(button)

    def _ask_question(self, item: dict) -> None:
        self.suggested_command = item["command"]
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"\nYou: {item['question']}\n")
        self.chat_box.insert("end", f"Prompt AI: {item['answer']}\n")
        self.chat_box.insert("end", f"Suggested CMD: {item['command']}\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")
        self.use_command_button.configure(state="normal")

    def _use_suggested_command(self) -> None:
        if not self.suggested_command:
            return
        self.command_entry.delete(0, "end")
        self.command_entry.insert(0, self.suggested_command)
        self._show_tab("Smart CMD")
        self.command_entry.focus_set()

    def _set_accent(self, name: str) -> None:
        self.previous_accent = self.accent
        self.accent = ACCENTS[name]
        self._apply_live_theme()

    def _set_mode(self, mode: str) -> None:
        self.previous_theme = self.theme
        self.mode = mode
        ctk.set_appearance_mode(mode)
        self.theme = LIGHT if mode == "Light" else DARK
        self._apply_live_theme()

    def _apply_live_theme(self) -> None:
        self.configure(fg_color=self.theme["app"])
        self.content_container.configure(fg_color=self.theme["app"])
        for tab_name, frame in self.content_frames.items():
            frame.configure(fg_color=self.theme["app"])
        for button in self.nav_buttons.values():
            button.configure(
                fg_color=self.accent if button is self.nav_buttons.get(self.active_tab)
                else self.theme["card"],
                hover_color=self.theme["hover"],
                text_color="#FFFFFF" if button is self.nav_buttons.get(self.active_tab)
                else self.theme["text"]
            )
        for card in self.sidebar_cards:
            card.configure(fg_color=self.theme["card"], border_color=self.theme["border"])
        for bar in self.progress_bars:
            bar.configure(progress_color=self.accent)
        for label in (getattr(self, "cpu_value", None), getattr(self, "ram_value", None),
                      getattr(self, "storage_value", None)):
            if label:
                label.configure(text_color=self.accent)
        self._refresh_theme_widgets(self)

    def _refresh_theme_widgets(self, widget: ctk.CTkBaseClass) -> None:
        for child in widget.winfo_children():
            try:
                if isinstance(child, ctk.CTkFrame):
                    current = child.cget("fg_color")
                    if current == self.previous_theme["app"]:
                        child.configure(fg_color=self.theme["app"])
                    elif current == self.previous_theme["card"]:
                        child.configure(fg_color=self.theme["card"])
                    elif current == self.previous_theme["sidebar"]:
                        child.configure(fg_color=self.theme["sidebar"])
                    if child.cget("border_width") > 0:
                        child.configure(border_color=self.theme["border"])
                elif isinstance(child, ctk.CTkLabel):
                    current = child.cget("text_color")
                    if current == self.previous_theme["text"]:
                        child.configure(text_color=self.theme["text"])
                    elif current == self.previous_theme["muted"]:
                        child.configure(text_color=self.theme["muted"])
                    elif current == self.previous_accent:
                        child.configure(text_color=self.accent)
                elif isinstance(child, ctk.CTkButton):
                    current = child.cget("fg_color")
                    if current == self.previous_accent:
                        child.configure(fg_color=self.accent, hover_color=self.accent)
                elif isinstance(child, ctk.CTkEntry):
                    child.configure(fg_color=self.theme["input"], border_color=self.theme["border"],
                                    text_color=self.theme["text"])
                elif isinstance(child, ctk.CTkTextbox):
                    child.configure(fg_color=self.theme["input"], border_color=self.theme["border"],
                                    text_color=self.theme["text"])
            except (TypeError, ValueError):
                pass
            self._refresh_theme_widgets(child)


if __name__ == "__main__":
    app = PromptXD()
    app.mainloop()
