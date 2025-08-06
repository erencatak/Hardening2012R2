# Katkıda Bulunma Kılavuzu

AD Hardening Tool projesine katkıda bulunduğunuz için teşekkür ederiz! Bu rehber, projeye nasıl katkıda bulunabileceğinizi açıklar.

## 🤝 Katkı Türleri

### 1. Bug Raporları
- Sorunları GitHub Issues'da bildirin
- Detaylı açıklama ve repro adımları sağlayın
- Log dosyalarını ekleyin (kişisel bilgileri çıkararak)

### 2. Özellik Önerileri
- Yeni özellik fikirlerinizi paylaşın
- Use case'leri ve faydalarını açıklayın
- Mockup veya wireframe ekleyin (varsa)

### 3. Kod Katkıları
- Bug fixes
- Yeni özellikler
- Performans iyileştirmeleri
- Test coverage artırma

### 4. Dokümantasyon
- README güncellemeleri
- API dokümantasyonu
- Tutorial ve rehberler
- Çeviri katkıları

## 📋 Katkı Süreci

### 1. Repository'yi Fork Edin

```bash
# GitHub'da fork butonu ile fork edin
# Fork'unuzu clone edin
git clone https://github.com/YOUR_USERNAME/ad-hardening-tool.git
cd ad-hardening-tool

# Upstream remote ekleyin
git remote add upstream https://github.com/original/ad-hardening-tool.git
```

### 2. Development Environment Kurun

```bash
# Virtual environment oluşturun
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Dependencies kurun
pip install -r requirements-dev.txt

# Pre-commit hooks kurun
pre-commit install
```

### 3. Feature Branch Oluşturun

```bash
# Güncel kodu çekin
git checkout main
git pull upstream main

# Feature branch oluşturun
git checkout -b feature/your-feature-name
# veya
git checkout -b bugfix/issue-number
```

### 4. Değişikliklerinizi Yapın

