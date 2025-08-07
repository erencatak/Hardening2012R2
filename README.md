# AD Hardening Tool 🛡️

Active Directory güvenlik ayarlarını uzaktan yönetmek için geliştirilmiş modern Python uygulaması. Ubuntu/Linux sistemlerden Windows Server 2012 R2 sunucularına WinRM protokolü üzerinden güvenlik politikalarını uygulayabilirsiniz.

## 🌟 Özellikler

- **Modern GUI**: CustomTkinter tabanlı kullanıcı dostu arayüz
- **Network Discovery**: Otomatik ağ tarama ve cihaz keşfi
- **WinRM Bağlantısı**: Güvenli uzak Windows yönetimi
- **Güvenlik Sertleştirme**: 10+ otomatik güvenlik ayarı
- **Terminal Emülatörü**: Uzak PowerShell komut çalıştırma
- **Toast Bildirimleri**: Gerçek zamanlı durum bildirimleri
- **Kapsamlı Logging**: Detaylı işlem kayıtları
- **MVC Mimarisi**: Temiz ve sürdürülebilir kod yapısı

## 📋 İçindekiler

1. [Kurulum](#kurulum)
2. [Kullanım](#kullanım)
3. [Test](#test-yada-geliştiriciler-icin)
4. [Güvenlik Ayarları](#güvenlik-ayarları)
5. [Mimari](#mimari)
6. [API Referansı](#api-referansı)
7. [Katkıda Bulunma](#katkıda-bulunma)
8. [Lisans](#lisans)

## 🚀 Kurulum

### Gereksinimler

- Python 3.8+
- Windows Server 2012 R2+ (hedef sunucu)
- Ubuntu/Linux (istemci sistem)
- Network bağlantısı

### Bağımlılıklar

```bash
pip install customtkinter
pip install pywinrm
```

### Çalıştırma

```bash
python main.py
```

## 🎯 Kullanım

### 1. Bağlantı Kurma

1. **Sunucu IP**: Hedef Windows Server IP adresi
2. **Kullanıcı Adı**: Administrator veya yetkin kullanıcı
3. **Şifre**: Kullanıcı şifresi
4. **Bağlan** butonuna tıklayın

### 2. Güvenlik Ayarlarını Uygulama

1. İstediğiniz güvenlik ayarlarını seçin
2. Administrator yeniden adlandırma için yeni ad girin
3. **Uygula** butonuna tıklayın

### 3. Terminal Kullanımı

1. **Komut** butonuna tıklayın
2. PowerShell komutlarını çalıştırın
3. Sonuçları gerçek zamanlı görün


## 🧪 Test Ortamı

### Windows Server 2012 R2 Core Test Sunucusu

### Bu uygulamayı test etmek ve geliştirmek isteyenler için **ZeroTier** üzerinden erişilebilir bir Windows Server 2012 R2 test ortamı mevcuttur . 

#### 🔧 Test Ortamı Özellikleri:
- **İşletim Sistemi**: Windows Server 2012 R2 Core
- **Ağ Erişimi**: ZeroTier 
- **WinRM**: Aktif ve yapılandırılmış
- **Test Hesabı**: Administrator
- **Uptime**: Linkedinden Iletişime Geçin

#### 🎯 Test Senaryoları:
- ✅ Network discovery testi
- ✅ WinRM bağlantısının testi
- ✅ Hardening işlemleri
- ✅ PowerShell komutlarına göz atma (2012R2'deki değişikliklere göz atmak isteyenler için)
- ✅ Hata durumlarının analizleri
- ✅ Performance testing

#### 🤝 Test Ortamına Erişim

Test ortamında uygulamayı denemek yada kendi geliştirmenizi yapmak isterseniz:

**LinkedIn üzerinden iletişime geçin**: [Eren Çatak - LinkedIn Profil](https://www.linkedin.com/in/erencatak/)


## 🔒 Güvenlik Ayarları

| Ayar | Açıklama | Risk Seviyesi |
|------|----------|---------------|
| Guest Hesabı | Guest hesabını devre dışı bırakır | Yüksek |
| RDP Devre Dışı | Remote Desktop bağlantılarını kapatır | Orta |
| SMBv1 Devre Dışı | Eski SMB protokolünü kapatır | Yüksek |
| Firewall Aktif | Windows Firewall'u etkinleştirir | Yüksek |
| Autoplay Devre Dışı | USB autoplay'i engeller | Orta |
| Script Kısıtlama | PowerShell script çalıştırmayı kısıtlar | Orta |
| Admin Yeniden Adlandırma | Administrator hesabını yeniden adlandırır | Yüksek |
| Parola Kilitlenmesi | 5 hatalı denemede hesap kilidi | Yüksek |
| LM Hash Devre Dışı | Eski hash algoritmasını kapatır | Yüksek |
| Anonim Paylaşım | Anonim ağ paylaşımlarını kapatır | Yüksek |

## 🏗️ Mimari

### MVC Tasarım Deseni

```
📁 AD Hardening Tool
├── 📄 main.py              # Ana uygulama giriş noktası
├── 📄 models.py            # Veri modelleri ve iş mantığı
├── 📄 views.py             # Kullanıcı arayüzü bileşenleri
├── 📄 controllers.py       # İş mantığı koordinatörü
├── 📄 services.py          # Dış servis entegrasyonları
├── 📄 config.py            # Yapılandırma ve sabitler
└── 📄 logger.py            # Logging sistemi
```

### Bileşen Diyagramı

```mermaid
graph TB
    A[main.py] --> B[Application]
    B --> C[ApplicationController]
    C --> D[NetworkScanner]
    C --> E[WinRMService]
    C --> F[ConnectionView]
    C --> G[HardeningTasksView]
    C --> H[TerminalView]
    
    D --> I[NetworkDevice]
    E --> J[WinRM Protocol]
    F --> K[ToastNotification]
    G --> L[HardeningTask]
    H --> M[PowerShell]
```

### Veri Akışı

1. **Başlatma**: `main.py` → `Application` → `setup_ui()` → `setup_dependencies()`
2. **Network Tarama**: `NetworkScanner` → `_discover_devices()` → `callback`
3. **WinRM Bağlantısı**: `WinRMService` → `test_connection()` → `ToastNotification`
4. **Güvenlik Uygulama**: `HardeningService` → `execute_hardening_tasks()` → `progress_callback`

## 📚 API Referansı

### Core Classes

#### `Application`
Ana uygulama sınıfı
```python
class Application:
    def setup_ui() -> None
    def setup_dependencies() -> None
    def run() -> None
```

#### `NetworkScanner`
Ağ tarama servisi
```python
class NetworkScanner:
    def scan_network(callback: Callable) -> None
    def _discover_devices() -> List[NetworkDevice]
```

#### `WinRMService`
Windows Remote Management servisi
```python
class WinRMService:
    def test_connection(config: ConnectionConfig) -> tuple[bool, str]
    def execute_command(config: ConnectionConfig, command: str) -> tuple[bool, str]
    def get_administrator_account_name(config: ConnectionConfig) -> tuple[bool, str]
```

### Models

#### `NetworkDevice`
```python
@dataclass
class NetworkDevice:
    ip: str
    os_type: OSType
    hostname: Optional[str] = None
```

#### `HardeningTask`
```python
@dataclass
class HardeningTask:
    name: str
    commands: Dict[str, str]
    requires_input: bool = False
```

#### `ConnectionConfig`
```python
@dataclass
class ConnectionConfig:
    server: str
    username: str
    password: str
```

### Views

#### `ConnectionView`
Bağlantı yapılandırma arayüzü
```python
class ConnectionView:
    def create() -> ctk.CTkFrame
    def update_devices(devices: List[NetworkDevice]) -> None
    def get_connection_config() -> ConnectionConfig
```

#### `HardeningTasksView`
Güvenlik ayarları arayüzü
```python
class HardeningTasksView:
    def create(tasks: List[HardeningTask]) -> ctk.CTkFrame
    def get_task_configuration() -> TaskConfiguration
```

#### `TerminalView`
Terminal emülatörü arayüzü
```python
class TerminalView:
    def create() -> ctk.CTkToplevel
    def add_command(command: str) -> None
    def add_output(output: str) -> None
```

## 🔧 Yapılandırma

### `config.py` Ayarları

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

### Tema Yapılandırması

Uygulama otomatik olarak sistem temasını algılar:

```python
def detect_system_theme():
    """Sistem tema tercihini algıla"""
    appearance_mode = ctk.get_appearance_mode()
    return appearance_mode.lower()
```

## 📊 Logging

### Log Seviyeleri

- **INFO**: Normal işlem bilgileri
- **WARNING**: Uyarı mesajları
- **ERROR**: Hata mesajları

### Log Kategorileri

```python
# Bağlantı logları
app_logger.log_connection_error(server, username, exception)

# Komut logları
app_logger.log_command_error(command, exception)

# Güvenlik ayarı logları
app_logger.log_hardening_error(task_name, exception)

# Doğrulama logları
app_logger.log_validation_error(field, value, exception)
```

### Log Dosya Yönetimi

- Otomatik log rotasyon (5MB limit)
- UTF-8 encoding desteği
- Backup log dosyası (`logs.txt.old`)

## 🔍 Hata Yönetimi

### Kullanıcı Dostu Hata Mesajları

```python
error_messages = {
    "connection": {
        "timeout": "Bağlantı zaman aşımına uğradı",
        "auth": "Kullanıcı adı veya şifre hatalı",
        "network": "Ağ bağlantısı sorunu"
    },
    "command": {
        "permission": "Yetki eksikliği",
        "syntax": "Komut sözdizimi hatası"
    }
}
```

### Exception Handling

```python
try:
    # Risky operation
    result = winrm_service.execute_command(config, command)
except ValidationError as e:
    # User input validation error
    toast.show_error(str(e))
except ConnectionError as e:
    # Network/connection error
    user_message = app_logger.get_user_friendly_message("connection", e)
    toast.show_error(user_message)
```

## 🧪 Test

### Test Dosyaları

- `test_logger.py`: Logger test senaryoları
- `test_toast.py`: Toast notification testleri

### Manuel Test Senaryoları

1. **Bağlantı Testi**:
   - Geçerli/geçersiz kimlik bilgileri
   - Network bağlantısı olmadan
   - WinRM servisi kapalı durumda

2. **Güvenlik Ayarları Testi**:
   - Tüm ayarları aktif etme
   - Seçili ayarları uygulama
   - Administrator yeniden adlandırma

3. **Terminal Testi**:
   - Basit komutlar (whoami, ipconfig)
   - Uzun çıktılı komutlar (Get-Process)
   - Hatalı komutlar

## 🚀 Geliştirme

### Yeni Güvenlik Ayarı Ekleme

1. `config.py` içinde `HARDENING_TASKS` listesine ekleyin:

```python
("Yeni Güvenlik Ayarı", {
    "Aktif": 'PowerShell komutu burada',
    "Pasif": 'Geri alma komutu burada'
})
```

2. Gerekirse `models.py` içinde özel validasyon ekleyin

3. `views.py` içinde özel UI bileşeni gerekirse ekleyin

### Yeni View Ekleme

1. `views.py` içinde `BaseView` sınıfından türetin:

```python
class NewView(BaseView):
    def create(self) -> ctk.CTkFrame:
        frame = self.create_frame()
        # UI bileşenlerini ekleyin
        return frame
```

2. `controllers.py` içinde controller logic ekleyin

3. `main.py` içinde view'ı kaydedin

## 📈 Performans Optimizasyonları

### Threading Kullanımı

- Network tarama: Background thread
- WinRM komutları: Background thread  
- UI güncellemeleri: Main thread

```python
def execute_command_async():
    # Background thread içinde
    success, output = winrm_service.execute_command(config, command)
    
    # Main thread'e schedule et
    self.window.after(0, lambda: self.add_output(output))
```

### Memory Management

- Toast notification cleanup
- Log file rotation
- Automatic resource disposal

## 🔐 Güvenlik Konuları

### Credential Handling

- Şifreler bellekte plain text olarak saklanır
- Gelecek versiyonlarda encryption eklenebilir
- WinRM bağlantıları HTTPS destekler

### Network Security

- WinRM port 5985 (HTTP) kullanılır
- NTLM/Basic authentication desteklenir
- SSL/TLS desteği eklenebilir

### Input Validation

```python
class AdminNameValidator:
    @staticmethod
    def validate(name: str) -> None:
        if not name or len(name) < 3:
            raise ValidationError("Admin adı en az 3 karakter olmalıdır!")
        
        if not name.replace("_", "").replace("-", "").isalnum():
            raise ValidationError("Admin adı sadece harf, rakam, '_' ve '-' karakterleri içerebilir!")
```

## 📋 TODO / Roadmap

### Kısa Vadeli (v1.1)
- [ ] HTTPS/SSL WinRM desteği
- [ ] Konfigürasyon dosyası desteği
- [ ] Batch işlem modu
- [ ] Export/Import ayarları

### Orta Vadeli (v1.2)
- [ ] Credential encryption
- [ ] Database backend
- [ ] Multi-server yönetimi
- [ ] Scheduled tasks

### Uzun Vadeli (v2.0)
- [ ] Web arayüzü
- [ ] REST API
- [ ] Plugin sistemi
- [ ] Advanced reporting

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Commit edin (`git commit -m 'Add some AmazingFeature'`)
4. Push edin (`git push origin feature/AmazingFeature`)
5. Pull Request açın

### Kod Standartları

- PEP 8 Python stil kılavuzunu takip edin
- Type hints kullanın
- Docstring'leri ekleyin
- Unit testler yazın

### Bug Raporu

GitHub Issues kullanarak bug raporu oluşturun:

```
**Bug Açıklaması**
Bug'ın kısa ve net açıklaması.

**Yeniden Üretme Adımları**
1. '...' yap
2. '...' tıkla
3. Hatayı gör

**Beklenen Davranış**
Ne olmasını bekliyordunuz.

**Ekran Görüntüleri**
Mümkünse ekran görüntüsü ekleyin.

**Sistem Bilgisi:**
 - OS: [e.g. Ubuntu 20.04]
 - Python Version: [e.g. 3.8.5]
```

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için `LICENSE` dosyasına bakın.

## 👥 Yazarlar

- **Shecker** - *Ana geliştirici* - [GitHub Profili]

## 🙏 Teşekkürler

- CustomTkinter community
- pywinrm developers
- Beta testers

## 📞 İletişim

Proje Linki: [https://github.com/shecker/ad-hardening-tool](https://github.com/shecker/ad-hardening-tool)

---

⭐ Bu projeyi beğendiyseniz star vermeyi unutmayın!

