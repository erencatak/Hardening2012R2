# Sorun Giderme Kılavuzu

Bu doküman AD Hardening Tool kullanırken karşılaşabileceğiniz yaygın sorunları ve çözümlerini içerir.

## 🔧 Yaygın Sorunlar ve Çözümleri

### 1. Kurulum Sorunları

#### Python Modülü Bulunamıyor

**Sorun:**
```bash
ModuleNotFoundError: No module named 'customtkinter'
ModuleNotFoundError: No module named 'winrm'
```

**Çözüm:**
```bash
# Virtual environment kontrol edin
which python3
python3 -m pip list

# Modülleri yeniden kurun
pip install customtkinter pywinrm

# Alternatif çözüm
python3 -m pip install --user customtkinter pywinrm
```

**Alternatif Çözümler:**
```bash
# Cache temizleme
pip cache purge
pip install --no-cache-dir customtkinter pywinrm

# Sistem Python kullanma
sudo apt install python3-pip
pip3 install customtkinter pywinrm
```

#### GUI Açılmıyor

**Sorun:**
```bash
_tkinter.TclError: no display name and no $DISPLAY environment variable
```

**Çözüm (SSH kullanıyorsanız):**
```bash
# X11 forwarding ile SSH
ssh -X username@server

# Display variable kontrol
echo $DISPLAY

# X11 paketleri kurma
sudo apt install xauth x11-apps

# Test
xeyes  # Çalışıyorsa GUI OK
```

**Çözüm (Local sistem):**
```bash
# Gerekli paketleri kur
sudo apt install python3-tk
sudo apt install python3-tkinter

# Desktop environment kontrol
echo $XDG_CURRENT_DESKTOP
```

### 2. Bağlantı Sorunları

#### WinRM Bağlantısı Kurulamiyor

**Sorun:**
```
Connection refused
timeout occurred
WinRM servisi yanıt vermiyor
```

**Windows Server Tarafında Kontroller:**

```powershell
# WinRM servisi durumu
Get-Service WinRM

# WinRM servisi başlat
Start-Service WinRM
Set-Service WinRM -StartupType Automatic

# WinRM konfigürasyonu
winrm get winrm/config
winrm get winrm/config/service
winrm get winrm/config/client
```

**Firewall Kontrolleri:**
```powershell
# Firewall kuralları kontrol
Get-NetFirewallRule -DisplayName "*WinRM*"

# WinRM için firewall kuralı ekle
New-NetFirewallRule -DisplayName "WinRM HTTP" -Direction Inbound -Protocol TCP -LocalPort 5985 -Action Allow

# Port dinleme kontrolü
netstat -an | findstr :5985
```

**Linux Tarafında Kontroller:**
```bash
# Port erişimi test
telnet 192.168.1.10 5985
nc -zv 192.168.1.10 5985

# Network erişimi test
ping 192.168.1.10

# DNS çözümleme test
nslookup server.domain.com
```

#### Authentication Hatası

**Sorun:**
```
Kullanıcı adı veya şifre hatalı
Credentials were rejected
HTTP 401 Unauthorized
```

**Çözüm:**
```powershell
# Windows Server'da authentication ayarları
winrm set winrm/config/service/auth '@{Basic="true"}'
winrm set winrm/config/service/auth '@{Kerberos="true"}'

# Local account authentication
winrm set winrm/config/service '@{AllowUnencrypted="true"}'

# Trusted hosts (CLIENT side)
winrm set winrm/config/client '@{TrustedHosts="192.168.1.10"}'
```

**Account Kontrolleri:**
```cmd
# Kullanıcı hesabı durumu
net user Administrator

# Password policy kontrol
net accounts

# Local security policy
secpol.msc
```

### 3. Network Tarama Sorunları

#### Cihaz Bulunamıyor

**Sorun:**
```
Network taraması başlıyor...
Toplam 0 cihaz bulundu.
```

**Çözüm:**
```bash
# Manual ARP tarama
arp -a

# Network interface kontrol
ip addr show
ifconfig

# Network connectivity test
ping 192.168.1.1
ping -c 1 192.168.1.10
```

**Kod Seviyesinde Debug:**
```python
# config.py içinde timeout değerlerini artırın
NETWORK_SCAN_TIMEOUT = 30  # Varsayılan: 10
PING_TIMEOUT = 5           # Varsayılan: 2

# services.py içinde debug output ekleyin
def _discover_devices(self) -> List[NetworkDevice]:
    devices = []
    print(f"Starting network scan...")
    
    # ARP scan with debug
    arp_devices = self._scan_arp_table()
    print(f"ARP scan found {len(arp_devices)} devices")
    
    # Ping scan with debug
    if len(devices) < 3:
        ping_devices = self._scan_with_ping()
        print(f"Ping scan found {len(ping_devices)} devices")
```

