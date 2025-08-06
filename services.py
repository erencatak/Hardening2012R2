# services.py - Business Services
"""
Business logic services for network scanning, WinRM operations, etc.
"""

import subprocess
import threading
import socket
import re
from typing import List, Callable, Optional
from abc import ABC, abstractmethod

import winrm

from models import NetworkDevice, OSType, ConnectionConfig, HardeningTask, TaskState, TaskConfiguration
from config import NETWORK_SCAN_TIMEOUT, PING_TIMEOUT, MAX_DEVICES, COMMON_IPS
from logger import app_logger


class NetworkScannerInterface(ABC):
    """Interface for network scanning services"""
    
    @abstractmethod
    def scan_network(self, callback: Callable[[List[NetworkDevice]], None]) -> None:
        """Scan network asynchronously and call callback with results"""
        pass


class WinRMInterface(ABC):
    """Interface for WinRM operations"""
    
    @abstractmethod
    def test_connection(self, config: ConnectionConfig) -> tuple[bool, str]:
        """Test WinRM connection"""
        pass
    
    @abstractmethod
    def execute_command(self, config: ConnectionConfig, command: str) -> tuple[bool, str]:
        """Execute command via WinRM"""
        pass


class NetworkScanner(NetworkScannerInterface):
    """Concrete implementation of network scanner"""
    
    def scan_network(self, callback: Callable[[List[NetworkDevice]], None]) -> None:
        """Scan network asynchronously"""
        def scan_worker():
            devices = self._discover_devices()
            callback(devices)
        
        thread = threading.Thread(target=scan_worker, daemon=True)
        thread.start()
    
    def _discover_devices(self) -> List[NetworkDevice]:
        """Discover network devices using ARP and ping"""
        devices = []
        
        try:
            print("Network taraması başlıyor...")
            
            # ARP tablosundan cihazları bul
            arp_devices = self._scan_arp_table()
            devices.extend(arp_devices)
            
            # Yeterli cihaz bulunamadıysa ping taraması yap
            if len(devices) < 3:
                ping_devices = self._scan_with_ping()
                devices.extend(ping_devices)
            
            # Duplicates'i kaldır
            devices = self._remove_duplicates(devices)
            
        except Exception as e:
            print(f"Network tarama hatası: {e}")
            devices = self._get_default_devices()
        
        if not devices:
            devices = self._get_default_devices()
        
        print(f"Toplam {len(devices)} cihaz bulundu.")
        return devices[:MAX_DEVICES]
    
    def _scan_arp_table(self) -> List[NetworkDevice]:
        """Scan ARP table for devices"""
        devices = []
        try:
            result = subprocess.run(['arp', '-a'], capture_output=True, text=True, timeout=NETWORK_SCAN_TIMEOUT)
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines:
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        ip = ip_match.group(1)
                        if self._is_valid_ip(ip):
                            os_type = self._detect_os(ip)
                            devices.append(NetworkDevice(ip=ip, os_type=os_type))
                            print(f"ARP'dan bulunan cihaz: {ip} - {os_type.value}")
        except Exception as e:
            print(f"ARP tarama hatası: {e}")
        
        return devices
    
    def _scan_with_ping(self) -> List[NetworkDevice]:
        """Scan network using ping"""
        devices = []
        try:
            print("Ping taraması başlıyor...")
            network_base = self._get_network_base()
            
            for i in COMMON_IPS:
                ip = f"{network_base}{i}"
                if self._ping_host(ip):
                    os_type = self._detect_os(ip)
                    devices.append(NetworkDevice(ip=ip, os_type=os_type))
                    print(f"Ping ile bulunan cihaz: {ip} - {os_type.value}")
                    if len(devices) >= 10:
                        break
        except Exception as e:
            print(f"Ping tarama hatası: {e}")
        
        return devices
    
    def _get_network_base(self) -> str:
        """Get network base from local IP"""
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            return '.'.join(local_ip.split('.')[:-1]) + '.'
        except:
            return "192.168.1."
    
    def _is_valid_ip(self, ip: str) -> bool:
        """Check if IP is valid for scanning"""
        return (not ip.startswith('127.') and 
                not ip.endswith('.255') and 
                not ip.startswith('169.254'))
    
    def _ping_host(self, ip: str) -> bool:
        """Ping a host to check if it's alive"""
        try:
            result = subprocess.run(['ping', '-n', '1', '-w', '1000', ip], 
                                  capture_output=True, text=True, timeout=PING_TIMEOUT)
            return result.returncode == 0
        except:
            return False
    
    def _detect_os(self, ip: str) -> OSType:
        """Detect operating system from ping TTL"""
        try:
            result = subprocess.run(['ping', '-n', '1', ip], 
                                  capture_output=True, text=True, timeout=3)
            if result.returncode == 0:
                stdout = result.stdout
                if 'TTL=64' in stdout:
                    return OSType.LINUX
                elif 'TTL=128' in stdout:
                    return OSType.WINDOWS
                elif 'TTL=255' in stdout:
                    return OSType.ROUTER
        except:
            pass
        return OSType.UNKNOWN
    
    def _remove_duplicates(self, devices: List[NetworkDevice]) -> List[NetworkDevice]:
        """Remove duplicate devices based on IP"""
        seen_ips = set()
        unique_devices = []
        for device in devices:
            if device.ip not in seen_ips:
                seen_ips.add(device.ip)
                unique_devices.append(device)
        return unique_devices
    
    def _get_default_devices(self) -> List[NetworkDevice]:
        """Get default devices when scanning fails"""
        return [
            NetworkDevice(ip="192.168.1.1", os_type=OSType.ROUTER),
            NetworkDevice(ip="192.168.1.10", os_type=OSType.WINDOWS),
            NetworkDevice(ip="10.0.0.1", os_type=OSType.ROUTER)
        ]


