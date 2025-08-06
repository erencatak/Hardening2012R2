# controllers.py - Application Controllers
"""
Application controllers implementing business logic coordination
"""

from typing import List, Optional

from models import ConnectionConfig, HardeningTask, TaskConfiguration, NetworkDevice, ValidationError
from services import NetworkScannerInterface, WinRMInterface, HardeningService
from views import ConnectionView, HardeningTasksView, TerminalView, ToastNotification
from logger import app_logger


class ApplicationController:
    """Main application controller"""
    
    def __init__(self, network_scanner: NetworkScannerInterface, 
                 winrm_service: WinRMInterface,
                 connection_view: ConnectionView,
                 hardening_view: HardeningTasksView):
        self.network_scanner = network_scanner
        self.winrm_service = winrm_service
        self.connection_view = connection_view
        self.hardening_view = hardening_view
        self.hardening_service = HardeningService(winrm_service)
        self.terminal_view: Optional[TerminalView] = None
        
        # Initialize toast notification system
        self.toast = ToastNotification(connection_view.parent)
        
        # Set toast for views that need it
        hardening_view.set_toast(self.toast)
        
        # Setup callbacks
        self._setup_view_callbacks()
    
    def initialize(self) -> None:
        """Initialize the application"""
        # Log session start
        app_logger.log_session_start()
        
        # Start network scanning
        self.network_scanner.scan_network(self._on_devices_discovered)
    
    def _setup_view_callbacks(self) -> None:
        """Setup callbacks between views and controller"""
        self.connection_view.set_connect_callback(self._on_connect_requested)
        self.connection_view.set_command_callback(self._on_terminal_requested)
        self.hardening_view.set_apply_callback(self._on_hardening_requested)
    
    def _on_devices_discovered(self, devices: List[NetworkDevice]) -> None:
        """Handle discovered network devices"""
        app_logger.log_network_scan(len(devices))
        self.connection_view.update_devices(devices)
    
    def _on_connect_requested(self) -> None:
        """Handle connection test request"""
        config = self.connection_view.get_connection_config()
        
        if not config.is_valid():
            self.toast.show_error("Lütfen sunucu IP, kullanıcı adı ve şifre bilgilerini girin")
            app_logger.log_warning("Bağlantı denemesi - eksik bilgiler", f"Server: {config.server}, User: {config.username}")
            return
        
        try:
            success, message = self.winrm_service.test_connection(config)
            
            if success:
                self.toast.show_success(f"Sunucu {config.get_server_ip()} ile bağlantı başarılı")
                app_logger.log_info(f"Bağlantı başarılı", f"Server: {config.get_server_ip()}")
                
                # Also get Administrator account name for information
                def get_admin_info_async():
                    try:
                        admin_success, admin_name = self.winrm_service.get_administrator_account_name(config)
                        if admin_success and admin_name:
                            # Schedule toast on main thread
                            self.connection_view.parent.after(0, 
                                lambda: self.toast.show_info(f"Administrator hesabı: {admin_name}", duration=4000))
                            app_logger.log_info(f"Administrator hesabı tespit edildi: {admin_name}")
                    except Exception as e:
                        app_logger.log_warning("Administrator hesabı sorgulanamadı", str(e))
                
                # Get admin info in background
                import threading
                thread = threading.Thread(target=get_admin_info_async, daemon=True)
                thread.start()
                
            else:
                # Log detailed error, show user-friendly message
                app_logger.log_connection_error(config.get_server_ip(), config.username, Exception(message))
                user_message = app_logger.get_user_friendly_message("connection", Exception(message))
                self.toast.show_error(user_message)
        except Exception as e:
            # Log detailed error, show user-friendly message
            app_logger.log_connection_error(config.get_server_ip(), config.username, e)
            user_message = app_logger.get_user_friendly_message("connection", e)
            self.toast.show_error(user_message)
    
    def _on_terminal_requested(self) -> None:
        """Handle terminal window request"""
        config = self.connection_view.get_connection_config()
        
        if not config.is_valid():
            self.toast.show_error("Lütfen önce sunucu bağlantı bilgilerini tamamlayın")
            app_logger.log_warning("Terminal açma denemesi - eksik bağlantı bilgileri")
            return
        
        try:
            # Create and show terminal window
            server_ip = config.get_server_ip()
            self.terminal_view = TerminalView(self.connection_view.parent, server_ip)
            self.terminal_view.create()
            self.terminal_view.set_execute_callback(
                lambda cmd: self._execute_terminal_command(config, cmd)
            )
            self.toast.show_info(f"Terminal {server_ip} sunucusu için açıldı")
            app_logger.log_info(f"Terminal açıldı", f"Server: {server_ip}")
        except Exception as e:
            app_logger.log_error("Terminal açma hatası", e)
            self.toast.show_error("Terminal açılamadı")
    
    def _on_hardening_requested(self) -> None:
        """Handle hardening tasks execution request"""
        config = self.connection_view.get_connection_config()
        
        if not config.is_valid():
            self.toast.show_error("Lütfen önce sunucu bağlantısını kurun")
            app_logger.log_warning("Hardening denemesi - bağlantı bilgileri eksik")
            return
        
        try:
            task_config = self.hardening_view.get_task_configuration()
            tasks = self.hardening_view.tasks
            
            # Show info toast that process started
            self.toast.show_info("Güvenlik ayarları uygulanıyor, lütfen bekleyin...")
            app_logger.log_info("Hardening işlemi başlatıldı", f"Server: {config.get_server_ip()}")
            
            # Execute hardening in background thread to prevent UI freezing
            def execute_hardening_async():
                try:
                    # Set up progress callback
                    def progress_update(message):
                        # Schedule progress toast on main thread
                        self.connection_view.parent.after(0, lambda: self.toast.show_info(message, duration=2000))
                    
                    self.hardening_service.set_progress_callback(progress_update)
                    
                    output = self.hardening_service.execute_hardening_tasks(config, tasks, task_config)
                    
                    # Schedule UI update on main thread
                    self.connection_view.parent.after(0, lambda: self._handle_hardening_result(output))
                    
                except Exception as e:
                    # Schedule error handling on main thread
                    self.connection_view.parent.after(0, lambda: self._handle_hardening_error(e))
            
            # Start background thread
            import threading
            thread = threading.Thread(target=execute_hardening_async, daemon=True)
            thread.start()
            
        except ValidationError as e:
            # Validation error already shown by view, just log it
            app_logger.log_validation_error("task_configuration", str(e), e)
        except Exception as e:
            # Log detailed error, show user-friendly message
            app_logger.log_hardening_error("general", e)
            user_message = app_logger.get_user_friendly_message("hardening", e)
            self.toast.show_error(user_message)
    
    def _handle_hardening_result(self, output: str):
        """Handle hardening result on main UI thread"""
        try:
            # Check if there were any errors in output
            if "HATA" in output or "ERROR" in output.upper():
                self.toast.show_error("Bazı güvenlik ayarları uygulanamadı")
                app_logger.log_warning("Hardening tamamlandı - bazı hatalar var", f"Output: {output}")
            else:
                self.toast.show_success("Tüm güvenlik ayarları başarıyla uygulandı!")
                app_logger.log_info("Hardening başarıyla tamamlandı")
        except Exception as e:
            app_logger.log_error("Hardening result handling error", e)
            self.toast.show_error("İşlem tamamlandı ancak sonuç alınamadı")
    
    def _handle_hardening_error(self, error: Exception):
        """Handle hardening error on main UI thread"""
        try:
            app_logger.log_hardening_error("async_execution", error)
            user_message = app_logger.get_user_friendly_message("hardening", error)
            self.toast.show_error(user_message)
        except Exception as e:
            app_logger.log_error("Hardening error handling error", e)
            self.toast.show_error("Beklenmeyen bir hata oluştu")
    
    def _execute_terminal_command(self, config: ConnectionConfig, command: str) -> None:
        """Execute command in terminal"""
        if not self.terminal_view:
            return
        
        self.terminal_view.add_command(command)
        app_logger.log_info(f"Terminal komut çalıştırılıyor", f"Command: {command}")
        
        # Execute command in background to prevent UI freezing
        def execute_command_async():
            try:
                success, output = self.winrm_service.execute_command(config, command)
                
                # Schedule UI update on main thread
                if success:
                    self.terminal_view.window.after(0, lambda: self.terminal_view.add_output(output))
                    self.terminal_view.window.after(0, lambda: app_logger.log_info("Komut başarıyla çalıştırıldı", f"Command: {command}"))
                else:
                    error_output = f"BAĞLANTI HATASI: {output}"
                    self.terminal_view.window.after(0, lambda: self.terminal_view.add_output(error_output))
                    self.terminal_view.window.after(0, lambda: app_logger.log_command_error(command, Exception(output)))
                
            except Exception as e:
                error_output = f"KOMUT HATASI: {app_logger.get_user_friendly_message('command', e)}"
                self.terminal_view.window.after(0, lambda: self.terminal_view.add_output(error_output))
                self.terminal_view.window.after(0, lambda: app_logger.log_command_error(command, e))
            
            # Clear command input on main thread
            self.terminal_view.window.after(0, lambda: self.terminal_view.clear_command())
        
        # Start background thread
        import threading
        thread = threading.Thread(target=execute_command_async, daemon=True)
        thread.start()
