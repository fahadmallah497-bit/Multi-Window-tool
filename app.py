# NINJA DEVICE TOOLKIT
# Version 1.0.0

import os
import sys
import queue
import shutil
import threading
import subprocess
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
from serial.tools import list_ports


APP_NAME = "NINJA DEVICE TOOLKIT"
APP_VERSION = "1.0.0"

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def resource_path(*parts):
    base = Path(
        getattr(
            sys,
            "_MEIPASS",
            Path(__file__).resolve().parent
        )
    )
    return base.joinpath(*parts)


def app_directory():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


def run_command(args, timeout=20):
    return subprocess.run(
        args,
        capture_output=True,
        text=True,
        timeout=timeout,
        creationflags=CREATE_NO_WINDOW
    )


class NinjaToolkit(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(APP_NAME)
        self.geometry("1100x750")
        self.minsize(900, 600)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.events = queue.Queue()

        self.adb = self.find_tool("adb.exe", "adb")
        self.fastboot = self.find_tool(
            "fastboot.exe", "fastboot"
        )

        self.create_ui()

        self.after(100, self.process_events)
        self.after(1000, self.update_clock)

        self.log("NINJA DEVICE TOOLKIT started.")
        self.log("Use only authorized servicing workflows.")

    def find_tool(self, windows_name, unix_name):

        paths = [
            app_directory() / "platform-tools" / windows_name,
            resource_path("platform-tools", windows_name)
        ]

        for path in paths:
            if path.is_file():
                return str(path)

        return shutil.which(unix_name)

    def create_ui(self):

        header = ctk.CTkFrame(
            self,
            fg_color="#10243A",
            height=85,
            corner_radius=0
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="NINJA DEVICE TOOLKIT",
            font=("Arial", 25, "bold"),
            text_color="white"
        ).pack(side="left", padx=25)

        ctk.CTkLabel(
            header,
            text="PROFESSIONAL SERVICING DASHBOARD",
            text_color="#56C2FF"
        ).pack(side="right", padx=25)

        self.tabs = ctk.CTkTabview(self)

        self.tabs.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=12
        )

        for tab in [
            "ADB & Fastboot",
            "MediaTek",
            "SPD / Spreadtrum",
            "Logs & SDK"
        ]:
            self.tabs.add(tab)

        self.create_adb_tab()
        self.create_mtk_tab()
        self.create_spd_tab()
        self.create_logs_tab()

        footer = ctk.CTkFrame(
            self,
            fg_color="#DCE7F2",
            height=35
        )
        footer.pack(fill="x", padx=15, pady=8)

        self.status = ctk.CTkLabel(
            footer,
            text="● READY",
            text_color="green"
        )
        self.status.pack(side="left", padx=10)

        self.clock = ctk.CTkLabel(footer, text="")
        self.clock.pack(side="right", padx=10)

    def button(self, parent, text, command):

        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            height=35,
            fg_color="#1769AA",
            hover_color="#12598F"
        )

    def create_adb_tab(self):

        tab = self.tabs.tab("ADB & Fastboot")

        ctk.CTkLabel(
            tab,
            text="ADB & FASTBOOT CONTROL",
            font=("Arial", 20, "bold")
        ).pack(pady=12)

        self.adb_status = ctk.CTkLabel(
            tab,
            text="ADB: Not checked"
        )
        self.adb_status.pack(pady=5)

        self.fb_status = ctk.CTkLabel(
            tab,
            text="Fastboot: Not checked"
        )
        self.fb_status.pack(pady=5)

        self.button(
            tab,
            "CHECK DEVICES",
            self.check_devices
        ).pack(pady=8)

        self.device_info = ctk.CTkTextbox(
            tab,
            height=150
        )
        self.device_info.pack(
            fill="x",
            padx=15,
            pady=10
        )

        actions = [
            ("Reboot Normal", "normal"),
            ("Recovery", "recovery"),
            ("Bootloader", "bootloader")
        ]

        for label, mode in actions:
            self.button(
                tab,
                label,
                lambda m=mode: self.reboot(m)
            ).pack(pady=4)

        self.button(
            tab,
            "INSTALL APK",
            self.install_apk
        ).pack(pady=5)

        self.button(
            tab,
            "RECOVERY SIDELOAD",
            self.sideload
        ).pack(pady=5)

        ctk.CTkLabel(
            tab,
            text="FRP / MDM bypass and lock-screen credential extraction are not supported.",
            text_color="#B83232"
        ).pack(pady=10)

    def create_mtk_tab(self):

        tab = self.tabs.tab("MediaTek")

        ctk.CTkLabel(
            tab,
            text="MEDIATEK USB / COM PORT",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        self.mtk_output = ctk.CTkTextbox(
            tab,
            height=200
        )
        self.mtk_output.pack(
            fill="x",
            padx=15,
            pady=10
        )

        self.button(
            tab,
            "SCAN USB / COM PORTS",
            self.scan_ports
        ).pack(pady=8)

        self.tool_entry = ctk.CTkEntry(
            tab,
            placeholder_text="Local authorized tool path"
        )
        self.tool_entry.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.button(
            tab,
            "BROWSE EXE",
            self.browse_tool
        ).pack(pady=5)

        self.button(
            tab,
            "LAUNCH LOCAL TOOL",
            self.launch_tool
        ).pack(pady=5)

        ctk.CTkLabel(
            tab,
            text="Requires authorized local tools and correct drivers.",
            text_color="#B83232"
        ).pack(pady=10)

    def create_spd_tab(self):

        tab = self.tabs.tab("SPD / Spreadtrum")

        ctk.CTkLabel(
            tab,
            text="SPD / SPREADTRUM DIAGNOSTICS",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        self.spd_output = ctk.CTkTextbox(
            tab,
            height=180
        )
        self.spd_output.pack(
            fill="x",
            padx=15,
            pady=10
        )

        self.button(
            tab,
            "REFRESH COM PORTS",
            self.scan_ports
        ).pack(pady=10)

        checklist = [
            "Check USB data cable",
            "Check Windows Device Manager",
            "Verify OEM drivers",
            "Use authorized service procedure",
            "Never disconnect during servicing"
        ]

        for item in checklist:
            ctk.CTkLabel(
                tab,
                text="✓ " + item
            ).pack(anchor="w", padx=25, pady=4)

    def create_logs_tab(self):

        tab = self.tabs.tab("Logs & SDK")

        ctk.CTkLabel(
            tab,
            text="PLATFORM TOOLS STATUS",
            font=("Arial", 20, "bold")
        ).pack(pady=10)

        self.sdk_label = ctk.CTkLabel(
            tab,
            text=""
        )
        self.sdk_label.pack(pady=5)

        self.button(
            tab,
            "VERIFY SDK",
            self.verify_sdk
        ).pack(pady=5)

        ctk.CTkLabel(
            tab,
            text="LIVE CONSOLE LOG",
            font=("Arial", 17, "bold")
        ).pack(pady=10)

        self.console = ctk.CTkTextbox(
            tab,
            height=280,
            fg_color="#0D1B2A",
            text_color="#D7E7F7",
            font=("Consolas", 11)
        )
        self.console.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=8
        )

        self.button(
            tab,
            "SAVE LOG",
            self.save_log
        ).pack(pady=4)

        self.button(
            tab,
            "CLEAR LOG",
            self.clear_log
        ).pack(pady=4)

        self.verify_sdk()

    def log(self, message):

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        self.events.put(
            ("log", f"[{timestamp}] {message}")
        )

    def set_status(self, text, color="green"):

        self.events.put(("status", text, color))

    def process_events(self):

        try:
            while True:

                event = self.events.get_nowait()
                kind = event[0]

                if kind == "log":
                    self.console.insert(
                        "end", event[1] + "\n"
                    )
                    self.console.see("end")

                elif kind == "status":
                    self.status.configure(
                        text="● " + event[1],
                        text_color=event[2]
                    )

                elif kind == "info":
                    self.device_info.delete("1.0", "end")
                    self.device_info.insert("1.0", event[1])

                elif kind == "adb":
                    self.adb_status.configure(
                        text=event[1]
                    )
                    self.fb_status.configure(
                        text=event[2]
                    )

                elif kind == "ports":
                    self.mtk_output.delete("1.0", "end")
                    self.mtk_output.insert("1.0", event[1])

                    self.spd_output.delete("1.0", "end")
                    self.spd_output.insert("1.0", event[1])

        except queue.Empty:
            pass

        self.after(100, self.process_events)

    def worker(self, name, function):

        def task():

            self.set_status(name, "#A36A12")

            try:
                function()
                self.set_status("READY")

            except subprocess.TimeoutExpired:
                self.log(name + ": Command timed out.")
                self.set_status("TIMEOUT", "red")

            except Exception as error:
                self.log(f"{name}: ERROR: {error}")
                self.set_status("ERROR", "red")

        threading.Thread(
            target=task,
            daemon=True
        ).start()

    def adb_command(self, *args, timeout=20):

        if not self.adb:
            raise FileNotFoundError("ADB not found.")

        return run_command(
            [self.adb, *map(str, args)],
            timeout
        )

    def fastboot_command(self, *args):

        if not self.fastboot:
            raise FileNotFoundError("Fastboot not found.")

        return run_command(
            [self.fastboot, *map(str, args)]
        )

    def check_devices(self):

        def task():

            adb = self.adb_command("devices", "-l")

            fb = (
                self.fastboot_command("devices")
                if self.fastboot else None
            )

            self.log("ADB OUTPUT:\n" + adb.stdout)

            if fb:
                self.log("FASTBOOT OUTPUT:\n" + fb.stdout)

            adb_found = any(
                line.split()[1:2] == ["device"]
                for line in adb.stdout.splitlines()[1:]
                if line.split()
            )

            fb_found = bool(
                fb and fb.stdout.strip()
            )

            self.events.put((
                "adb",
                "ADB: Device detected" if adb_found
                else "ADB: No authorized device",

                "Fastboot: Device detected" if fb_found
                else "Fastboot: No device"
            ))

            if adb_found:
                self.query_device()

        self.worker("Checking devices", task)

    def query_device(self):

        properties = {
            "Model": "ro.product.model",
            "Brand": "ro.product.brand",
            "Manufacturer": "ro.product.manufacturer",
            "Android": "ro.build.version.release",
            "Security patch": "ro.build.version.security_patch"
        }

        output = []

        for name, prop in properties.items():

            result = self.adb_command(
                "shell",
                "getprop",
                prop
            )

            value = result.stdout.strip() or "Unavailable"

            output.append(
                f"{name}: {value}"
            )

        battery = self.adb_command(
            "shell",
            "dumpsys",
            "battery"
        )

        output.append(
            "\nBATTERY:\n" +
            (battery.stdout.strip() or "Unavailable")
        )

        self.events.put(
            ("info", "\n".join(output))
        )

    def reboot(self, mode):

        def task():

            args = ["reboot"]

            if mode != "normal":
                args.append(mode)

            result = self.adb_command(*args)

            self.log(
                f"Reboot {mode}: {result.stdout} {result.stderr}"
            )

        self.worker("Rebooting device", task)

    def install_apk(self):

        path = filedialog.askopenfilename(
            filetypes=[("APK files", "*.apk")]
        )

        if not path:
            return

        def task():

            result = self.adb_command(
                "install", "-r", path,
                timeout=120
            )

            self.log(
                f"APK install exit {result.returncode}\n"
                f"{result.stdout}{result.stderr}"
            )

        self.worker("Installing APK", task)

    def sideload(self):

        path = filedialog.askopenfilename(
            filetypes=[("ZIP files", "*.zip")]
        )

        if not path:
            return

        if not messagebox.askyesno(
            "Recovery Sideload",
            "Continue only with an authorized recovery package?"
        ):
            return

        def task():

            result = self.adb_command(
                "sideload", path,
                timeout=600
            )

            self.log(
                f"Sideload exit {result.returncode}\n"
                f"{result.stdout}{result.stderr}"
            )

        self.worker("Recovery sideload", task)

    def scan_ports(self):

        def task():

            ports = list(list_ports.comports())

            if not ports:
                output = "No COM ports detected."

            else:
                output = "\n".join(
                    f"{p.device} | {p.description} | {p.hwid}"
                    for p in ports
                )

            self.events.put(("ports", output))
            self.log("COM scan completed: " + output)

        self.worker("Scanning ports", task)

    def browse_tool(self):

        path = filedialog.askopenfilename(
            filetypes=[("EXE files", "*.exe")]
        )

        if path:
            self.tool_entry.delete(0, "end")
            self.tool_entry.insert(0, path)

    def launch_tool(self):

        path = self.tool_entry.get().strip()

        if not path or not Path(path).is_file():
            messagebox.showerror(
                "Error", "Select a valid local EXE."
            )
            return

        if not messagebox.askyesno(
            "Authorized use",
            "Launch this local service utility?"
        ):
            return

        try:
            subprocess.Popen(
                [path],
                cwd=str(Path(path).parent),
                creationflags=CREATE_NO_WINDOW
            )
            self.log("Local utility launched: " + path)

        except Exception as error:
            self.log(str(error))

    def verify_sdk(self):

        self.sdk_label.configure(
            text=(
                f"ADB: {self.adb or 'MISSING'}\n"
                f"Fastboot: {self.fastboot or 'MISSING'}"
            )
        )

        self.log("SDK paths verified.")

    def save_log(self):

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")]
        )

        if path:
            Path(path).write_text(
                self.console.get("1.0", "end"),
                encoding="utf-8"
            )
            self.log("Log exported.")

    def clear_log(self):

        self.console.delete("1.0", "end")
        self.log("Log cleared.")

    def update_clock(self):

        self.clock.configure(
            text=datetime.now().strftime(
                "%d-%m-%Y  %H:%M:%S"
            )
        )

        self.after(1000, self.update_clock)


if __name__ == "__main__":
    app = NinjaToolkit()
    app.mainloop()
