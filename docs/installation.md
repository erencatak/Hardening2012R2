# Kurulum Kılavuzu

Bu doküman AD Hardening Tool'un kurulum ve ilk çalıştırma adımlarını detaylı olarak açıklar.

## 📋 Sistem Gereksinimleri

### İstemci Sistem (Ubuntu/Linux)
- **İşletim Sistemi**: Ubuntu 18.04+ veya diğer Linux dağıtımları
- **Python**: 3.8 veya üzeri
- **RAM**: Minimum 2GB
- **Disk Alanı**: 100MB boş alan
- **Network**: İnternet ve hedef sunucuya erişim

### Hedef Sistem (Windows Server)
- **İşletim Sistemi**: Windows Server 2012 R2 veya üzeri
- **WinRM**: Etkinleştirilmiş olmalı
- **Firewall**: Port 5985 (HTTP) veya 5986 (HTTPS) açık
- **Kullanıcı**: Administrator yetkisine sahip hesap

## 🔧 Python Kurulumu

### Ubuntu/Debian
```bash
# Python 3.8+ kurulumu
sudo apt update
sudo apt install python3 python3-pip python3-venv

# Versiyon kontrolü
python3 --version
```

### CentOS/RHEL
```bash
# Python 3.8+ kurulumu
sudo yum install python3 python3-pip

# Veya dnf kullanarak
sudo dnf install python3 python3-pip
```

## 📦 Proje Kurulumu

### 1. Projeyi İndirin
```bash
# Git ile klonlama
git clone https://github.com/shecker/ad-hardening-tool.git
cd ad-hardening-tool

# Veya ZIP olarak indirip açın
wget https://github.com/shecker/ad-hardening-tool/archive/main.zip
unzip main.zip
cd ad-hardening-tool-main
```

### 2. Virtual Environment Oluşturun (Önerilen)
```bash
# Virtual environment oluştur
python3 -m venv venv

# Aktifleştir
source venv/bin/activate

# Windows'ta (WSL değilse)
# venv\Scripts\activate
```

### 3. Bağımlılıkları Kurun
```bash
# Gerekli paketleri kur
pip install customtkinter
pip install pywinrm

# Tüm bağımlılıklar (requirements.txt varsa)
pip install -r requirements.txt
```

## 🖥️ WinRM Yapılandırması

### Windows Server Tarafında

#### 1. WinRM Servisini Etkinleştirin
```powershell
# PowerShell'i Administrator olarak açın
Enable-PSRemoting -Force

# WinRM servisini başlatın
Start-Service WinRM
Set-Service WinRM -StartupType Automatic
```

#### 2. WinRM Yapılandırmasını Kontrol Edin
```powershell
# Mevcut yapılandırmayı görün
winrm get winrm/config

# HTTP için 5985 portunu etkinleştirin
winrm set winrm/config/service '@{EnableCompatibilityHttpListener="true"}'

# Authentication ayarlarını yapılandırın
winrm set winrm/config/service/auth '@{Basic="true"}'
winrm set winrm/config/service/auth '@{Kerberos="true"}'
```

#### 3. Firewall Kurallarını Ayarlayın
```powershell
# WinRM HTTP için firewall kuralı
New-NetFirewallRule -DisplayName "WinRM HTTP" -Direction Inbound -Protocol TCP -LocalPort 5985 -Action Allow

# WinRM HTTPS için firewall kuralı (opsiyonel)
New-NetFirewallRule -DisplayName "WinRM HTTPS" -Direction Inbound -Protocol TCP -LocalPort 5986 -Action Allow
```

#### 4. Trusted Hosts Ayarlayın (İstemci IP'si için)
```powershell
# Tüm IP'lere izin verme (güvenlik riski)
winrm set winrm/config/client '@{TrustedHosts="*"}'

# Veya specific IP adresi
winrm set winrm/config/client '@{TrustedHosts="192.168.1.100"}'
```

### Test Bağlantısı

#### Ubuntu/Linux'tan Test
```bash
# WinRM bağlantısını test et
python3 -c "
import winrm
session = winrm.Session('http://192.168.1.10:5985/wsman', auth=('Administrator', 'password'))
result = session.run_cmd('whoami')
print(result.std_out.decode())
"
```

## 🚀 İlk Çalıştırma

### 1. Uygulamayı Başlatın
```bash
# Proje dizinine gidin
cd ad-hardening-tool

# Virtual environment'ı aktifleştirin (gerekirse)
source venv/bin/activate

# Uygulamayı çalıştırın
python3 main.py
```

### 2. Bağlantı Ayarlarını Yapın
1. **Sunucu IP**: Windows Server IP adresini girin
2. **Kullanıcı Adı**: Administrator veya yetkin kullanıcı
3. **Şifre**: Kullanıcı şifresini girin
4. **Bağlan** butonuna tıklayın

### 3. Başarılı Bağlantı Kontrolü
- Yeşil başarı mesajı görmeli
- "Administrator hesabı: [hesap_adı]" bilgisi çıkmalı
- Network tarama sonuçları görünmeli

## 🔧 Sorun Giderme

