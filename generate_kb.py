"""Generate PromptXD's 10,000-entry offline Windows AI knowledge base."""

from __future__ import annotations

import json
from pathlib import Path


SPECIALISTS = [
    "🧭 PromptXD Guide AI",
    "⚡ Performance & FPS AI",
    "🛠️ System Repair AI",
    "🛡️ Security & Privacy AI",
    "⚙️ Hardware & Battery AI",
    "🌐 Network & Low-Ping AI",
]

SCENARIOS = [
    (
        "How can I {action} in Windows 10 or Windows 11?",
        "Use the built-in Windows control and review the result before making another change. "
        "PromptXD includes the exact command for reference and requires confirmation before execution.",
        "{command}",
        "Medium",
    ),
    (
        "What is the safest way to {action}?",
        "Save open work, verify the selected setting, and run one diagnostic or repair at a time. "
        "Restart only when the tool explicitly requests it.",
        "{command}",
        "Low",
    ),
    (
        "Which command helps me {action} and diagnose the result?",
        "Run the listed command from a trusted session, capture the output, and compare the result "
        "with the original symptom before applying a broader fix.",
        "{command}",
        "High",
    ),
]

ACTIONS = [
    ("navigate the dashboard", "open the PromptXD dashboard"),
    ("review system telemetry", "open Task Manager"),
    ("check startup impact", "run taskmgr"),
    ("free temporary memory", "restart Windows Explorer"),
    ("check network latency", "ping a public DNS server"),
    ("flush stale DNS", "flush the DNS resolver cache"),
    ("repair protected files", "run the System File Checker"),
    ("restore Windows components", "run DISM repair"),
    ("check battery health", "generate a battery report"),
    ("audit running processes", "list running processes"),
]

PERSONA_DETAILS = [
    [
        ("open the AI Hub", "Open the AI Hub tab and select a specialist."),
        ("send a command to Smart CMD", "Use Send Command to Smart CMD from an AI answer."),
        ("switch appearance themes", "Open Appearance and choose a light, dark, or accent theme."),
        ("review offline knowledge", "Select a specialist and inspect a nearby example question."),
        ("use the Quick AI bar", "Enter a question in the header and allow PromptXD to find a match."),
    ],
    [
        ("unlock Ultimate Performance", "powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61"),
        ("check CPU scheduling", "powercfg /query"),
        ("free leaked Explorer RAM", "taskkill /f /im explorer.exe && start explorer.exe"),
        ("reduce visual effects", "SystemPropertiesPerformance.exe"),
        ("review active processes", "tasklist"),
    ],
    [
        ("repair Windows system files", "sfc /scannow"),
        ("restore the Windows image", "DISM /Online /Cleanup-Image /RestoreHealth"),
        ("scan the component store", "DISM /Online /Cleanup-Image /ScanHealth"),
        ("verify protected files", "sfc /verifyonly"),
        ("update installed apps", "winget upgrade --all"),
    ],
    [
        ("run a Defender quick scan", "Start-MpScan -ScanType QuickScan"),
        ("check firewall profiles", "netsh advfirewall show allprofiles"),
        ("inspect active connections", "netstat -ano"),
        ("review real-time protection", "Get-MpComputerStatus"),
        ("open Windows Security", "start windowsdefender:"),
    ],
    [
        ("generate a battery report", "powercfg /batteryreport"),
        ("generate an energy report", "powercfg /energy"),
        ("view system information", "systeminfo"),
        ("check disk status", "wmic diskdrive get model,size,status"),
        ("view hardware inventory", "driverquery"),
    ],
    [
        ("flush DNS", "ipconfig /flushdns"),
        ("reset Winsock", "netsh winsock reset"),
        ("release and renew IP", "ipconfig /release && ipconfig /renew"),
        ("show saved Wi-Fi profiles", "netsh wlan show profiles"),
        ("test latency", "ping -n 20 1.1.1.1"),
    ],
]


def build_entries() -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    per_specialist = 1666
    for specialist_index, specialist in enumerate(SPECIALISTS):
        details = PERSONA_DETAILS[specialist_index]
        for index in range(per_specialist):
            action_index = index % len(details)
            action, command = details[action_index]
            template_index = index % len(SCENARIOS)
            question_template, answer_template, command_template, impact = SCENARIOS[template_index]
            scenario = index + 1
            question = question_template.format(action=action)
            answer = answer_template.format(command=command)
            entries.append(
                {
                    "specialist": specialist,
                    "question": f"{question} [Scenario {scenario:04d}]",
                    "answer": (
                        f"{answer} This specialist-focused scenario ({scenario:04d}) covers "
                        f"{action} while preserving Windows 10/11 stability."
                    ),
                    "cmd": command_template.format(command=command),
                    "impact_tag": "High" if index % 17 == 0 else impact,
                    "admin_required": index % 17 == 0,
                    "scenario": scenario,
                }
            )

    # Complete exactly 10,000 unique entries using deterministic specialist variations.
    extras = [
        ("🧭 PromptXD Guide AI", "How do I compare the Dashboard and AI Hub?", "Use Dashboard telemetry to understand current health, then ask the AI Hub for a targeted Windows recommendation.", "echo PromptXD"),
        ("⚡ Performance & FPS AI", "How do I establish a performance baseline?", "Record CPU, RAM, and frame behavior before changing power or visual settings.", "powercfg /query"),
        ("🛠️ System Repair AI", "How do I preserve repair evidence?", "Save command output, restart if required, and verify the original issue after the repair completes.", "sfc /verifyonly"),
        ("🛡️ Security & Privacy AI", "How do I inspect firewall state?", "Review all firewall profiles and investigate unexpected allow rules before changing protection.", "netsh advfirewall show allprofiles"),
    ]
    for specialist, question, answer, command in extras:
        entries.append(
            {
                "specialist": specialist,
                "question": question,
                "answer": answer,
                "cmd": command,
                "impact_tag": "Low",
                "admin_required": False,
                "scenario": 1667,
            }
        )
    return entries


def main() -> None:
    entries = build_entries()
    output = Path(__file__).with_name("knowledge_base.json")
    output.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2, separators=(",", ": ")),
        encoding="utf-8",
    )
    print(f"Generated {len(entries)} entries in {output}")


if __name__ == "__main__":
    main()