class WinRMService(WinRMInterface):
    """Concrete implementation of WinRM service"""
    
    def test_connection(self, config: ConnectionConfig) -> tuple[bool, str]:
        """Test WinRM connection"""
        return self._execute_winrm_command(config, 'whoami', is_test=True)
    
    def execute_command(self, config: ConnectionConfig, command: str) -> tuple[bool, str]:
        """Execute command via WinRM"""
        return self._execute_winrm_command(config, command, is_test=False)
    
    def get_administrator_account_name(self, config: ConnectionConfig) -> tuple[bool, str]:
        """Get current Administrator account name (even if renamed)"""
        # PowerShell command to find Administrator account by SID
        command = 'Get-WmiObject -Class Win32_UserAccount -Filter "LocalAccount=True AND SID LIKE \'%-500\'" | Select-Object -ExpandProperty Name'
        
        success, output = self._execute_winrm_command(config, command, is_test=False)
        
        if success and output.strip():
            admin_name = output.strip()
            app_logger.log_info(f"Administrator hesabı tespit edildi: {admin_name}")
            return True, admin_name
        else:
            app_logger.log_warning("Administrator hesabı tespit edilemedi", f"Output: {output}")
            return False, "Administrator"  # Fallback to default name
    
    def _execute_winrm_command(self, config: ConnectionConfig, command: str, is_test: bool = False) -> tuple[bool, str]:
        """Execute WinRM command with multiple authentication strategies"""
        server_ip = config.get_server_ip()
        
        # Try different authentication methods in order of preference
        auth_strategies = [
            # Strategy 1: Basic authentication with HTTP
            {
                'endpoint': f'http://{server_ip}:5985/wsman',
                'auth': (config.username, config.password),
                'transport': 'basic'
            },
            # Strategy 2: NTLM authentication with HTTP
            {
                'endpoint': f'http://{server_ip}:5985/wsman',
                'auth': (config.username, config.password),
                'transport': 'ntlm'
            },
            # Strategy 3: Basic authentication without explicit endpoint
            {
                'endpoint': server_ip,
                'auth': (config.username, config.password),
                'transport': 'basic'
            },
            # Strategy 4: NTLM authentication without explicit endpoint
            {
                'endpoint': server_ip,
                'auth': (config.username, config.password),
                'transport': 'ntlm'
            }
        ]
        
        last_error = None
        
        for i, strategy in enumerate(auth_strategies):
            try:
                app_logger.log_info(f"WinRM authentication strategy {i+1}/{len(auth_strategies)}", 
                                  f"Transport: {strategy['transport']}, Endpoint: {strategy['endpoint']}")
                
                session = winrm.Session(strategy['endpoint'], 
                                      auth=strategy['auth'], 
                                      transport=strategy['transport'])
                
                # Execute command based on type
                if command.lower().startswith('cmd'):
                    clean_command = command[3:].strip() if len(command) > 3 else ''
                    result = session.run_cmd(clean_command or 'echo')
                else:
                    result = session.run_ps(command)
                
                # Check result
                if result.status_code == 0:
                    output = self._decode_output(result.std_out)
                    if is_test:
                        app_logger.log_info(f"WinRM bağlantı başarılı - Strategy {i+1}", 
                                          f"User: {output.strip() if output else 'Unknown'}")
                        return True, f"Bağlandı: {output.strip()}" if output else "Bağlantı başarılı"
                    else:
                        return True, output
                else:
                    error = self._decode_output(result.std_err)
                    last_error = f"Command failed with status {result.status_code}: {error}"
                    app_logger.log_warning(f"WinRM command failed - Strategy {i+1}", last_error)
                    
            except Exception as e:
                last_error = str(e)
                app_logger.log_warning(f"WinRM strategy {i+1} failed", f"Error: {last_error}")
                continue
        
        # All strategies failed
        app_logger.log_error("All WinRM authentication strategies failed", 
                           Exception(last_error or "Unknown error"))
        
        if is_test:
            return False, f"Bağlanamadı: {last_error or 'Kimlik doğrulama başarısız'}"
        else:
            return False, f"HATA: {last_error or 'Komut çalıştırılamadı'}"
    
    def _decode_output(self, data: bytes) -> str:
        """Decode output bytes with multiple encoding attempts"""
        if not data:
            return ""
        
        # Try different encodings in order of preference
        encodings = ['utf-8', 'cp1254', 'iso-8859-9', 'windows-1254', 'latin1']
        
        for encoding in encodings:
            try:
                return data.decode(encoding)
            except (UnicodeDecodeError, UnicodeError):
                continue
        
        # If all encodings fail, use utf-8 with error replacement
        return data.decode('utf-8', errors='replace')