### Yaygın Hatalar ve Çözümleri

#### 1. "ModuleNotFoundError: No module named 'customtkinter'"
```bash
# Çözüm: Bağımlılıkları yeniden kurun
pip install customtkinter pywinrm

# Virtual environment kontrol edin
which python3
pip list
```

#### 2. "Connection refused" veya "timeout" hataları
```bash
# WinRM servisini kontrol edin (Windows Server'da)
Get-Service WinRM

# Port erişimini test edin (Linux'ta)
telnet 192.168.1.10 5985

# Firewall kurallarını kontrol edin
```

#### 3. "Authentication failed" hataları
```powershell
# Windows Server'da authentication ayarlarını kontrol edin
winrm get winrm/config/service/auth

# Basic authentication'ı etkinleştirin
winrm set winrm/config/service/auth '@{Basic="true"}'
```

#### 4. GUI açılmıyor hataları
```bash
# X11 forwarding kontrol edin (SSH kullanıyorsanız)
ssh -X user@server

# Display variable kontrol edin
echo $DISPLAY

# Gerekli paketleri kurun
sudo apt install python3-tk
```

### Debug Modu

#### Detaylı Log Görmek İçin
```python
# logger.py dosyasında log seviyesini değiştirin
self.logger.setLevel(logging.DEBUG)

# Veya main.py başına ekleyin
import logging
logging.basicConfig(level=logging.DEBUG)
```

#### Manuel WinRM Test
```python
# test_connection.py oluşturun
import winrm

# Bağlantı parametreleri
server = "192.168.1.10"
username = "Administrator"
password = "your_password"

try:
    session = winrm.Session(f'http://{server}:5985/wsman', 
                           auth=(username, password), 
                           transport='basic')
    
    result = session.run_cmd('whoami')
    print("Bağlantı başarılı!")
    print(f"Kullanıcı: {result.std_out.decode().strip()}")
    
except Exception as e:
    print(f"Bağlantı hatası: {e}")
```

## 📊 Performans Optimizasyonu

### 1. Network Tarama Hızlandırma
```python
# config.py içinde timeout değerlerini azaltın
NETWORK_SCAN_TIMEOUT = 5  # Varsayılan: 10
PING_TIMEOUT = 1          # Varsayılan: 2
```

### 2. Memory Kullanımını Azaltma
```python
# Daha az cihaz tarayın
MAX_DEVICES = 10          # Varsayılan: 20
```

### 3. Log Dosya Boyutunu Sınırlama
```python
# logger.py içinde
max_file_size = 2 * 1024 * 1024  # 2MB (Varsayılan: 5MB)
```

## 🔒 Güvenlik Yapılandırması

### 1. SSL/HTTPS Kullanımı (Önerilen)
```powershell
# Windows Server'da HTTPS listener oluştur
winrm create winrm/config/Listener?Address=*+Transport=HTTPS '@{Hostname="server.domain.com"; CertificateThumbprint="THUMBPRINT"}'

# HTTPS portunu etkinleştir
New-NetFirewallRule -DisplayName "WinRM HTTPS" -Direction Inbound -Protocol TCP -LocalPort 5986 -Action Allow
```

### 2. Güvenli Authentication
```powershell
# Sadece Kerberos authentication
winrm set winrm/config/service/auth '@{Basic="false"}'
winrm set winrm/config/service/auth '@{Kerberos="true"}'
```

### 3. IP Kısıtlaması
```powershell
# Sadece belirli IP'lerden erişim
winrm set winrm/config/client '@{TrustedHosts="192.168.1.100,192.168.1.101"}'
```

## 📝 Yapılandırma Dosyası

### config.ini Oluşturma (Opsiyonel)
```ini
[connection]
default_server = 192.168.1.10
default_username = Administrator
default_password = 

[network]
scan_timeout = 10
ping_timeout = 2
max_devices = 20

[ui]
theme = auto
window_width = 800
window_height = 600

[logging]
log_file = logs.txt
max_file_size = 5242880
log_level = INFO
```

### Yapılandırma Dosyasını Kullanma
```python
# config.py dosyasında
import configparser

def load_config():
    config = configparser.ConfigParser()
    config.read('config.ini')
    return config
```

## 🚀 Production Deployment

### 1. Service Olarak Çalıştırma
```bash
# systemd service dosyası oluşturun
sudo nano /etc/systemd/system/ad-hardening.service
```

```ini
[Unit]
Description=AD Hardening Tool
After=network.target

[Service]
Type=simple
User=adhardening
WorkingDirectory=/opt/ad-hardening-tool
ExecStart=/opt/ad-hardening-tool/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### 2. Docker ile Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "main.py"]
```

### 3. Monitoring ve Alerting
```bash
# Log monitoring için
tail -f logs.txt | grep ERROR

# Process monitoring
ps aux | grep python
```

Bu kurulum kılavuzu ile AD Hardening Tool'u başarıyla kurabilir ve çalıştırabilirsiniz. Herhangi bir sorunla karşılaştığınızda GitHub Issues bölümünden destek alabilirsiniz.
