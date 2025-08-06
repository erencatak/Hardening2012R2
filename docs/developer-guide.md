# Geliştirici Kılavuzu

Bu doküman AD Hardening Tool projesine katkıda bulunmak isteyen geliştiriciler için kapsamlı bir rehberdir.

## 🏗️ Proje Mimarisi

### MVC (Model-View-Controller) Tasarım Deseni

Proje MVC mimarisini takip eder ve aşağıdaki prensipler uygulanır:

```
📁 Project Structure
├── main.py              # Application entry point
├── models.py            # Data models & business logic
├── views.py             # UI components & presentation
├── controllers.py       # Business logic coordination
├── services.py          # External service integrations
├── config.py            # Configuration & constants
└── logger.py            # Logging system
```

### Dependency Injection Pattern

```python
# main.py içinde dependency injection örneği
def setup_dependencies(self) -> None:
    # Services
    network_scanner = NetworkScanner()
    winrm_service = WinRMService()
    
    # Views
    connection_view = ConnectionView(main_frame)
    hardening_view = HardeningTasksView(main_frame)
    
    # Controller (dependency injection)
    self.controller = ApplicationController(
        network_scanner=network_scanner,    # Interface injection
        winrm_service=winrm_service,       # Interface injection
        connection_view=connection_view,
        hardening_view=hardening_view
    )
```

### Interface-Based Design

```python
# services.py içinde interface tanımları
from abc import ABC, abstractmethod

class NetworkScannerInterface(ABC):
    @abstractmethod
    def scan_network(self, callback: Callable[[List[NetworkDevice]], None]) -> None:
        pass

class WinRMInterface(ABC):
    @abstractmethod
    def test_connection(self, config: ConnectionConfig) -> tuple[bool, str]:
        pass
    
    @abstractmethod
    def execute_command(self, config: ConnectionConfig, command: str) -> tuple[bool, str]:
        pass
```

## 🔧 Geliştirme Ortamı Kurulumu

### 1. Gereksinimler

```bash
# Python 3.8+ gerekli
python --version

# Git kurulumu
git --version

# IDE önerileri
- VS Code (önerilen)
- PyCharm Professional
- Sublime Text
```

### 2. Proje Klonlama

```bash
# Proje repository'sini klonla
git clone https://github.com/username/ad-hardening-tool.git
cd ad-hardening-tool

# Development branch'e geç
git checkout develop
```

### 3. Virtual Environment

```bash
# Virtual environment oluştur
python -m venv venv

# Aktifleştir (Linux/Mac)
source venv/bin/activate

# Aktifleştir (Windows)
venv\Scripts\activate
```

### 4. Dependencies

```bash
# Development dependencies
pip install -r requirements-dev.txt

# Production dependencies
pip install -r requirements.txt
```

### 5. Pre-commit Hooks

```bash
# Pre-commit hooks kur
pip install pre-commit
pre-commit install

# Manuel çalıştırma
pre-commit run --all-files
```

## 📝 Kod Standartları

### PEP 8 Compliance

```python
# Örnek: Doğru formatlanmış Python kodu
class NetworkScanner(NetworkScannerInterface):
    """Concrete implementation of network scanner"""
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self._devices: List[NetworkDevice] = []
    
    def scan_network(self, callback: Callable[[List[NetworkDevice]], None]) -> None:
        """Scan network asynchronously and call callback with results"""
        def scan_worker():
            devices = self._discover_devices()
            callback(devices)
        
        thread = threading.Thread(target=scan_worker, daemon=True)
        thread.start()
```

### Type Hints

```python
# Tüm fonksiyonlarda type hints kullanın
from typing import List, Optional, Callable, Dict, Any

def process_devices(devices: List[NetworkDevice], 
                   filter_fn: Optional[Callable[[NetworkDevice], bool]] = None) -> Dict[str, Any]:
    """Process devices with optional filtering"""
    filtered_devices = devices
    if filter_fn:
        filtered_devices = [d for d in devices if filter_fn(d)]
    
    return {
        "total": len(devices),
        "filtered": len(filtered_devices),
        "devices": filtered_devices
    }
```

### Docstrings

```python
def execute_hardening_tasks(self, config: ConnectionConfig, 
                           tasks: List[HardeningTask], 
                           task_config: TaskConfiguration) -> str:
    """Execute hardening tasks based on configuration.
    
    Args:
        config: WinRM connection configuration
        tasks: List of hardening tasks to execute
        task_config: Task configuration with enabled/disabled states
        
    Returns:
        String containing execution results and status
        
    Raises:
        ConnectionError: If WinRM connection fails
        ValidationError: If task configuration is invalid
        
    Example:
        >>> service = HardeningService(winrm_service)
        >>> result = service.execute_hardening_tasks(config, tasks, task_config)
        >>> print(result)
        "Guest hesabını devre dışı bırak: BAŞARILI\n..."
    """
```

