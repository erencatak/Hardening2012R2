# Güvenlik Kılavuzu

Bu doküman AD Hardening Tool'un güvenlik özelliklerini, uygulanan güvenlik ayarlarını ve en iyi güvenlik pratiklerini açıklar.

## 🛡️ Güvenlik Ayarları Detayları

### 1. Guest Hesabını Devre Dışı Bırak

**Risk Seviyesi:** 🔴 Yüksek  
**Kategori:** Hesap Yönetimi

#### Açıklama
Windows Guest hesabı, sisteme sınırlı erişim sağlayan yerleşik bir hesaptır. Bu hesap genellikle güvenlik riski oluşturur.

#### Uygulanan Komutlar
```cmd
# Aktif (Guest hesabını devre dışı bırak)
net user Guest /active:no

# Pasif (Guest hesabını etkinleştir)
net user Guest /active:yes
```

#### Güvenlik Faydaları
- ✅ Yetkisiz erişimi engeller
- ✅ Lateral movement saldırılarını zorlaştırır
- ✅ Password spray saldırılarını azaltır

#### Potansiyel Riskler
- ⚠️ Misafir kullanıcılar için geçici erişim sağlanamaz
- ⚠️ Bazı legacy uygulamalar etkilenebilir

### 2. RDP'yi Devre Dışı Bırak

**Risk Seviyesi:** 🟡 Orta  
**Kategori:** Ağ Servisleri

#### Açıklama
Remote Desktop Protocol (RDP) uzaktan erişim sağlar ancak brute force saldırılarına hedef olabilir.

#### Uygulanan Komutlar
```powershell
# Aktif (RDP'yi devre dışı bırak)
Set-ItemProperty -Path "HKLM:\System\CurrentControlSet\Control\Terminal Server" -Name "fDenyTSConnections" -Value 1

# Pasif (RDP'yi etkinleştir)
Set-ItemProperty -Path "HKLM:\System\CurrentControlSet\Control\Terminal Server" -Name "fDenyTSConnections" -Value 0
```

#### Güvenlik Faydaları
- ✅ RDP brute force saldırılarını engeller
- ✅ Network attack surface'ini azaltır
- ✅ BlueKeep gibi RDP zafiyetlerinden korur

#### Potansiyel Riskler
- ⚠️ Uzaktan masaüstü erişimi devre dışı kalır
- ⚠️ Alternatif uzaktan erişim yöntemleri gerekir

### 3. SMBv1'i Devre Dışı Bırak

**Risk Seviyesi:** 🔴 Yüksek  
**Kategori:** Ağ Protokolleri

#### Açıklama
SMBv1 eski ve güvensiz bir protokoldür. WannaCry ransomware'i bu protokolü kullanmıştır.

#### Uygulanan Komutlar
```powershell
# Aktif (SMBv1'i devre dışı bırak)
Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force

# Pasif (SMBv1'i etkinleştir)
Set-SmbServerConfiguration -EnableSMB1Protocol $true -Force
```

#### Güvenlik Faydaları
- ✅ EternalBlue zafiyetinden korur
- ✅ WannaCry benzeri ransomware'lerden korur
- ✅ Modern SMB protokollerini kullanmaya zorlar

#### Potansiyel Riskler
- ⚠️ Eski sistemlerle uyumluluk sorunları
- ⚠️ Legacy uygulamalar çalışmayabilir

### 4. Firewall'u Aktif Et

**Risk Seviyesi:** 🔴 Yüksek  
**Kategori:** Ağ Güvenliği

#### Açıklama
Windows Firewall ağ trafiğini filtreleyerek sistemi korur.

#### Uygulanan Komutlar
```powershell
# Aktif (Tüm profillerde firewall'u etkinleştir)
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True

# Pasif (Tüm profillerde firewall'u devre dışı bırak)
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False
```

#### Güvenlik Faydaları
- ✅ İstenmeyen ağ bağlantılarını engeller
- ✅ Malware iletişimini zorlaştırır
- ✅ Port tarama saldırılarını azaltır

#### Potansiyel Riskler
- ⚠️ Legitimate uygulamalar engellenebilir
- ⚠️ Network connectivity sorunları yaşanabilir

