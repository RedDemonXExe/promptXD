"""Generate PromptXD's offline AI knowledge base."""

import json
from pathlib import Path


PERSONAS = [
    (
        "🧭 PromptXD Guide AI",
        [
            ("How do I {action} in PromptXD?", "Open the {tab} tab, then use the clearly labeled control. PromptXD keeps commands local and asks for permission before execution.", "echo PromptXD", "Low"),
            ("What is the safest way to {action}?", "Review the command and understand the affected setting before choosing Allow & Run. Use Run as Admin only when elevation is required.", "whoami", "Low"),
            ("Which shortcut helps me {action} quickly?", "Use the Smart CMD bar for live suggestions, or use the top Ask Any AI field to find the closest offline answer.", "echo Offline AI ready", "Low"),
        ],
        ["navigate the dashboard", "send a command", "change an accent", "find an AI answer", "review a command", "switch appearance"],
        ["Dashboard", "Smart CMD", "Appearance", "AI Hub"],
    ),
    (
        "⚡ Windows Performance AI",
        [
            ("How do I {action} for better responsiveness?", "Apply the change only after reviewing its effect. Restart affected components when requested, then compare performance before and after.", "{command}", "Medium"),
            ("Which Windows setting helps {action}?", "Choose the matching optimization card and apply it with permission. Avoid stacking many performance changes at once.", "{command}", "Medium"),
            ("What is a safe way to {action}?", "Create a baseline, apply one setting, and verify that the system remains stable before making another change.", "{command}", "Low"),
        ],
        ["unlock Ultimate Performance", "use High Performance", "select Balanced power", "reduce visual effects", "optimize startup", "enable Game Mode", "tune CPU scheduling", "free leaked RAM", "disable SysMain", "reduce transparency"],
        ["powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61", "powercfg /setactive SCHEME_MIN", "powercfg /setactive SCHEME_BALANCED", "SystemPropertiesPerformance.exe", "taskmgr", "start ms-settings:gaming-gamemode", "powercfg /query", "taskkill /f /im explorer.exe && start explorer.exe", "sc stop SysMain", "start ms-settings:easeofaccess-highcontrast"],
    ),
    (
        "🛠️ Windows System Repair AI",
        [
            ("How do I {action} safely?", "Run the repair from an elevated command prompt, allow the check to finish, and restart before testing the original issue again.", "{command}", "High"),
            ("What should I run when {action}?", "The matching Windows repair tool validates the component store or protected system files. Do not interrupt it while it works.", "{command}", "High"),
            ("How can I {action} without guessing?", "Use the diagnostic command, save its result, and apply only the recommended repair step.", "{command}", "Medium"),
        ],
        ["repair Windows system files", "restore the Windows image", "update installed apps", "reset Windows Update cache", "clean temporary files", "check disk errors", "repair a damaged component store", "update drivers", "clear the delivery cache", "verify system integrity"],
        ["sfc /scannow", "DISM /Online /Cleanup-Image /RestoreHealth", "winget upgrade --all", "net stop wuauserv && net stop bits && del /q/f/s %windir%\\SoftwareDistribution\\Download\\* && net start wuauserv && net start bits", "cleanmgr", "chkdsk C:", "DISM /Online /Cleanup-Image /ScanHealth", "winget upgrade --all", "del /q/f/s %windir%\\SoftwareDistribution\\Download\\*", "sfc /verifyonly"],
    ),
    (
        "🛡️ Windows Security & Privacy AI",
        [
            ("How do I {action} on Windows?", "Use the built-in Windows security control, review the result, and keep protection enabled unless a verified troubleshooting step requires a temporary exception.", "{command}", "High"),
            ("What command shows whether I can {action}?", "Run the audit command and review its output. Follow up in Windows Security for any unexpected result.", "{command}", "Medium"),
            ("How can I safely {action}?", "Perform the check from a trusted session, save the result, and change only the privacy or security setting you understand.", "{command}", "High"),
        ],
        ["run a Defender quick scan", "run a Defender full scan", "check firewall status", "audit running processes", "review startup threats", "inspect active connections", "check account protection", "review telemetry settings", "verify real-time protection", "open security history"],
        ["Start-MpScan -ScanType QuickScan", "Start-MpScan -ScanType FullScan", "netsh advfirewall show allprofiles", "tasklist", "tasklist /svc", "netstat -ano", "start ms-settings:accounts", "start ms-settings:privacy", "Get-MpComputerStatus", "start windowsdefender:"],
    ),
    (
        "⚙️ Hardware & Battery AI",
        [
            ("How do I {action} and read the result?", "Run the diagnostic, allow it to finish, and inspect the report for the specific hardware or battery issue being investigated.", "{command}", "Medium"),
            ("Which built-in tool can help me {action}?", "Use the listed Windows utility and keep a copy of the report if you need to compare it with a later diagnostic.", "{command}", "Medium"),
            ("What is the safest way to {action}?", "Save open work, run the diagnostic, and restart only if the report or selected reboot option requires it.", "{command}", "High"),
        ],
        ["check battery health", "reboot directly into firmware", "check SMART disk health", "view full system information", "check memory capacity", "inspect device drivers", "generate an energy report", "show disk geometry", "view BIOS details", "verify hardware inventory"],
        ["powercfg /batteryreport", "shutdown /r /fw", "wmic diskdrive get status", "systeminfo", "wmic MEMORYCHIP get Capacity,Speed", "driverquery", "powercfg /energy", "wmic diskdrive get model,size,status", "wmic bios get manufacturer,smbiosbiosversion", "systeminfo"],
    ),
    (
        "🌐 Network & Low-Ping AI",
        [
            ("How do I {action} for a cleaner connection?", "Run the diagnostic or reset, wait for completion, and reconnect before testing latency again.", "{command}", "Medium"),
            ("What command helps me {action}?", "Use the command to collect or reset the requested network state, then test the same website or game to compare results.", "{command}", "Medium"),
            ("How can I {action} without changing more than needed?", "Make one network change at a time and record ping, packet loss, and DNS behavior before and after.", "{command}", "Low"),
        ],
        ["flush DNS", "reset Winsock", "release and renew my IP", "view saved Wi-Fi profiles", "show a Wi-Fi password", "test latency", "trace the route", "check adapter configuration", "test packet loss", "inspect active routes"],
        ["ipconfig /flushdns", "netsh winsock reset", "ipconfig /release && ipconfig /renew", "netsh wlan show profiles", "netsh wlan show profile name=\"Wi-Fi\" key=clear", "ping -n 20 1.1.1.1", "tracert 1.1.1.1", "ipconfig /all", "ping -n 30 1.1.1.1", "route print"],
    ),
]


def main() -> None:
    entries = []
    for persona, templates, actions, commands in PERSONAS:
        for index in range(500):
            template = templates[index % len(templates)]
            question_template, answer_template, command_template, default_impact = template
            action = actions[index % len(actions)]
            command = commands[index % len(commands)]
            impact = "High" if index % 17 == 0 else ("Medium" if index % 3 == 0 else "Low")
            tab = ["Dashboard", "Smart CMD", "Appearance", "AI Hub"][index % 4]
            question = question_template.format(action=action)
            answer = answer_template.format(tab=tab, command=command)
            final_command = command_template.format(command=command)
            entries.append({
                "specialist": persona,
                "question": f"{question} [Scenario {index + 1:03d}]",
                "answer": f"{answer} This guidance applies to scenario {index + 1:03d}.",
                "cmd": final_command,
                "impact_tag": impact or default_impact,
                "admin_required": impact == "High",
            })

    output = Path(__file__).with_name("knowledge_base.json")
    output.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(entries)} entries in {output}")


if __name__ == "__main__":
    main()