### Error Handling

```python
# Specific exception handling
try:
    result = winrm_service.execute_command(config, command)
except ConnectionError as e:
    app_logger.log_connection_error(server, username, e)
    return False, "Bağlantı hatası"
except ValidationError as e:
    app_logger.log_validation_error("command", command, e)
    return False, "Komut doğrulama hatası"
except Exception as e:
    app_logger.log_error("Beklenmeyen hata", e, f"Command: {command}")
    return False, "Beklenmeyen hata oluştu"
```

## 🧪 Test Stratejisi

### Unit Tests

```python
# test_models.py
import unittest
from models import NetworkDevice, OSType, ConnectionConfig

class TestNetworkDevice(unittest.TestCase):
    def test_device_creation(self):
        device = NetworkDevice("192.168.1.10", OSType.WINDOWS)
        self.assertEqual(device.ip, "192.168.1.10")
        self.assertEqual(device.os_type, OSType.WINDOWS)
    
    def test_device_string_representation(self):
        device = NetworkDevice("192.168.1.10", OSType.WINDOWS)
        self.assertEqual(str(device), "192.168.1.10 - Windows")
    
    def test_from_ip_class_method(self):
        device = NetworkDevice.from_ip("10.0.0.1", OSType.ROUTER)
        self.assertEqual(device.ip, "10.0.0.1")
        self.assertEqual(device.os_type, OSType.ROUTER)

class TestConnectionConfig(unittest.TestCase):
    def test_valid_config(self):
        config = ConnectionConfig("192.168.1.10", "Administrator", "password")
        self.assertTrue(config.is_valid())
    
    def test_invalid_config(self):
        config = ConnectionConfig("", "Administrator", "password")
        self.assertFalse(config.is_valid())
    
    def test_get_server_ip(self):
        config = ConnectionConfig("192.168.1.10 - Windows", "user", "pass")
        self.assertEqual(config.get_server_ip(), "192.168.1.10")

if __name__ == '__main__':
    unittest.main()
```

### Integration Tests

```python
# test_services.py
import unittest
from unittest.mock import Mock, patch
from services import NetworkScanner, WinRMService
from models import ConnectionConfig

class TestNetworkScanner(unittest.TestCase):
    def setUp(self):
        self.scanner = NetworkScanner()
    
    @patch('subprocess.run')
    def test_arp_scan(self, mock_run):
        # Mock ARP table output
        mock_run.return_value.stdout = """
        Interface: 192.168.1.100 --- 0x2
          Internet Address      Physical Address      Type
          192.168.1.1          aa-bb-cc-dd-ee-ff     dynamic
          192.168.1.10         11-22-33-44-55-66     dynamic
        """
        mock_run.return_value.returncode = 0
        
        devices = self.scanner._scan_arp_table()
        self.assertGreater(len(devices), 0)
        self.assertEqual(devices[0].ip, "192.168.1.1")

class TestWinRMService(unittest.TestCase):
    def setUp(self):
        self.service = WinRMService()
        self.config = ConnectionConfig("192.168.1.10", "test", "test")
    
    @patch('winrm.Session')
    def test_successful_connection(self, mock_session_class):
        # Mock successful WinRM session
        mock_session = Mock()
        mock_session.run_ps.return_value.status_code = 0
        mock_session.run_ps.return_value.std_out = b"test\\administrator"
        mock_session_class.return_value = mock_session
        
        success, message = self.service.test_connection(self.config)
        self.assertTrue(success)
        self.assertIn("Bağlandı", message)
    
    @patch('winrm.Session')
    def test_failed_connection(self, mock_session_class):
        # Mock failed WinRM session
        mock_session_class.side_effect = Exception("Connection failed")
        
        success, message = self.service.test_connection(self.config)
        self.assertFalse(success)
        self.assertIn("Bağlanamadı", message)
```

### UI Tests