### 5. Autoplay'i Devre Dışı Bırak

**Risk Seviyesi:** 🟡 Orta  
**Kategori:** Fiziksel Güvenlik

#### Açıklama
USB autoplay özelliği, kötü amaçlı USB cihazları tarafından otomatik kod çalıştırma riskini oluşturur.

#### Uygulanan Komutlar
```powershell
# Aktif (Autoplay'i devre dışı bırak)
if (!(Test-Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer")) { 
    New-Item -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer" -Force 
}
Set-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer" -Name "NoDriveTypeAutoRun" -Value 255

# Pasif (Autoplay'i etkinleştir)
Set-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer" -Name "NoDriveTypeAutoRun" -Value 0
```

#### Güvenlik Faydaları
- ✅ USB-based malware'leri engeller
- ✅ BadUSB saldırılarını zorlaştırır
- ✅ Social engineering saldırılarını azaltır

#### Potansiyel Riskler
- ⚠️ USB cihazların otomatik tanınması durur
- ⚠️ Kullanıcı deneyimi olumsuz etkilenebilir

### 6. PowerShell Script Çalıştırmayı Kısıtla

**Risk Seviyesi:** 🟡 Orta  
**Kategori:** Script Güvenliği

#### Açıklama
PowerShell execution policy'yi kısıtlayarak yetkisiz script çalıştırmayı engeller.

#### Uygulanan Komutlar
```powershell
# Aktif (Script çalıştırmayı kısıtla)
Set-ExecutionPolicy Restricted -Force

# Pasif (Script çalıştırmaya izin ver)
Set-ExecutionPolicy Unrestricted -Force
```

#### Güvenlik Faydaları
- ✅ PowerShell-based malware'leri engeller
- ✅ Living off the land saldırılarını zorlaştırır
- ✅ Script tabanlı saldırıları azaltır

#### Potansiyel Riskler
- ⚠️ Legitimate PowerShell scriptleri çalışmayabilir
- ⚠️ Sistem yönetimi scriptleri etkilenebilir

### 7. Administrator Hesabını Yeniden Adlandır

**Risk Seviyesi:** 🔴 Yüksek  
**Kategori:** Hesap Yönetimi

#### Açıklama
Administrator hesabını yeniden adlandırarak hedefli saldırıları zorlaştırır.

#### Uygulanan Komutlar
```cmd
# Aktif (Administrator'ı yeniden adlandır)
wmic useraccount where "Name='{current_name}'" call Rename Name="{new_name}"

# Pasif (Eski adına geri döndür)
wmic useraccount where "Name='{new_name}'" call Rename Name="Administrator"
```

#### Güvenlik Faydaları
- ✅ Dictionary attack'ları zorlaştırır
- ✅ Automated scanning'i engeller
- ✅ Security through obscurity sağlar

#### Potansiyel Riskler
- ⚠️ Bazı uygulamalar Administrator hesabını arayabilir
- ⚠️ Documentation ve scriptler güncellenmeli

### 8. Parola Kilitlenme Politikası

**Risk Seviyesi:** 🔴 Yüksek  
**Kategori:** Kimlik Doğrulama

#### Açıklama
5 hatalı parola denemesinden sonra hesabı kilitleyerek brute force saldırılarını engeller.

#### Uygulanan Komutlar
```cmd
# Aktif (5 denemede kilitle)
net accounts /lockoutthreshold:5

# Pasif (Kilitlenmeyi devre dışı bırak)
net accounts /lockoutthreshold:0
```

#### Güvenlik Faydaları
- ✅ Brute force saldırılarını engeller
- ✅ Password spraying'i zorlaştırır
- ✅ Automated attack'ları yavaşlatır

#### Potansiyel Riskler
- ⚠️ Legitimate kullanıcılar kilitlenebilir
- ⚠️ DoS saldırısı olarak kullanılabilir

### 9. LM Hash'i Devre Dışı Bırak

**Risk Seviyesi:** 🔴 Yüksek  
**Kategori:** Kriptografi

#### Açıklama
LAN Manager (LM) hash'leri zayıf ve kolayca kırılabilir. Modern hash algoritmaları kullanılmalıdır.