#### OS Detection Başarısız

**Sorun:**
```
ARP'dan bulunan cihaz: 192.168.1.10 - Unknown
```

**Çözüm:**
```python
# services.py içinde _detect_os metodunu geliştirin
def _detect_os(self, ip: str) -> OSType:
    try:
        # Ping ile TTL check
        result = subprocess.run(['ping', '-c', '1', ip], 
                              capture_output=True, text=True, timeout=3)
        if result.returncode == 0:
            output = result.stdout
            print(f"Ping output for {ip}: {output}")  # Debug
            
            if 'ttl=64' in output.lower():
                return OSType.LINUX
            elif 'ttl=128' in output.lower():
                return OSType.WINDOWS
            elif 'ttl=255' in output.lower():
                return OSType.ROUTER
        
        # Alternatif detection: nmap kullanımı
        nmap_result = subprocess.run(['nmap', '-O', '--osscan-limit', ip], 
                                   capture_output=True, text=True, timeout=10)
        if 'Windows' in nmap_result.stdout:
            return OSType.WINDOWS
        elif 'Linux' in nmap_result.stdout:
            return OSType.LINUX
            
    except Exception as e:
        print(f"OS detection error for {ip}: {e}")
    
    return OSType.UNKNOWN
```

### 4. Güvenlik Ayarları Sorunları

#### Komut Çalıştırma Hatası

**Sorun:**
```
Guest hesabını devre dışı bırak: HATA
SMBv1'i devre dışı bırak: HATA
```

**PowerShell Execution Policy:**
```powershell
# Mevcut execution policy
Get-ExecutionPolicy

# Execution policy değiştir
Set-ExecutionPolicy RemoteSigned -Force
Set-ExecutionPolicy Bypass -Scope Process
```

**WinRM Session Konfigürasyonu:**
```powershell
# Session configuration kontrol
Get-PSSessionConfiguration

# Default session config enable
Enable-PSSessionConfiguration -Name Microsoft.PowerShell

# Memory limit artır
Set-PSSessionConfiguration -Name Microsoft.PowerShell -MaximumReceivedDataSizePerCommandMB 50
```

**Kod Seviyesinde Debug:**
```python
# services.py içinde command execution debug
def _execute_winrm_command(self, config: ConnectionConfig, command: str, is_test: bool = False):
    print(f"Executing command: {command}")
    print(f"Server: {config.get_server_ip()}")
    print(f"Username: {config.username}")
    
    for i, strategy in enumerate(auth_strategies):
        try:
            print(f"Trying strategy {i+1}: {strategy}")
            session = winrm.Session(strategy['endpoint'], 
                                  auth=strategy['auth'], 
                                  transport=strategy['transport'])
            
            if command.lower().startswith('cmd'):
                result = session.run_cmd(command[3:].strip())
            else:
                result = session.run_ps(command)
            
            print(f"Command status: {result.status_code}")
            print(f"Stdout: {result.std_out}")
            print(f"Stderr: {result.std_err}")
            
            # ... rest of the logic
```

#### Administrator Hesabı Bulunamıyor

**Sorun:**
```
Administrator hesabı tespit edilemedi
```

**Çözüm:**
```powershell
# Manuel olarak Administrator hesabını bul
Get-WmiObject -Class Win32_UserAccount -Filter "LocalAccount=True AND SID LIKE '%-500'"

# Alternative method
Get-LocalUser | Where-Object { $_.SID -like "*-500" }

# SID ile kullanıcı bul
$adminSID = (New-Object System.Security.Principal.SecurityIdentifier("S-1-5-21-*-500")).Value
Get-WmiObject Win32_UserAccount | Where-Object { $_.SID -eq $adminSID }
```

**Kod Güncellemesi:**
```python
# services.py içinde get_administrator_account_name metodunu güncelle
def get_administrator_account_name(self, config: ConnectionConfig) -> tuple[bool, str]:
    # Method 1: SID ile arama
    command1 = '''Get-WmiObject -Class Win32_UserAccount -Filter "LocalAccount=True AND SID LIKE '%-500'" | Select-Object -ExpandProperty Name'''
    
    # Method 2: Well-known SID kullanımı
    command2 = '''$adminSID = [System.Security.Principal.SecurityIdentifier]::new("S-1-5-21-*-500"); Get-LocalUser | Where-Object { $_.SID.Value -like "*-500" } | Select-Object -ExpandProperty Name'''
    
    # Method 3: Registry'den arama
    command3 = '''Get-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\*" | Where-Object { $_.PSChildName -like "*-500" } | ForEach-Object { Split-Path $_.ProfileImagePath -Leaf }'''
    
    for cmd in [command1, command2, command3]:
        success, output = self._execute_winrm_command(config, cmd, is_test=False)
        if success and output.strip():
            admin_name = output.strip()
            return True, admin_name
    
    return False, "Administrator"
```

