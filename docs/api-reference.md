# API Referansı

Bu doküman AD Hardening Tool'un tüm sınıflarını, metodlarını ve kullanım örneklerini detaylı olarak açıklar.

## 📋 İçindekiler

1. [Core Classes](#core-classes)
2. [Models](#models)
3. [Services](#services)
4. [Views](#views)
5. [Controllers](#controllers)
6. [Configuration](#configuration)
7. [Logger](#logger)
8. [Utilities](#utilities)

## 🏗️ Core Classes

### `Application`

Ana uygulama sınıfı. MVC mimarisini kurar ve uygulamayı başlatır.

```python
class Application:
    """Main application class"""
    
    def __init__(self):
        self.root = None
        self.controller = None
```

#### Methods

##### `setup_ui() -> None`
Kullanıcı arayüzünü kurulur ve tema ayarları yapılır.

```python
def setup_ui(self) -> None:
    """Setup the user interface"""
    # Detect and set theme
    theme_mode = detect_system_theme()
    ctk.set_appearance_mode(theme_mode.title())
    
    # Create main window
    self.root = ctk.CTk()
    self.root.title(WINDOW_TITLE)
```

##### `setup_dependencies() -> None`
Dependency injection pattern kullanarak servis ve view bağımlılıklarını kurar.

```python
def setup_dependencies(self) -> None:
    """Setup dependency injection"""
    # Create services
    network_scanner = NetworkScanner()
    winrm_service = WinRMService()
    
    # Create views
    connection_view = ConnectionView(main_frame)
    hardening_view = HardeningTasksView(main_frame)
```

##### `run() -> None`
Uygulamayı başlatır ve main loop'u çalıştırır.

```python
def run(self) -> None:
    """Run the application"""
    self.setup_ui()
    self.setup_dependencies()
    self.controller.initialize()
    self.root.mainloop()
```

**Kullanım Örneği:**
```python
if __name__ == "__main__":
    app = Application()
    app.run()
```

---

## 📊 Models

### `NetworkDevice`

Ağ cihazı bilgilerini temsil eden dataclass.

```python
@dataclass
class NetworkDevice:
    """Data class for network devices"""
    ip: str
    os_type: OSType
    hostname: Optional[str] = None
```

#### Methods

##### `__str__() -> str`
Cihazın string temsilini döndürür.

```python
def __str__(self) -> str:
    return f"{self.ip} - {self.os_type.value}"
```

##### `from_ip(cls, ip: str, os_type: OSType = OSType.UNKNOWN) -> 'NetworkDevice'`
IP adresinden NetworkDevice oluşturur.

**Kullanım Örneği:**
```python
device = NetworkDevice.from_ip("192.168.1.10", OSType.WINDOWS)
print(device)  # "192.168.1.10 - Windows"
```

### `HardeningTask`

Güvenlik sertleştirme görevini temsil eden dataclass.

```python
@dataclass
class HardeningTask:
    """Data class for hardening tasks"""
    name: str
    commands: Dict[str, str]
    requires_input: bool = False
```

#### Methods

##### `get_command(self, state: TaskState, **kwargs) -> str`
Belirtilen duruma göre komutu döndürür ve parametre ikamesi yapar.

```python
def get_command(self, state: TaskState, **kwargs) -> str:
    command = self.commands[state.value]
    if kwargs:
        return command.format(**kwargs)
    return command
```

**Kullanım Örneği:**
```python
task = HardeningTask(
    name="Administrator'ı yeniden adlandır",
    commands={
        "Aktif": 'wmic useraccount where "Name=\'{current_name}\'" call Rename Name="{new_name}"',
        "Pasif": 'wmic useraccount where "Name=\'{new_name}\'" call Rename Name="Administrator"'
    }
)

command = task.get_command(TaskState.ACTIVE, 
                          current_name="Administrator", 
                          new_name="SecureAdmin")
```

### `ConnectionConfig`

Bağlantı yapılandırma bilgilerini tutan dataclass.

```python
@dataclass
class ConnectionConfig:
    """Data class for connection configuration"""
    server: str
    username: str
    password: str
```

#### Methods

##### `is_valid(self) -> bool`
Yapılandırmanın geçerli olup olmadığını kontrol eder.

```python
def is_valid(self) -> bool:
    return bool(self.server and self.username and self.password)
```

##### `get_server_ip(self) -> str`
Server string'inden IP adresini çıkarır.

```python
def get_server_ip(self) -> str:
    if self.server:
        ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', self.server)
        if ip_match:
            return ip_match.group(1)
    return self.server
```

**Kullanım Örneği:**
```python
config = ConnectionConfig(
    server="192.168.1.10 - Windows",
    username="Administrator",
    password="SecurePass123"
)

if config.is_valid():
    ip = config.get_server_ip()  # "192.168.1.10"
```

### `TaskConfiguration`

Görev yapılandırma durumlarını yöneten sınıf.

```python
class TaskConfiguration:
    """Configuration for hardening tasks"""
    
    def __init__(self):
        self.selected_tasks: Dict[int, bool] = {}
        self.admin_new_name: Optional[str] = None
```

#### Methods

##### `set_task_state(self, task_index: int, enabled: bool) -> None`
Görev durumunu ayarlar.

##### `is_task_enabled(self, task_index: int) -> bool`
Görevin etkin olup olmadığını kontrol eder.

##### `set_admin_name(self, name: str) -> None`
Doğrulama ile yeni administrator adını ayarlar.

##### `get_admin_name(self) -> str`
Administrator adını veya varsayılanı döndürür.

**Kullanım Örneği:**
```python
task_config = TaskConfiguration()
task_config.set_task_state(0, True)  # İlk görevi etkinleştir
task_config.set_admin_name("SecureAdmin")

if task_config.is_task_enabled(0):
    admin_name = task_config.get_admin_name()
```

### Enums

#### `TaskState`
```python
class TaskState(Enum):
    ACTIVE = "Aktif"
    PASSIVE = "Pasif"
```

#### `OSType`
```python
class OSType(Enum):
    WINDOWS = "Windows"
    LINUX = "Linux/Unix"
    ROUTER = "Router/Network Device"
    UNKNOWN = "Unknown"
```

---

## 🔧 Services

### `NetworkScanner`

Ağ tarama işlemlerini gerçekleştiren servis.

```python
class NetworkScanner(NetworkScannerInterface):
    """Concrete implementation of network scanner"""
```

#### Methods

##### `scan_network(self, callback: Callable[[List[NetworkDevice]], None]) -> None`
Asenkron olarak ağı tarar ve callback ile sonuçları döndürür.

```python
def scan_network(self, callback: Callable[[List[NetworkDevice]], None]) -> None:
    def scan_worker():
        devices = self._discover_devices()
        callback(devices)
    
    thread = threading.Thread(target=scan_worker, daemon=True)
    thread.start()
```

##### `_discover_devices(self) -> List[NetworkDevice]`
ARP tablosu ve ping kullanarak cihazları keşfeder.

##### `_scan_arp_table(self) -> List[NetworkDevice]`
ARP tablosundan cihazları bulur.

##### `_scan_with_ping(self) -> List[NetworkDevice]`
Ping kullanarak ağı tarar.

##### `_detect_os(self, ip: str) -> OSType`
Ping TTL değerinden işletim sistemini algılar.

**Kullanım Örneği:**
```python
scanner = NetworkScanner()

def on_devices_found(devices):
    for device in devices:
        print(f"Found: {device}")

scanner.scan_network(on_devices_found)
```

### `WinRMService`

Windows Remote Management işlemlerini gerçekleştiren servis.

```python
class WinRMService(WinRMInterface):
    """Concrete implementation of WinRM service"""
```

#### Methods

##### `test_connection(self, config: ConnectionConfig) -> tuple[bool, str]`
WinRM bağlantısını test eder.

```python
def test_connection(self, config: ConnectionConfig) -> tuple[bool, str]:
    return self._execute_winrm_command(config, 'whoami', is_test=True)
```

##### `execute_command(self, config: ConnectionConfig, command: str) -> tuple[bool, str]`
WinRM üzerinden komut çalıştırır.

##### `get_administrator_account_name(self, config: ConnectionConfig) -> tuple[bool, str]`
Mevcut Administrator hesap adını (yeniden adlandırılmış olsa bile) bulur.

##### `_execute_winrm_command(self, config: ConnectionConfig, command: str, is_test: bool = False) -> tuple[bool, str]`
Çoklu kimlik doğrulama stratejisi ile WinRM komutu çalıştırır.

**Kullanım Örneği:**
```python
winrm = WinRMService()
config = ConnectionConfig("192.168.1.10", "Administrator", "password")

# Bağlantı testi
success, message = winrm.test_connection(config)
if success:
    # Komut çalıştır
    success, output = winrm.execute_command(config, "Get-ComputerInfo")
```

### `HardeningService`

Güvenlik sertleştirme görevlerini yürüten servis.

```python
class HardeningService:
    """Service for executing hardening tasks"""
    
    def __init__(self, winrm_service: WinRMInterface):
        self.winrm_service = winrm_service
        self.progress_callback = None
```

#### Methods

##### `set_progress_callback(self, callback)`
İlerleme güncellemeleri için callback ayarlar.

##### `execute_hardening_tasks(self, config: ConnectionConfig, tasks: List[HardeningTask], task_config: TaskConfiguration) -> str`
Yapılandırmaya göre güvenlik görevlerini çalıştırır.

**Kullanım Örneği:**
```python
hardening = HardeningService(winrm_service)

def progress_update(message):
    print(f"Progress: {message}")

hardening.set_progress_callback(progress_update)
result = hardening.execute_hardening_tasks(config, tasks, task_config)
```

---

## 🖼️ Views

### `BaseView`

Tüm view'lar için temel sınıf.

```python
class BaseView:
    """Base class for all views"""
    
    def __init__(self, parent):
        self.parent = parent
        self.frame = None
        self.colors = get_theme_colors()
```

#### Methods

##### `create_frame(self) -> ctk.CTkFrame`
View için ana frame oluşturur.

##### `update_theme(self)`
Mevcut temaya göre renkleri günceller.

### `ConnectionView`

Bağlantı yapılandırma arayüzü.

```python
class ConnectionView(BaseView):
    """View for connection configuration"""
```

#### Methods

##### `create(self) -> ctk.CTkFrame`
Bağlantı view bileşenlerini oluşturur.

##### `update_devices(self, devices: List[NetworkDevice]) -> None`
Server combobox'ını keşfedilen cihazlarla günceller.

##### `get_connection_config(self) -> ConnectionConfig`
UI'dan bağlantı yapılandırmasını alır.

##### `set_connect_callback(self, callback: Callable[[], None]) -> None`
Connect butonu için callback ayarlar.

##### `set_command_callback(self, callback: Callable[[], None]) -> None`
Command butonu için callback ayarlar.

**Kullanım Örneği:**
```python
connection_view = ConnectionView(parent_frame)
frame = connection_view.create()

def on_connect():
    config = connection_view.get_connection_config()
    # Bağlantı işlemi

connection_view.set_connect_callback(on_connect)
```

### `HardeningTasksView`

Güvenlik ayarları yapılandırma arayüzü.

```python
class HardeningTasksView(BaseView):
    """View for hardening tasks configuration"""
```

#### Methods

##### `create(self, tasks: List[HardeningTask]) -> ctk.CTkFrame`
Güvenlik görevleri view'ını oluşturur.

##### `get_task_configuration(self) -> TaskConfiguration`
UI'dan görev yapılandırmasını alır.

##### `set_apply_callback(self, callback: Callable[[], None]) -> None`
Apply butonu için callback ayarlar.

##### `set_toast(self, toast: 'ToastNotification') -> None`
Toast bildirim sistemini ayarlar.

**Kullanım Örneği:**
```python
hardening_view = HardeningTasksView(parent_frame)
frame = hardening_view.create(hardening_tasks)

def on_apply():
    config = hardening_view.get_task_configuration()
    # Görevleri uygula

hardening_view.set_apply_callback(on_apply)
```

### `TerminalView`

Terminal emülatörü arayüzü.

```python
class TerminalView:
    """View for command terminal window"""
```

#### Methods

##### `create(self) -> ctk.CTkToplevel`
Terminal penceresini oluşturur.

##### `add_command(self, command: str) -> None`
Terminal çıktısına komutu ekler.

##### `add_output(self, output: str) -> None`
Komut çıktısını uygun encoding ile terminal'e ekler.

##### `clear_command(self) -> None`
Komut girişini temizler.

##### `set_execute_callback(self, callback: Callable[[str], None]) -> None`
Komut çalıştırma için callback ayarlar.

**Kullanım Örneği:**
```python
terminal = TerminalView(parent, "192.168.1.10")
window = terminal.create()

def on_execute(command):
    # Komutu çalıştır
    terminal.add_output("Command output here")

terminal.set_execute_callback(on_execute)
```

### `ToastNotification`

Toast bildirim sistemi.

```python
class ToastNotification:
    """Toast notification system"""
```

#### Methods

##### `show_success(self, message: str, duration: int = 3000)`
Başarı bildirimi gösterir.

##### `show_error(self, message: str, duration: int = 4000)`
Hata bildirimi gösterir.

##### `show_info(self, message: str, duration: int = 3000)`
Bilgi bildirimi gösterir.

##### `show_warning(self, message: str, duration: int = 3500)`
Uyarı bildirimi gösterir.

**Kullanım Örneği:**
```python
toast = ToastNotification(parent_window)
toast.show_success("İşlem başarılı!")
toast.show_error("Bağlantı hatası")
toast.show_info("Bilgi mesajı")
toast.show_warning("Uyarı mesajı")
```

---

## 🎮 Controllers

### `ApplicationController`

Ana uygulama controller'ı, iş mantığı koordinasyonunu gerçekleştirir.

```python
class ApplicationController:
    """Main application controller"""
    
    def __init__(self, network_scanner: NetworkScannerInterface, 
                 winrm_service: WinRMInterface,
                 connection_view: ConnectionView,
                 hardening_view: HardeningTasksView):
```

#### Methods

##### `initialize(self) -> None`
Uygulamayı başlatır ve ağ taramayı başlatır.

##### `_setup_view_callbacks(self) -> None`
View'lar ve controller arasında callback'leri kurar.

##### `_on_devices_discovered(self, devices: List[NetworkDevice]) -> None`
Keşfedilen ağ cihazlarını işler.

##### `_on_connect_requested(self) -> None`
Bağlantı test isteğini işler.

##### `_on_terminal_requested(self) -> None`
Terminal pencere isteğini işler.

##### `_on_hardening_requested(self) -> None`
Güvenlik görevleri yürütme isteğini işler.

**Kullanım Örneği:**
```python
controller = ApplicationController(
    network_scanner=NetworkScanner(),
    winrm_service=WinRMService(),
    connection_view=connection_view,
    hardening_view=hardening_view
)

controller.initialize()
```

---

## ⚙️ Configuration

### `config.py` Fonksiyonları

#### `detect_system_theme() -> str`
Sistem tema tercihini algılar.

```python
def detect_system_theme():
    try:
        appearance_mode = ctk.get_appearance_mode()
        return appearance_mode.lower()
    except:
        system = platform.system().lower()
        return "dark" if system == "linux" else "light"
```

#### `get_theme_colors(theme_mode=None) -> dict`
Tema moduna göre renkleri döndürür.

#### `update_colors() -> dict`
Global COLORS değişkenini günceller.

### Yapılandırma Sabitleri

```python
# Bağlantı ayarları
DEFAULT_SERVER = "192.168.1.10"
DEFAULT_USERNAME = "Administrator"
DEFAULT_PASSWORD = "Parolan123!"

# Network tarama ayarları
NETWORK_SCAN_TIMEOUT = 10
PING_TIMEOUT = 2
MAX_DEVICES = 20

# UI ayarları
WINDOW_TITLE = "AD Hardening Tool (Ubuntu → 2012R2)"
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 600
```

### Güvenlik Görevleri Yapılandırması

```python
HARDENING_TASKS = [
    ("Guest hesabını devre dışı bırak", {
        "Aktif": 'net user Guest /active:no',
        "Pasif": 'net user Guest /active:yes'
    }),
    # ... diğer görevler
]
```

---

## 📝 Logger

### `AppLogger`

Uygulama logging sistemi.

```python
class AppLogger:
    """Application logging system"""
    
    def __init__(self, log_file: str = "logs.txt", max_file_size: int = 5 * 1024 * 1024):
```

#### Methods

##### `log_info(self, message: str, context: Optional[str] = None)`
Bilgi mesajını loglar.

##### `log_warning(self, message: str, context: Optional[str] = None)`
Uyarı mesajını loglar.

##### `log_error(self, message: str, exception: Optional[Exception] = None, context: Optional[str] = None)`
Hata mesajını exception detaylarıyla loglar.

##### Özel Log Metodları

```python
def log_connection_error(self, server: str, username: str, exception: Exception)
def log_command_error(self, command: str, exception: Exception)
def log_hardening_error(self, task_name: str, exception: Exception)
def log_validation_error(self, field: str, value: str, exception: Exception)
def log_network_scan(self, devices_found: int)
def log_session_start(self)
```

##### `get_user_friendly_message(self, error_type: str, exception: Exception) -> str`
Hata tipine göre kullanıcı dostu mesaj döndürür.

**Kullanım Örneği:**
```python
from logger import app_logger

# Basit log
app_logger.log_info("İşlem başlatıldı")

# Context ile log
app_logger.log_info("Bağlantı kuruldu", f"Server: {server_ip}")

# Hata log
try:
    # Risky operation
    pass
except Exception as e:
    app_logger.log_error("İşlem başarısız", e, f"Context info")

# Özel log metodları
app_logger.log_connection_error("192.168.1.10", "Administrator", exception)
app_logger.log_network_scan(5)
```

---

## 🛠️ Utilities

### Validatorlar

#### `AdminNameValidator`

```python
class AdminNameValidator:
    @staticmethod
    def validate(name: str) -> None:
        if not name or len(name) < 3:
            raise ValidationError("Admin adı en az 3 karakter olmalıdır!")
        
        if not name.replace("_", "").replace("-", "").isalnum():
            raise ValidationError("Admin adı sadece harf, rakam, '_' ve '-' karakterleri içerebilir!")
```

### Exception Sınıfları

#### `ValidationError`

```python
class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass
```

**Kullanım Örneği:**
```python
try:
    AdminNameValidator.validate("ab")  # Çok kısa
except ValidationError as e:
    print(f"Validation error: {e}")
```

---

## 🔗 Interface'ler

### `NetworkScannerInterface`

```python
class NetworkScannerInterface(ABC):
    @abstractmethod
    def scan_network(self, callback: Callable[[List[NetworkDevice]], None]) -> None:
        pass
```

### `WinRMInterface`

```python
class WinRMInterface(ABC):
    @abstractmethod
    def test_connection(self, config: ConnectionConfig) -> tuple[bool, str]:
        pass
    
    @abstractmethod
    def execute_command(self, config: ConnectionConfig, command: str) -> tuple[bool, str]:
        pass
```

Bu interface'ler dependency injection ve test edilebilirlik için kullanılır.

---

## 📊 Kullanım Örnekleri

### Tam Uygulama Senaryosu

```python
# 1. Uygulama oluştur ve başlat
app = Application()

# 2. Network tarama
scanner = NetworkScanner()
devices = []

def on_devices_found(found_devices):
    global devices
    devices = found_devices

scanner.scan_network(on_devices_found)

# 3. Bağlantı kur
config = ConnectionConfig("192.168.1.10", "Administrator", "password")
winrm = WinRMService()

success, message = winrm.test_connection(config)
if success:
    print("Bağlantı başarılı!")

# 4. Güvenlik görevlerini hazırla
tasks = [HardeningTask(name, commands) for name, commands in HARDENING_TASKS]
task_config = TaskConfiguration()
task_config.set_task_state(0, True)  # İlk görevi etkinleştir

# 5. Güvenlik ayarlarını uygula
hardening = HardeningService(winrm)
result = hardening.execute_hardening_tasks(config, tasks, task_config)
print(result)
```

### Custom Service Oluşturma

```python
class CustomWinRMService(WinRMInterface):
    def test_connection(self, config: ConnectionConfig) -> tuple[bool, str]:
        # Custom implementation
        return True, "Custom connection test"
    
    def execute_command(self, config: ConnectionConfig, command: str) -> tuple[bool, str]:
        # Custom implementation
        return True, "Custom command result"

# Dependency injection ile kullan
controller = ApplicationController(
    network_scanner=NetworkScanner(),
    winrm_service=CustomWinRMService(),  # Custom service
    connection_view=connection_view,
    hardening_view=hardening_view
)
```

Bu API referansı, AD Hardening Tool'un tüm bileşenlerini anlamanız ve genişletmeniz için kapsamlı bir kılavuz sağlar.