#### Uygulanan Komutlar
```cmd
# Aktif (LM Hash'i devre dışı bırak)
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Lsa" /v NoLMHash /t REG_DWORD /d 1 /f

# Pasif (LM Hash'i etkinleştir)
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Lsa" /v NoLMHash /t REG_DWORD /d 0 /f
```

#### Güvenlik Faydaları
- ✅ Pass-the-hash saldırılarını zorlaştırır
- ✅ Rainbow table saldırılarını engeller
- ✅ Modern hash algoritmalarını zorlar

#### Potansiyel Riskler
- ⚠️ Çok eski sistemlerle uyumluluk sorunları
- ⚠️ Legacy authentication mekanizmaları etkilenebilir

### 10. Anonim Paylaşımları Kapat

**Risk Seviyesi:** 🔴 Yüksek  
**Kategori:** Ağ Paylaşımları

#### Açıklama
Anonim erişime izin veren ağ paylaşımlarını kapatarak bilgi sızıntısını engeller.

#### Uygulanan Komutlar
```cmd
# Aktif (Anonim paylaşımları kapat)
reg add "HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters" /v NullSessionShares /t REG_MULTI_SZ /f

# Pasif (Varsayılan ayarlara döndür)
reg delete "HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters" /v NullSessionShares /f
```

#### Güvenlik Faydaları
- ✅ Information disclosure'ı engeller
- ✅ Anonim enumeration'ı zorlaştırır
- ✅ Network reconnaissance'ı azaltır

#### Potansiyel Riskler
- ⚠️ Bazı uygulamalar anonim erişim gerektirebilir
- ⚠️ Inter-system communication etkilenebilir

## 🔐 Güvenlik En İyi Pratikleri

### Bağlantı Güvenliği

#### 1. Güçlü Kimlik Doğrulama
```bash
# Güçlü parola kullanın
- En az 12 karakter
- Büyük/küçük harf, rakam, özel karakter
- Dictionary kelimeler kullanmayın

# İki faktörlü kimlik doğrulama
- Mümkünse 2FA etkinleştirin
- Smart card authentication kullanın
```

#### 2. Ağ Güvenliği
```bash
# VPN kullanımı
- AD Hardening Tool'u VPN üzerinden kullanın
- Direct internet exposure'dan kaçının

# Firewall kuralları
- Sadece gerekli portları açık tutun
- Source IP kısıtlaması uygulayın
```

#### 3. Credential Management
```bash
# Credential güvenliği
- Parolaları plain text olarak saklamayın
- Encrypted credential store kullanın
- Regular password rotation yapın
```

### Uygulama Güvenliği

#### 1. Log Monitoring
```python
# Log dosyalarını düzenli kontrol edin
tail -f logs.txt | grep -E "(ERROR|WARNING|FAILED)"

# Şüpheli aktiviteleri izleyin
- Başarısız bağlantı denemeleri
- Beklenmeyen komut çalıştırmaları
- Yetki yükseltme denemeleri
```

#### 2. Network Monitoring
```bash
# Network trafiğini izleyin
netstat -an | grep 5985  # WinRM bağlantıları
tcpdump -i any port 5985  # WinRM trafiği

# Anormal trafik desenleri
- Çok fazla bağlantı denemesi
- Büyük data transfer'leri
- Beklenmeyen saatlerde aktivite
```

#### 3. Endpoint Güvenliği
```bash
# Hedef sistemlerde
- Antivirus güncel tutun
- Windows Update'leri uygulayın
- Event log'ları monitör edin
```

### İşlemsel Güvenlik

#### 1. Change Management
```bash
# Değişiklik yönetimi
- Tüm değişiklikleri dokümante edin
- Rollback planı hazırlayın
- Test ortamında önce deneyin
```

#### 2. Backup ve Recovery
```bash
# Sistem backup'ları
- Kritik ayarların backup'ını alın
- Recovery procedure'ları test edin
- Multiple backup location kullanın
```

#### 3. Incident Response
```bash
# Olay müdahale planı
- Güvenlik olayları için prosedür hazırlayın
- İletişim kanallarını belirleyin
- Escalation matrix oluşturun
```

## 🚨 Güvenlik Uyarıları

### Kritik Güvenlik Riskleri