### 5. UI Sorunları

#### Toast Bildirimleri Görünmüyor

**Sorun:**
- Toast mesajları ekranda görünmüyor
- Bildirimler çakışıyor

**Çözüm:**
```python
# views.py içinde toast positioning debug
def _position_toast(self, toast):
    print(f"Positioning toast, active toasts: {len(self.active_toasts)}")
    
    try:
        parent_x = self.parent.winfo_rootx()
        parent_y = self.parent.winfo_rooty()
        parent_width = self.parent.winfo_width()
        
        print(f"Parent position: {parent_x}, {parent_y}")
        print(f"Parent size: {parent_width}")
        
        # Calculate position
        toast_width = 450
        toast_height = 90
        vertical_offset = self._calculate_vertical_offset()
        
        x = parent_x + (parent_width - toast_width) // 2
        y = parent_y + 60 + vertical_offset
        
        print(f"Toast position: {x}, {y}")
        toast.geometry(f"{toast_width}x{toast_height}+{x}+{y}")
        
    except Exception as e:
        print(f"Toast positioning error: {e}")
        # Fallback
        toast.geometry("450x90+100+100")
```

#### Terminal Output Bozuk Karakterler

**Sorun:**
```
Türkçe karakterler bozuk görünüyor
Output encoding hataları
```

**Çözüm:**
```python
# views.py içinde _decode_output metodunu geliştirin
def _decode_output(self, data: bytes) -> str:
    if not data:
        return ""
    
    # Encoding detection
    import chardet
    detected = chardet.detect(data)
    print(f"Detected encoding: {detected}")
    
    # Try detected encoding first
    if detected['encoding']:
        try:
            return data.decode(detected['encoding'])
        except:
            pass
    
    # Fallback encodings for Turkish
    encodings = [
        'utf-8', 'cp1254', 'iso-8859-9', 
        'windows-1254', 'latin1', 'ascii'
    ]
    
    for encoding in encodings:
        try:
            decoded = data.decode(encoding)
            print(f"Successfully decoded with: {encoding}")
            return decoded
        except (UnicodeDecodeError, UnicodeError):
            continue
    
    # Final fallback
    return data.decode('utf-8', errors='replace')
```

### 6. Log Sorunları

#### Log Dosyası Oluşturulamıyor

**Sorun:**
```
Log dosyası oluşturulamadı: Permission denied
```

**Çözüm:**
```bash
# Dosya izinleri kontrol
ls -la logs.txt

# İzin ver
chmod 644 logs.txt
chown $USER:$USER logs.txt

# Dizin izinleri
chmod 755 .
```

**Kod Çözümü:**
```python
# logger.py içinde fallback path ekleyin
def _setup_logger(self):
    try:
        # Primary log location
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
    except PermissionError:
        # Fallback to user directory
        import os
        user_log = os.path.expanduser(f"~/ad_hardening_{os.getpid()}.log")
        print(f"Fallback log file: {user_log}")
        file_handler = logging.FileHandler(user_log, encoding='utf-8')
    except Exception as e:
        # Last resort: console only
        print(f"Cannot create log file: {e}")
        return
```

#### Log Overflow

**Sorun:**
```
Log dosyası çok büyüdü
Disk alanı doldu
```

**Çözüm:**
```python
# logger.py içinde log rotation geliştir
import logging.handlers

def _setup_logger(self):
    # Rotating file handler
    file_handler = logging.handlers.RotatingFileHandler(
        self.log_file, 
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3,         # 3 backup dosya
        encoding='utf-8'
    )
    
    # Time-based rotation
    time_handler = logging.handlers.TimedRotatingFileHandler(
        'daily_logs.txt',
        when='midnight',
        interval=1,
        backupCount=7,  # 7 günlük backup
        encoding='utf-8'
    )
```

### 7. Performance Sorunları

#### Uygulama Yavaş Çalışıyor

**Sorun:**
- Network tarama uzun sürüyor
- UI donuyor
- Komutlar yavaş çalışıyor

