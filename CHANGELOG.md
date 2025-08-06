# AD Hardening Tool - Changelog

Bu dosya projenin versiyon geçmişini ve değişikliklerini detaylandırır.

## [Unreleased] - Gelecek Özellikler

### Planned Features
- [ ] HTTPS/SSL WinRM desteği
- [ ] Multi-server batch işlemleri  
- [ ] Configuration export/import
- [ ] Scheduled task automation
- [ ] Advanced reporting dashboard

---

## [1.0.0] - 2024-08-07 - İlk Stable Release

### 🎉 Major Features
- **Modern GUI**: CustomTkinter tabanlı kullanıcı dostu arayüz
- **Network Discovery**: Otomatik ağ tarama ve cihaz keşfi (ARP + Ping)
- **WinRM Integration**: Güvenli Windows Remote Management bağlantısı
- **Security Hardening**: 10 farklı güvenlik ayarı otomasyonu
- **Terminal Emulator**: Uzak PowerShell komut çalıştırma
- **Toast Notifications**: Gerçek zamanlı durum bildirimleri
- **Comprehensive Logging**: Detaylı işlem kayıtları ve hata raporlama
- **MVC Architecture**: Temiz ve sürdürülebilir kod yapısı

### 🔒 Security Features
- Guest hesabını devre dışı bırakma
- RDP bağlantılarını kapatma  
- SMBv1 protokolünü devre dışı bırakma
- Windows Firewall etkinleştirme
- USB Autoplay'i engelleme
- PowerShell script kısıtlaması
- Administrator hesabını yeniden adlandırma
- Parola kilitlenme politikası (5 deneme)
- LM Hash devre dışı bırakma
- Anonim ağ paylaşımlarını kapatma

### 🎨 User Interface
- **Adaptive Theming**: Sistem temasına otomatik uyum
- **Responsive Design**: Esnek ve kullanıcı dostu arayüz
- **Progress Tracking**: Real-time işlem takibi
- **Multi-level Toast System**: Hiyerarşik bildirimler
- **Terminal Interface**: Embedded PowerShell terminali

### 🔧 Technical Features
- **Dependency Injection**: Modüler ve test edilebilir mimari
- **Interface-based Design**: Loosely coupled bileşenler
- **Async Operations**: Non-blocking UI ile background işlemler
- **Multi-encoding Support**: Türkçe karakter desteği
- **Error Recovery**: Kapsamlı hata yönetimi ve recovery
- **Memory Management**: Efficient resource kullanımı

### 📊 Monitoring & Logging
- **Structured Logging**: Detaylı log kategorileri
- **User-friendly Messages**: Teknik olmayan kullanıcılar için uygun mesajlar
- **Performance Metrics**: İşlem süresi ve başarı oranları
- **Session Tracking**: Kullanıcı oturumu izleme
- **Error Analytics**: Hata pattern analizi

---

## [0.3.0] - 2024-08-05 - Beta Release

### Added
- Toast notification sistemi
- Terminal view ile PowerShell entegrasyonu
- Kapsamlı logging sistemi
- User-friendly error messages
- Administrator hesabı otomatik tespiti

### Changed
- MVC mimarisine geçiş
- Interface-based dependency injection
- Improved network scanning algoritması
- Enhanced WinRM authentication strategies

### Fixed
- Memory leak sorunları
- UI threading sorunları
- Network timeout handling
- Character encoding sorunları

---

## [0.2.0] - 2024-08-03 - Alpha Release

### Added
- Network scanning functionality
- WinRM bağlantı testi
- Temel güvenlik ayarları (5 adet)
- Configuration management
- Theme support (Light/Dark)

### Changed
- Code organization (models/views/services ayrımı)
- Improved error handling
- Better user experience

### Fixed
- Connection stability sorunları
- GUI responsiveness
- Cross-platform compatibility

---

## [0.1.0] - 2024-08-01 - Initial Release

### Added
- Temel GUI framework (CustomTkinter)
- WinRM connection setup
- Basic hardening tasks
- Configuration file support
- Initial logging implementation

### Technical Details
- Python 3.8+ compatibility
- Windows Server 2012 R2+ support
- Ubuntu/Linux client support
- Basic error handling

---

## Version Naming Convention

Proje [Semantic Versioning](https://semver.org/) kullanır:

```
MAJOR.MINOR.PATCH

MAJOR: Breaking changes, API değişiklikleri
MINOR: Yeni özellikler, backward compatible
PATCH: Bug fixes, küçük iyileştirmeler
```

## Feature Categories

### 🎉 Major Features
Büyük yeni özellikler ve önemli gelişmeler

### 🔒 Security Features  
Güvenlik ile ilgili yeni özellikler ve iyileştirmeler

### 🎨 User Interface
Kullanıcı arayüzü değişiklikleri ve iyileştirmeler

### 🔧 Technical Features
Arkada plan teknik iyileştirmeler ve optimizasyonlar

### 📊 Monitoring & Logging
İzleme, logging ve analytics özellikleri

### 🐛 Bug Fixes
Hata düzeltmeleri ve stability iyileştirmeleri

### 🚀 Performance
Performans optimizasyonları

### 📚 Documentation
Dokümantasyon güncellemeleri

## Migration Guides

### 0.3.x → 1.0.0
- No breaking changes
- Configuration dosyaları otomatik migrate edilir
- Log format değişiklikleri (geriye uyumlu)

### 0.2.x → 0.3.x
- MVC mimarisi: Manuel kod güncellemesi gerekebilir
- Config format değişikliği: `config.py` güncellenmeli
- Logging API değişikliği: Log calls güncellemeli

### 0.1.x → 0.2.x
- Services ayrımı: Import paths değişti
- View structure: GUI kodu refactor edildi
- Config location: Configuration dosya yeri değişti

## Known Issues

### Current Version (1.0.0)
- WinRM HTTPS desteği eksik (HTTP-only)
- Credential encryption bulunmuyor
- Multi-server paralel işlem desteklenmiyor
- Plugin sistemi henüz implementasyonda değil

### Resolved Issues
- ✅ Memory leak (0.3.0'da çözüldü)
- ✅ Character encoding (0.3.0'da çözüldü)  
- ✅ Network scanning performance (0.2.0'da çözüldü)
- ✅ UI freezing (0.2.0'da çözüldü)

## Contribution History

### Core Contributors
- **Shecker** - Project Lead, Core Development
- **Community** - Bug reports, feature requests, testing

### Major Contributions
- Initial architecture design
- WinRM integration implementation
- Security hardening tasks definition
- UI/UX design and implementation
- Documentation and testing framework

## Future Roadmap

### Short Term (v1.1.x)
- HTTPS WinRM support
- Credential encryption
- Configuration import/export
- Batch operation mode

### Medium Term (v1.2.x)
- Multi-server management
- Plugin system
- Advanced reporting
- API interface

### Long Term (v2.x)
- Web interface
- Database backend
- Enterprise features
- Cloud integration

---

**Not**: Bu changelog [Keep a Changelog](https://keepachangelog.com/) formatını takip eder ve [Semantic Versioning](https://semver.org/) kullanır.
