# logger.py - Logging System
"""
Logging system for application errors and events
"""

import logging
import os
from datetime import datetime
from typing import Optional
import traceback


class AppLogger:
    """Application logging system"""
    
    def __init__(self, log_file: str = "logs.txt", max_file_size: int = 5 * 1024 * 1024):  # 5MB
        self.log_file = log_file
        self.max_file_size = max_file_size
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup logger configuration"""
        # Create logger
        self.logger = logging.getLogger('AD_Hardening_Tool')
        self.logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        try:
            # Rotate log file if it's too large
            self._rotate_log_if_needed()
            
            file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        except Exception as e:
            print(f"Log dosyası oluşturulamadı: {e}")
    
    def _rotate_log_if_needed(self):
        """Rotate log file if it exceeds max size"""
        try:
            if os.path.exists(self.log_file):
                file_size = os.path.getsize(self.log_file)
                if file_size > self.max_file_size:
                    # Backup current log
                    backup_name = f"{self.log_file}.old"
                    if os.path.exists(backup_name):
                        os.remove(backup_name)
                    os.rename(self.log_file, backup_name)
        except Exception:
            pass
    
    def log_info(self, message: str, context: Optional[str] = None):
        """Log info message"""
        full_message = f"{message}"
        if context:
            full_message += f" | Context: {context}"
        self.logger.info(full_message)
    
    def log_warning(self, message: str, context: Optional[str] = None):
        """Log warning message"""
        full_message = f"{message}"
        if context:
            full_message += f" | Context: {context}"
        self.logger.warning(full_message)
    
    def log_error(self, message: str, exception: Optional[Exception] = None, context: Optional[str] = None):
        """Log error message with optional exception details"""
        full_message = f"{message}"
        
        if context:
            full_message += f" | Context: {context}"
        
        if exception:
            full_message += f" | Exception: {str(exception)}"
            # Add traceback for debugging
            tb_str = traceback.format_exc()
            full_message += f" | Traceback: {tb_str}"
        
        self.logger.error(full_message)
    
    def log_connection_error(self, server: str, username: str, exception: Exception):
        """Log connection specific errors"""
        self.log_error(
            f"WinRM bağlantı hatası",
            exception=exception,
            context=f"Server: {server}, User: {username}"
        )
    
    def log_command_error(self, command: str, exception: Exception):
        """Log command execution errors"""
        self.log_error(
            f"Komut çalıştırma hatası",
            exception=exception,
            context=f"Command: {command}"
        )
    
    def log_hardening_error(self, task_name: str, exception: Exception):
        """Log hardening task errors"""
        self.log_error(
            f"Güvenlik ayarı hatası",
            exception=exception,
            context=f"Task: {task_name}"
        )
    
    def log_validation_error(self, field: str, value: str, exception: Exception):
        """Log validation errors"""
        self.log_error(
            f"Doğrulama hatası",
            exception=exception,
            context=f"Field: {field}, Value: {value}"
        )
    
    def log_network_scan(self, devices_found: int):
        """Log network scan results"""
        self.log_info(f"Ağ taraması tamamlandı - {devices_found} cihaz bulundu")
    
    def log_session_start(self):
        """Log application session start"""
        self.log_info("=" * 60)
        self.log_info("AD Hardening Tool - Oturum başlatıldı")
        self.log_info("=" * 60)
    
    def get_user_friendly_message(self, error_type: str, exception: Exception) -> str:
        """Get user-friendly error message based on error type and exception"""
        error_messages = {
            "connection": {
                "default": "Sunucu bağlantısı kurulamadı",
                "timeout": "Bağlantı zaman aşımına uğradı",
                "auth": "Kullanıcı adı veya şifre hatalı",
                "network": "Ağ bağlantısı sorunu",
                "credentials": "Kimlik bilgileri reddedildi",
                "winrm": "WinRM servisi yanıt vermiyor",
            },
            "command": {
                "default": "Komut çalıştırılamadı",
                "permission": "Yetki eksikliği",
                "syntax": "Komut sözdizimi hatası",
                "credentials": "Kimlik doğrulama hatası",
            },
            "hardening": {
                "default": "Güvenlik ayarı uygulanamadı",
                "permission": "Administrator yetkisi gerekli",
                "policy": "Grup politikası çakışması",
            },
            "validation": {
                "default": "Girilen bilgi geçersiz",
                "length": "Karakter sayısı uygun değil",
                "format": "Format uygun değil",
            }
        }
        
        # Get exception message in lowercase for keyword matching
        exc_str = str(exception).lower()
        
        # Get base messages for error type
        messages = error_messages.get(error_type, {"default": "Bir hata oluştu"})
        
        # Try to match specific error patterns
        if "timeout" in exc_str or "timed out" in exc_str:
            return messages.get("timeout", messages["default"])
        elif "credentials were rejected" in exc_str or "rejected by the server" in exc_str:
            return messages.get("credentials", messages.get("auth", messages["default"]))
        elif "auth" in exc_str or "unauthorized" in exc_str or "401" in exc_str:
            return messages.get("auth", messages["default"])
        elif "permission" in exc_str or "access denied" in exc_str or "403" in exc_str:
            return messages.get("permission", messages["default"])
        elif "network" in exc_str or "connection refused" in exc_str or "unreachable" in exc_str:
            return messages.get("network", messages["default"])
        elif "winrm" in exc_str or "wsman" in exc_str or "5985" in exc_str:
            return messages.get("winrm", messages["default"])
        elif "syntax" in exc_str or "invalid" in exc_str:
            return messages.get("syntax", messages.get("format", messages["default"]))
        else:
            return messages["default"]


# Global logger instance
app_logger = AppLogger()