```python
# test_views.py
import unittest
import tkinter as tk
import customtkinter as ctk
from views import ConnectionView, ToastNotification
from models import NetworkDevice, OSType

class TestConnectionView(unittest.TestCase):
    def setUp(self):
        self.root = ctk.CTk()
        self.connection_view = ConnectionView(self.root)
        self.frame = self.connection_view.create()
    
    def test_view_creation(self):
        self.assertIsNotNone(self.frame)
        self.assertIsNotNone(self.connection_view.server_combobox)
        self.assertIsNotNone(self.connection_view.username_entry)
        self.assertIsNotNone(self.connection_view.password_entry)
    
    def test_device_update(self):
        devices = [
            NetworkDevice("192.168.1.10", OSType.WINDOWS),
            NetworkDevice("192.168.1.1", OSType.ROUTER)
        ]
        
        self.connection_view.update_devices(devices)
        values = self.connection_view.server_combobox.cget("values")
        self.assertIn("192.168.1.10 - Windows", values)
        self.assertIn("192.168.1.1 - Router/Network Device", values)
    
    def tearDown(self):
        self.root.destroy()

class TestToastNotification(unittest.TestCase):
    def setUp(self):
        self.root = ctk.CTk()
        self.toast = ToastNotification(self.root)
    
    def test_toast_creation(self):
        # Toast creation'ı test etmek GUI automation gerektirir
        # Bu gerçek UI testlerde selenium benzeri tools kullanılır
        pass
    
    def tearDown(self):
        self.root.destroy()
```

### Test Coverage

```bash
# Coverage raporu
pip install coverage
coverage run -m unittest discover tests/
coverage report
coverage html  # HTML rapor oluştur
```

## 🚀 Build ve Deployment

### Development Build

```bash
# Development modunda çalıştır
python main.py --debug

# Hot reload ile development
# watchdog library kullanılabilir
pip install watchdog
python dev_server.py
```

### Production Build

```bash
# PyInstaller ile executable oluştur
pip install pyinstaller

pyinstaller --onefile \
            --windowed \
            --add-data "config.py;." \
            --icon=icon.ico \
            main.py
```

### Docker Build

```dockerfile
# Dockerfile
FROM python:3.9-slim

# System dependencies
RUN apt-get update && apt-get install -y \
    python3-tk \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY . .

# Run application
CMD ["python", "main.py"]
```

```bash
# Docker build ve run
docker build -t ad-hardening-tool .
docker run -it --rm \
    -e DISPLAY=$DISPLAY \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    ad-hardening-tool
```

## 📊 Monitoring ve Debugging

### Logging Strategy

```python
# logger.py enhancement for development
import logging
import sys

class DevLogger(AppLogger):
    def __init__(self, debug_mode: bool = False):
        super().__init__()
        if debug_mode:
            # Console handler for development
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
    
    def log_performance(self, operation: str, duration: float):
        """Log performance metrics"""
        self.log_info(f"PERFORMANCE: {operation} took {duration:.2f}s")
```

### Performance Monitoring

```python
# performance.py
import time
import functools
from typing import Callable

def measure_time(func: Callable) -> Callable:
    """Decorator to measure function execution time"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        # Log performance
        duration = end_time - start_time
        app_logger.log_performance(func.__name__, duration)
        
        return result
    return wrapper

# Kullanım
@measure_time
def scan_network(self, callback):
    # Network scanning logic
    pass
```

### Memory Profiling

```python
# memory_profiler kullanımı
pip install memory-profiler psutil

# @profile decorator ile fonksiyonları işaretle
@profile
def memory_intensive_function():
    # Memory kullanımını analyze et
    pass

# Run with:
# python -m memory_profiler main.py
```

## 🔌 Plugin Sistemi

### Plugin Interface

```python
# plugins/plugin_interface.py
from abc import ABC, abstractmethod
from typing import Dict, Any

class PluginInterface(ABC):
    """Base interface for all plugins"""
    
    @abstractmethod
    def get_name(self) -> str:
        """Return plugin name"""
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """Return plugin version"""
        pass
    
    @abstractmethod
    def initialize(self, app_context: Dict[str, Any]) -> None:
        """Initialize plugin with application context"""
        pass
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """Execute plugin main functionality"""
        pass

class HardeningPlugin(PluginInterface):
    """Interface for hardening plugins"""
    
    @abstractmethod
    def get_hardening_tasks(self) -> List[HardeningTask]:
        """Return list of hardening tasks provided by this plugin"""
        pass
```

### Sample Plugin

```python
# plugins/custom_hardening_plugin.py
from plugin_interface import HardeningPlugin
from models import HardeningTask

class CustomHardeningPlugin(HardeningPlugin):
    def get_name(self) -> str:
        return "Custom Security Plugin"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def initialize(self, app_context):
        self.logger = app_context.get('logger')
        self.config = app_context.get('config')
    
    def execute(self, *args, **kwargs):
        return "Custom plugin executed"
    
    def get_hardening_tasks(self):
        return [
            HardeningTask(
                name="Custom Security Task",
                commands={
                    "Aktif": "powershell -Command 'Write-Host Custom Task Active'",
                    "Pasif": "powershell -Command 'Write-Host Custom Task Passive'"
                }
            )
        ]
```

