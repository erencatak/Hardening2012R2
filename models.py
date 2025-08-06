# models.py - Data Models and Business Logic
"""
Data models and business logic classes
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum
import re


class TaskState(Enum):
    """Enum for hardening task states"""
    ACTIVE = "Aktif"
    PASSIVE = "Pasif"


class OSType(Enum):
    """Enum for operating system types"""
    WINDOWS = "Windows"
    LINUX = "Linux/Unix"
    ROUTER = "Router/Network Device"
    UNKNOWN = "Unknown"


@dataclass
class NetworkDevice:
    """Data class for network devices"""
    ip: str
    os_type: OSType
    hostname: Optional[str] = None
    
    def __str__(self) -> str:
        return f"{self.ip} - {self.os_type.value}"
    
    @classmethod
    def from_ip(cls, ip: str, os_type: OSType = OSType.UNKNOWN) -> 'NetworkDevice':
        """Create NetworkDevice from IP address"""
        return cls(ip=ip, os_type=os_type)


@dataclass
class HardeningTask:
    """Data class for hardening tasks"""
    name: str
    commands: Dict[str, str]
    requires_input: bool = False
    
    def get_command(self, state: TaskState, **kwargs) -> str:
        """Get command for specific state with parameter substitution"""
        command = self.commands[state.value]
        if kwargs:
            return command.format(**kwargs)
        return command


@dataclass
class ConnectionConfig:
    """Data class for connection configuration"""
    server: str
    username: str
    password: str
    
    def is_valid(self) -> bool:
        """Check if configuration is valid"""
        return bool(self.server and self.username and self.password)
    
    def get_server_ip(self) -> str:
        """Extract IP address from server string"""
        if self.server:
            ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', self.server)
            if ip_match:
                return ip_match.group(1)
        return self.server


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class AdminNameValidator:
    """Validator for administrator names"""
    
    @staticmethod
    def validate(name: str) -> None:
        """Validate administrator name"""
        if not name or len(name) < 3:
            raise ValidationError("Admin adı en az 3 karakter olmalıdır!")
        
        if not name.replace("_", "").replace("-", "").isalnum():
            raise ValidationError("Admin adı sadece harf, rakam, '_' ve '-' karakterleri içerebilir!")


class TaskConfiguration:
    """Configuration for hardening tasks"""
    
    def __init__(self):
        self.selected_tasks: Dict[int, bool] = {}
        self.admin_new_name: Optional[str] = None
    
    def set_task_state(self, task_index: int, enabled: bool) -> None:
        """Set task state"""
        self.selected_tasks[task_index] = enabled
    
    def is_task_enabled(self, task_index: int) -> bool:
        """Check if task is enabled"""
        return self.selected_tasks.get(task_index, False)
    
    def set_admin_name(self, name: str) -> None:
        """Set new administrator name with validation"""
        AdminNameValidator.validate(name)
        self.admin_new_name = name
    
    def get_admin_name(self) -> str:
        """Get administrator name or default"""
        return self.admin_new_name or "SecureAdmin"