#### Kod Standartları
- [PEP 8](https://pep8.org/) Python stil kılavuzunu takip edin
- Type hints kullanın
- Docstring'ler ekleyin
- Unit testler yazın

#### Commit Mesajları
```
type(scope): short description

Detailed description of what was changed and why.

Fixes #123
```

**Commit Types:**
- `feat`: Yeni özellik
- `fix`: Bug fix
- `docs`: Dokümantasyon değişikliği
- `style`: Code formatting (logic değişikliği yok)
- `refactor`: Code refactoring
- `test`: Test ekleme/düzeltme
- `chore`: Build/tooling değişiklikleri

#### Test Yazma
```python
# test_your_feature.py
import unittest
from your_module import YourClass

class TestYourFeature(unittest.TestCase):
    def setUp(self):
        self.instance = YourClass()
    
    def test_feature_functionality(self):
        result = self.instance.your_method()
        self.assertEqual(result, expected_value)
    
    def test_edge_case(self):
        with self.assertRaises(ValueError):
            self.instance.invalid_method()
```

### 5. Pre-commit Checks Çalıştırın

```bash
# Automated checks
pre-commit run --all-files

# Manual checks
flake8 .
mypy .
pytest tests/

# Coverage raporu
pytest --cov=. --cov-report=html
```

### 6. Pull Request Gönderin

```bash
# Değişiklikleri push edin
git push origin feature/your-feature-name

# GitHub'da Pull Request oluşturun
```

## 📝 Pull Request Template

GitHub'da otomatik olarak aşağıdaki template kullanılır:

```markdown
## Değişiklik Özeti
Kısa ve net açıklama.

## Değişiklik Türü
- [ ] Bug fix (breaking olmayan değişiklik)
- [ ] Yeni özellik (breaking olmayan değişiklik)
- [ ] Breaking change (var olan functionality'yi etkiler)
- [ ] Dokümantasyon güncellemesi

## Test Edildi mi?
- [ ] Evet, local testler geçiyor
- [ ] Unit testler eklendi/güncellendi
- [ ] Integration testler çalıştırıldı

## Checklist
- [ ] Kod PEP 8 standartlarına uygun
- [ ] Self-review yapıldı
- [ ] Docstring'ler eklendi
- [ ] Testler eklendi
- [ ] CHANGELOG.md güncellendi (gerekiyorsa)

## Screenshots (varsa)
Görsel değişiklikler için screenshot ekleyin.

## İlgili Issue'lar
Fixes #(issue number)
```

## 🔍 Code Review Süreci

### Review Kriterleri
1. **Functionality**: Kod istenen şekilde çalışıyor mu?
2. **Code Quality**: Temiz, okunabilir ve maintainable mı?
3. **Tests**: Yeterli test coverage var mı?
4. **Documentation**: Gerekli dokümantasyon eklendi mi?
5. **Performance**: Performance etkisi var mı?
6. **Security**: Güvenlik açığı oluşturuyor mu?

### Review Yorumları
- **Approve**: Değişiklik onaylandı
- **Request Changes**: Değişiklik gerekli
- **Comment**: Öneri/soru

### Response Süresi
- Maintainer'lar 2-3 iş günü içinde yanıtlar
- Community review'ları encouraged
- Critical bug'lar için hızlı review

## 🚨 Bug Raporu Şablonu

```markdown
**Bug Açıklaması**
Bug'ın kısa ve net açıklaması.

**Yeniden Üretme Adımları**
1. '...' yap
2. '...' tıkla  
3. Hatayı gör

**Beklenen Davranış**
Ne olmasını bekliyordunuz.

**Gerçek Davranış**
Ne oldu.

**Screenshots**
Mümkünse ekran görüntüsü ekleyin.

**Environment:**
 - OS: [e.g. Ubuntu 20.04]
 - Python Version: [e.g. 3.8.5]
 - AD Hardening Tool Version: [e.g. 1.0.0]

**Log Output**
```
Relevantlogoutputburaya
```

**Ek Bilgiler**
Başka relevant bilgi.
```

## 💡 Özellik Önerisi Şablonu

```markdown
**Özellik Açıklaması**
Özelliğin kısa açıklaması.

**Problem**
Bu özellik hangi problemi çözüyor?

**Önerilen Çözüm**
Bu özellik nasıl çalışmalı?

**Alternatifler**
Başka hangi çözümler değerlendirildi?

**Use Cases**
- Use case 1
- Use case 2

**Ek Bilgiler**
Mockup, diagram vs.
```

## 🏷️ Issue Labels

### Type Labels
- `bug`: Bir şeyler çalışmıyor
- `enhancement`: Yeni özellik/iyileştirme
- `documentation`: Dokümantasyon iyileştirmesi
- `question`: Soru
- `help wanted`: Yardım isteniyor

### Priority Labels
- `priority: high`: Yüksek öncelik
- `priority: medium`: Orta öncelik  
- `priority: low`: Düşük öncelik

### Status Labels
- `status: in progress`: Üzerinde çalışılıyor
- `status: needs review`: Review bekliyor
- `status: blocked`: Engellenmiş

### Difficulty Labels
- `good first issue`: Yeni contributor'lar için
- `difficulty: easy`: Kolay
- `difficulty: medium`: Orta
- `difficulty: hard`: Zor

## 🎯 Contribution Guidelines

### DO's ✅
- Issue açmadan önce mevcut issue'ları kontrol edin
- Kod değişikliklerini test edin
- Küçük, focused PR'lar gönderin
- Descriptive commit mesajları yazın
- Dokümantasyonu güncel tutun
- Community guidelines'ları takip edin

### DON'Ts ❌
- Büyük, monolithic PR'lar göndermeyin
- Breaking changes yapmadan önce discuss etmeyin
- Test yazmadan kod göndermeyin
- Code style guidelines'ı ignore etmeyin
- Offensive language kullanmayın

## 🏆 Recognition

### Contributors
Tüm contributor'lar README.md dosyasında listelenir.

### Maintainer Yolu
Aktif contributor'lar maintainer olabilir:
1. Consistent contribution (3+ ay)
2. Code quality ve community participation
3. Mevcut maintainer'ların onayı

## 📞 İletişim

### Channels
- **GitHub Issues**: Bug report, feature request
- **GitHub Discussions**: Genel sorular, iddialar
- **Email**: shecker@example.com (private matters)

### Response Times
- **Bug Reports**: 1-2 iş günü
- **Feature Requests**: 3-5 iş günü
- **PR Reviews**: 2-3 iş günü
- **Questions**: 1-2 iş günü

## 📚 Ek Kaynaklar

### Development
- [Python Style Guide](https://pep8.org/)
- [Git Best Practices](https://git-scm.com/book)
- [Testing Best Practices](https://docs.python.org/3/library/unittest.html)

### Project Specific
- [API Reference](docs/api-reference.md)
- [Developer Guide](docs/developer-guide.md)
- [Security Guide](docs/security-guide.md)

## 🙏 Teşekkürler

Bu projeye katkıda bulunan herkese teşekkür ederiz! Sizin katkılarınız bu projeyi daha iyi hale getiriyor.

### Top Contributors
- @shecker - Project Lead
- @contributor1 - Feature Development
- @contributor2 - Documentation
- @contributor3 - Testing

---

**Önemli**: Bu projeye katkıda bulunarak, katkılarınızın MIT lisansı altında yayınlanmasını kabul etmiş olursunuz.