#### 1. Credential Exposure
```bash
⚠️ RİSK: Parolalar memory'de plain text olarak saklanır
✅ ÇÖZüM: 
   - Uygulama kapatıldıktan sonra memory'yi temizleyin
   - Credential encryption implementasyonu ekleyin
   - Secure credential store kullanın
```

#### 2. Network Sniffing
```bash
⚠️ RİSK: WinRM trafiği HTTP üzerinden şifrelenmemiş gidebilir
✅ ÇÖZüM:
   - HTTPS WinRM listener kullanın
   - SSL sertifikası yapılandırın
   - TLS encryption etkinleştirin
```

#### 3. Privilege Escalation
```bash
⚠️ RİSK: Administrator yetkileri ile çalışma
✅ ÇÖZüM:
   - Principle of least privilege uygulayın
   - Dedicated service account kullanın
   - Regular privilege audit yapın
```

### Güvenlik Kontrol Listesi

#### Kurulum Öncesi
- [ ] Hedef sistem backup'ı alındı
- [ ] WinRM güvenli olarak yapılandırıldı
- [ ] Firewall kuralları uygun şekilde ayarlandı
- [ ] SSL sertifikası yapılandırıldı (opsiyonel)
- [ ] Monitoring sistemleri hazırlandı

#### Kullanım Sırasında
- [ ] Güçlü kimlik bilgileri kullanılıyor
- [ ] VPN bağlantısı aktif
- [ ] Log monitoring çalışıyor
- [ ] Sadece gerekli güvenlik ayarları seçiliyor
- [ ] Değişiklikler dokümante ediliyor

#### Kullanım Sonrası
- [ ] Bağlantı güvenli şekilde kapatıldı
- [ ] Log dosyaları kontrol edildi
- [ ] Credential'lar güvenli şekilde saklandı
- [ ] Yapılan değişiklikler doğrulandı
- [ ] System state dokümante edildi

## 🛠️ Güvenlik Araçları Entegrasyonu

### SIEM Entegrasyonu
```python
# Splunk/ELK Stack entegrasyonu için
import json
import requests

def send_to_siem(event_type, message, context):
    siem_payload = {
        "timestamp": datetime.now().isoformat(),
        "source": "AD_Hardening_Tool",
        "event_type": event_type,
        "message": message,
        "context": context
    }
    
    # SIEM endpoint'ine gönder
    requests.post("https://siem.company.com/api/events", 
                 json=siem_payload)
```

### Vulnerability Scanning
```bash
# Nmap ile port tarama
nmap -sV -sC 192.168.1.10

# OpenVAS/Nessus ile zafiyet tarama
# PowerShell DSC ile compliance check
```

### Configuration Management
```powershell
# PowerShell DSC ile configuration drift detection
Configuration ADHardeningBaseline {
    Node "localhost" {
        Registry DisableGuest {
            Key = "HKLM:\SAM\SAM\Domains\Account\Users\000001F5"
            ValueName = "F"
            Ensure = "Present"
        }
        
        # Diğer güvenlik ayarları...
    }
}
```

## 📊 Güvenlik Metrics

### KPI'lar (Key Performance Indicators)
```bash
# Güvenlik metrikleri
- Successful hardening tasks: %95+
- Failed authentication attempts: <5/day
- Network exposure time: <30 minutes
- Mean time to remediation: <1 hour
```

### Raporlama
```python
# Güvenlik raporu oluşturma
def generate_security_report():
    return {
        "hardening_tasks": {
            "total": len(HARDENING_TASKS),
            "applied": count_applied_tasks(),
            "success_rate": calculate_success_rate()
        },
        "connections": {
            "successful": count_successful_connections(),
            "failed": count_failed_connections(),
            "last_activity": get_last_activity()
        },
        "vulnerabilities": {
            "high": count_high_risk(),
            "medium": count_medium_risk(),
            "low": count_low_risk()
        }
    }
```

Bu güvenlik kılavuzu, AD Hardening Tool'u güvenli bir şekilde kullanmanız için kapsamlı bir rehber sağlar. Güvenlik, sürekli bir süreç olduğunu unutmayın ve düzenli olarak güvenlik posturunuzu gözden geçirin.
