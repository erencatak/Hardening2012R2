# config.py - Configuration and Constants
"""
Application configuration and constants
"""

import customtkinter as ctk
import platform

# Default connection settings
DEFAULT_SERVER = "192.168.1.10"
DEFAULT_USERNAME = "Administrator"
DEFAULT_PASSWORD = "Parolan123!"

# Network scanning settings
NETWORK_SCAN_TIMEOUT = 10
PING_TIMEOUT = 2
MAX_DEVICES = 20
COMMON_IPS = [1, 10, 100, 101, 102, 110, 200, 254]

# UI Settings
WINDOW_TITLE = "AD Hardening Tool (Ubuntu → 2012R2)"
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 600

# Dynamic color themes based on system appearance
LIGHT_THEME_COLORS = {
    "success": "#4CAF50",
    "success_hover": "#45A049", 
    "warning": "#FF9800",
    "warning_hover": "#F57C00",
    "primary": "#2196F3",
    "primary_hover": "#1E88E5",
    "background": "white",
    "frame_bg": "white",
    "text_primary": "black",
    "text_secondary": "gray",
    "canvas_bg": "white"
}

DARK_THEME_COLORS = {
    "success": "#4CAF50",
    "success_hover": "#45A049",
    "warning": "#FF9800", 
    "warning_hover": "#F57C00",
    "primary": "#2196F3",
    "primary_hover": "#1E88E5",
    "background": "#2b2b2b",
    "frame_bg": "#3c3c3c",
    "text_primary": "white",
    "text_secondary": "#cccccc",
    "canvas_bg": "#3c3c3c"
}

# Default to light theme colors for backward compatibility
COLORS = LIGHT_THEME_COLORS.copy()

def detect_system_theme():
    """Detect system theme preference"""
    try:
        # Get CustomTkinter's appearance mode
        appearance_mode = ctk.get_appearance_mode()
        return appearance_mode.lower()
    except:
        # Fallback: Check OS and default accordingly
        system = platform.system().lower()
        if system == "linux":
            return "dark"  # Ubuntu typically uses dark theme
        else:
            return "light"  # Windows typically uses light theme

def get_theme_colors(theme_mode=None):
    """Get colors based on theme mode"""
    if theme_mode is None:
        theme_mode = detect_system_theme()
    
    if theme_mode == "dark":
        return DARK_THEME_COLORS.copy()
    else:
        return LIGHT_THEME_COLORS.copy()

def update_colors():
    """Update global COLORS based on current theme"""
    global COLORS
    COLORS = get_theme_colors()
    return COLORS

# Hardening tasks configuration
HARDENING_TASKS = [
    ("Guest hesabını devre dışı bırak", {
        "Aktif": 'net user Guest /active:no',
        "Pasif": 'net user Guest /active:yes'
    }),
    ("RDP'yi devre dışı bırak", {
        "Aktif": 'Set-ItemProperty -Path "HKLM:\\System\\CurrentControlSet\\Control\\Terminal Server" -Name "fDenyTSConnections" -Value 1',
        "Pasif": 'Set-ItemProperty -Path "HKLM:\\System\\CurrentControlSet\\Control\\Terminal Server" -Name "fDenyTSConnections" -Value 0'
    }),
    ("SMBv1'i devre dışı bırak", {
        "Aktif": 'Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force',
        "Pasif": 'Set-SmbServerConfiguration -EnableSMB1Protocol $true -Force'
    }),
    ("Firewall'u aktif et", {
        "Aktif": 'Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True',
        "Pasif": 'Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False'
    }),
    ("Autoplay devre dışı", {
        "Aktif": 'if (!(Test-Path "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer")) { New-Item -Path "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer" -Force }; Set-ItemProperty -Path "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer" -Name "NoDriveTypeAutoRun" -Value 255',
        "Pasif": 'Set-ItemProperty -Path "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer" -Name "NoDriveTypeAutoRun" -Value 0'
    }),
    ("Script çalıştırmayı engelle", {
        "Aktif": 'Set-ExecutionPolicy Restricted -Force',
        "Pasif": 'Set-ExecutionPolicy Unrestricted -Force'
    }),
    ("Administrator'ı yeniden adlandır", {
        "Aktif": 'wmic useraccount where "Name=\'{current_name}\'" call Rename Name="{new_name}"',
        "Pasif": 'wmic useraccount where "Name=\'{new_name}\'" call Rename Name="Administrator"'
    }),
    ("5 defa yanlış parola → Kilitlenme", {
        "Aktif": 'net accounts /lockoutthreshold:5',
        "Pasif": 'net accounts /lockoutthreshold:0'
    }),
    ("LM Hash devre dışı", {
        "Aktif": 'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Lsa" /v NoLMHash /t REG_DWORD /d 1 /f',
        "Pasif": 'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Lsa" /v NoLMHash /t REG_DWORD /d 0 /f'
    }),
    ("Anonim paylaşımları kapat", {
        "Aktif": 'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Services\\LanmanServer\\Parameters" /v NullSessionShares /t REG_MULTI_SZ /f',
        "Pasif": 'reg delete "HKLM\\SYSTEM\\CurrentControlSet\\Services\\LanmanServer\\Parameters" /v NullSessionShares /f'
    }),
]