class HardeningService:
    """Service for executing hardening tasks"""
    
    def __init__(self, winrm_service: WinRMInterface):
        self.winrm_service = winrm_service
        self.progress_callback = None
    
    def set_progress_callback(self, callback):
        """Set callback for progress updates"""
        self.progress_callback = callback
    
    def execute_hardening_tasks(self, config: ConnectionConfig, 
                               tasks: List[HardeningTask], 
                               task_config: TaskConfiguration) -> str:
        """Execute hardening tasks based on configuration"""
        output = ""
        total_tasks = sum(1 for i in range(len(tasks)) if task_config.is_task_enabled(i))
        completed_tasks = 0
        
        # Get current Administrator account name for rename operation
        current_admin_name = None
        admin_rename_task_index = None
        
        # Find Administrator rename task and get current admin name
        for i, task in enumerate(tasks):
            if "Administrator'ı yeniden adlandır" in task.name and task_config.is_task_enabled(i):
                admin_rename_task_index = i
                if self.progress_callback:
                    self.progress_callback("Administrator hesabı tespit ediliyor...")
                
                success, current_name = self.winrm_service.get_administrator_account_name(config)
                if success:
                    current_admin_name = current_name
                    app_logger.log_info(f"Mevcut Administrator hesabı: {current_admin_name}")
                    if self.progress_callback:
                        self.progress_callback(f"Administrator hesabı bulundu: {current_admin_name}")
                else:
                    app_logger.log_warning("Administrator hesabı tespit edilemedi, varsayılan kullanılacak")
                    current_admin_name = "Administrator"
                break
        
        for i, task in enumerate(tasks):
            try:
                if task_config.is_task_enabled(i):
                    state = TaskState.ACTIVE
                    kwargs = {}
                    
                    # Special handling for admin rename task
                    if "Administrator'ı yeniden adlandır" in task.name:
                        kwargs['new_name'] = task_config.get_admin_name()
                        kwargs['current_name'] = current_admin_name or "Administrator"
                else:
                    state = TaskState.PASSIVE
                    kwargs = {}
                
                # Skip disabled tasks
                if not task_config.is_task_enabled(i):
                    continue
                
                # Notify progress
                completed_tasks += 1
                if self.progress_callback:
                    self.progress_callback(f"{task.name} uygulanıyor... ({completed_tasks}/{total_tasks})")
                
                command = task.get_command(state, **kwargs)
                app_logger.log_info(f"Hardening task çalıştırılıyor: {task.name}")
                
                success, result = self.winrm_service.execute_command(config, command)
                
                if success:
                    output += f"{task.name}: BAŞARILI\n"
                    app_logger.log_info(f"Hardening task başarılı: {task.name}")
                    
                    # Notify successful completion
                    if self.progress_callback:
                        self.progress_callback(f"✓ {task.name} tamamlandı")
                else:
                    output += f"{task.name}: HATA\n"
                    app_logger.log_hardening_error(task.name, Exception(result))
                    
                    # Notify error
                    if self.progress_callback:
                        self.progress_callback(f"✗ {task.name} başarısız")
                
            except Exception as e:
                output += f"{task.name}: HATA\n"
                app_logger.log_hardening_error(task.name, e)
                
                # Notify error
                if self.progress_callback:
                    self.progress_callback(f"✗ {task.name} hata")
        
        return output