### Plugin Manager

```python
# plugin_manager.py
import importlib
import os
from typing import List, Dict
from plugins.plugin_interface import PluginInterface

class PluginManager:
    def __init__(self, plugin_dir: str = "plugins"):
        self.plugin_dir = plugin_dir
        self.plugins: Dict[str, PluginInterface] = {}
    
    def discover_plugins(self) -> None:
        """Discover and load all plugins"""
        for filename in os.listdir(self.plugin_dir):
            if filename.endswith('.py') and not filename.startswith('__'):
                module_name = filename[:-3]
                try:
                    module = importlib.import_module(f"plugins.{module_name}")
                    
                    # Find plugin classes
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, PluginInterface) and 
                            attr != PluginInterface):
                            plugin_instance = attr()
                            self.plugins[plugin_instance.get_name()] = plugin_instance
                            
                except Exception as e:
                    print(f"Failed to load plugin {module_name}: {e}")
    
    def get_plugin(self, name: str) -> PluginInterface:
        return self.plugins.get(name)
    
    def get_all_plugins(self) -> List[PluginInterface]:
        return list(self.plugins.values())
```

## 📚 API Documentation

### Swagger/OpenAPI Integration

```python
# api/swagger_config.py
from flask import Flask
from flask_restx import Api

app = Flask(__name__)
api = Api(app, doc='/docs/', title='AD Hardening Tool API')

# Model definitions
hardening_task_model = api.model('HardeningTask', {
    'name': fields.String(required=True, description='Task name'),
    'commands': fields.Raw(required=True, description='Command dictionary'),
    'requires_input': fields.Boolean(description='Whether task requires input')
})

# API endpoints
@api.route('/api/v1/hardening/tasks')
class HardeningTasksAPI(Resource):
    @api.marshal_list_with(hardening_task_model)
    def get(self):
        """Get all available hardening tasks"""
        return hardening_tasks
```

### API Client

```python
# api_client.py
import requests
from typing import List, Dict

class ADHardeningAPIClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {"Authorization": f"Bearer {api_key}"}
    
    def get_hardening_tasks(self) -> List[Dict]:
        """Get available hardening tasks"""
        response = requests.get(
            f"{self.base_url}/api/v1/hardening/tasks",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def execute_hardening(self, server: str, tasks: List[str]) -> Dict:
        """Execute hardening tasks on server"""
        payload = {
            "server": server,
            "tasks": tasks
        }
        response = requests.post(
            f"{self.base_url}/api/v1/hardening/execute",
            json=payload,
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
```

## 🔄 Continuous Integration

### GitHub Actions

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.8, 3.9, 3.10]
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v2
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements-dev.txt
    
    - name: Lint with flake8
      run: |
        flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
    
    - name: Type check with mypy
      run: |
        mypy .
    
    - name: Test with pytest
      run: |
        pytest tests/ --cov=. --cov-report=xml
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v1
      with:
        file: ./coverage.xml
```

### Pre-commit Configuration

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.0.1
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
  
  - repo: https://github.com/psf/black
    rev: 21.12b0
    hooks:
      - id: black
        language_version: python3
  
  - repo: https://github.com/pycqa/isort
    rev: 5.10.1
    hooks:
      - id: isort
        args: ["--profile", "black"]
  
  - repo: https://github.com/pycqa/flake8
    rev: 4.0.1
    hooks:
      - id: flake8
        additional_dependencies: [flake8-docstrings]
  
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v0.931
    hooks:
      - id: mypy
        additional_dependencies: [types-requests]
```

## 📖 Documentation

### Sphinx Documentation

```python
# docs/conf.py
import os
import sys
sys.path.insert(0, os.path.abspath('..'))

project = 'AD Hardening Tool'
copyright = '2024, Shecker'
author = 'Shecker'

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.napoleon',
    'sphinx_rtd_theme'
]

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']

# Napoleon settings
napoleon_google_docstring = True
napoleon_numpy_docstring = True
napoleon_include_init_with_doc = False
```

### API Documentation Generation

```bash
# Sphinx ile API documentation oluştur
sphinx-apidoc -o docs/ .
cd docs/
make html

# Otomatik documentation update
sphinx-autobuild . _build/html
```

Bu geliştirici kılavuzu, AD Hardening Tool projesine profesyonel bir şekilde katkıda bulunmanız için gereken tüm bilgileri sağlar. Kod kalitesi, test coverage ve documentation standartlarını koruyarak proje gelişimine destek olabilirsiniz.