**Çözüm:**
```python
# config.py içinde timeout değerlerini optimize edin
NETWORK_SCAN_TIMEOUT = 5   # 10'dan 5'e düşür
PING_TIMEOUT = 1          # 2'den 1'e düşür
MAX_DEVICES = 10          # 20'den 10'a düşür

# Threading optimization
import concurrent.futures

def _scan_with_ping_parallel(self) -> List[NetworkDevice]:
    """Parallel ping scanning"""
    devices = []
    network_base = self._get_network_base()
    
    def ping_ip(ip_suffix):
        ip = f"{network_base}{ip_suffix}"
        if self._ping_host(ip):
            return NetworkDevice(ip=ip, os_type=self._detect_os(ip))
        return None
    
    # Parallel execution
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(ping_ip, i) for i in COMMON_IPS]
        
        for future in concurrent.futures.as_completed(futures):
            device = future.result()
            if device:
                devices.append(device)
                if len(devices) >= 10:
                    break
    
    return devices
```

#### Memory Kullanımı Yüksek

**Sorun:**
```bash
# Memory kullanımını kontrol
ps aux | grep python
top -p $(pgrep python)
```

**Çözüm:**
```python
# Memory efficient coding
import gc
import weakref

class MemoryEfficientView:
    def __init__(self, parent):
        # Weak reference kullan
        self._parent_ref = weakref.ref(parent)
        self._widgets = []  # Widget referansları için
    
    def cleanup(self):
        """Memory cleanup"""
        for widget in self._widgets:
            if hasattr(widget, 'destroy'):
                widget.destroy()
        self._widgets.clear()
        gc.collect()
    
    @property
    def parent(self):
        parent = self._parent_ref()
        if parent is None:
            raise RuntimeError("Parent widget was garbage collected")
        return parent
```

### 8. Debugging Teknikleri

#### Debug Mode Etkinleştirme

```python
# main.py başına ekleyin
import logging
import os

# Debug mode check
DEBUG_MODE = os.environ.get('AD_HARDENING_DEBUG', 'false').lower() == 'true'

if DEBUG_MODE:
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    print("Debug mode enabled")
```

```bash
# Debug modunda çalıştırma
export AD_HARDENING_DEBUG=true
python main.py
```

#### Profiling

```python
# Performance profiling
import cProfile
import pstats

def profile_function(func):
    def wrapper(*args, **kwargs):
        pr = cProfile.Profile()
        pr.enable()
        result = func(*args, **kwargs)
        pr.disable()
        
        # Save profile
        pr.dump_stats(f'{func.__name__}_profile.prof')
        
        # Print stats
        stats = pstats.Stats(pr)
        stats.sort_stats('cumulative')
        stats.print_stats(10)
        
        return result
    return wrapper

# Kullanım
@profile_function
def slow_function():
    # Yavaş çalışan kod
    pass
```

#### Network Debugging

```bash
# Wireshark ile WinRM trafiği analiz
sudo wireshark -i any -f "port 5985"

# tcpdump ile packet capture
sudo tcpdump -i any -w winrm_traffic.pcap port 5985

# Network latency test
mtr 192.168.1.10
```

### 9. Error Recovery

#### Graceful Error Handling

```python
# Comprehensive error handling
class RobustWinRMService(WinRMService):
    def __init__(self):
        super().__init__()
        self.retry_count = 3
        self.retry_delay = 2
    
    def execute_command_with_retry(self, config, command):
        last_error = None
        
        for attempt in range(self.retry_count):
            try:
                return self.execute_command(config, command)
            except ConnectionError as e:
                last_error = e
                if attempt < self.retry_count - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                    continue
                raise
            except Exception as e:
                # Don't retry for non-connection errors
                raise
        
        raise last_error
```

#### State Recovery

```python
# Application state save/restore
import json
import os

class StateManager:
    def __init__(self, state_file="app_state.json"):
        self.state_file = state_file
    
    def save_state(self, state_data):
        try:
            with open(self.state_file, 'w') as f:
                json.dump(state_data, f, indent=2)
        except Exception as e:
            print(f"Failed to save state: {e}")
    
    def load_state(self):
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Failed to load state: {e}")
        return {}
    
    def restore_connection_config(self, connection_view):
        state = self.load_state()
        if 'last_connection' in state:
            config = state['last_connection']
            connection_view.server_combobox.set(config.get('server', ''))
            connection_view.username_entry.insert(0, config.get('username', ''))
```

Bu sorun giderme kılavuzu, AD Hardening Tool kullanırken karşılaşabileceğiniz çoğu sorunu çözmenize yardımcı olacaktır. Eğer listelenmemiş bir sorunla karşılaşırsanız, lütfen GitHub Issues bölümünde ayrıntılı bir rapor oluşturun.
