# views.py - UI Components and Views
"""
UI components and view classes using customtkinter
"""

import tkinter as tk
from typing import List, Callable, Optional
import customtkinter as ctk

from models import NetworkDevice, HardeningTask, ConnectionConfig, TaskConfiguration, ValidationError
from config import LIGHT_THEME_COLORS, DARK_THEME_COLORS, get_theme_colors, update_colors
from logger import app_logger
import threading


class ToastNotification:
    """Toast notification system"""
    
    def __init__(self, parent):
        self.parent = parent
        self.colors = get_theme_colors()
        self.active_toasts = []  # Track active toast windows
        self.toast_spacing = 10  # Space between toast messages
    
    def show_success(self, message: str, duration: int = 3000):
        """Show success toast notification"""
        self._show_toast(message, "success", duration)
    
    def show_error(self, message: str, duration: int = 4000):
        """Show error toast notification"""
        self._show_toast(message, "error", duration)
    
    def show_info(self, message: str, duration: int = 3000):
        """Show info toast notification"""
        self._show_toast(message, "info", duration)
    
    def show_warning(self, message: str, duration: int = 3500):
        """Show warning toast notification"""
        self._show_toast(message, "warning", duration)
    
    def _show_toast(self, message: str, toast_type: str, duration: int):
        """Show toast notification"""
        # Clean up any destroyed toasts from the list
        self._cleanup_destroyed_toasts()
        
        # Create toast window
        toast = ctk.CTkToplevel(self.parent)
        toast.withdraw()  # Hide initially
        
        # Add to active toasts list
        self.active_toasts.append(toast)
        
        # Configure toast window
        toast.overrideredirect(True)  # Remove window decorations
        toast.attributes('-topmost', True)  # Always on top
        toast.resizable(False, False)  # Make non-resizable
        
        # Set colors based on type
        if toast_type == "success":
            bg_color = self.colors["success"]
            text_color = "white"
            icon = "✓"
        elif toast_type == "error":
            bg_color = "#f44336"  # Red color
            text_color = "white"
            icon = "✗"
        elif toast_type == "warning":
            bg_color = "#ff9800"  # Orange color
            text_color = "white"
            icon = "⚠"
        else:  # info
            bg_color = self.colors["primary"]
            text_color = "white"
            icon = "ℹ"
        
        # Create frame
        frame = ctk.CTkFrame(toast, fg_color=bg_color, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Create content frame
        content_frame = ctk.CTkFrame(frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Icon label
        icon_label = ctk.CTkLabel(content_frame, text=icon, 
                                font=("Arial", 16, "bold"), text_color=text_color)
        icon_label.pack(side="left", padx=(0, 10))
        
        # Message label
        msg_label = ctk.CTkLabel(content_frame, text=message, 
                               font=("Arial", 12), text_color=text_color,
                               wraplength=400)  # Increased wraplength for longer messages
        msg_label.pack(side="left", fill="x", expand=True)
        
        # Position toast
        self._position_toast(toast)
        
        # Show toast with fade in effect
        toast.deiconify()
        toast.attributes('-alpha', 0.0)
        
        # Fade in animation with proper cleanup
        self._fade_in(toast, duration)
    
    def _cleanup_destroyed_toasts(self):
        """Remove destroyed toasts from active list"""
        self.active_toasts = [toast for toast in self.active_toasts if self._is_toast_alive(toast)]
    
    def _is_toast_alive(self, toast):
        """Check if toast window still exists"""
        try:
            return toast.winfo_exists()
        except:
            return False
    
    def _position_toast(self, toast):
        """Position toast at fixed top-center of parent window, stacking below existing toasts"""
        # Force update to get correct dimensions
        toast.update_idletasks()
        self.parent.update_idletasks()
        
        # Get parent window position and size
        try:
            parent_x = self.parent.winfo_rootx()
            parent_y = self.parent.winfo_rooty()
            parent_width = self.parent.winfo_width()
            
            # Calculate toast position
            toast_width = 450  # Increased width for longer messages
            toast_height = 90   # Slightly increased height
            
            # Calculate vertical offset based on existing toasts
            vertical_offset = self._calculate_vertical_offset()
            
            # Center horizontally, stack vertically
            x = parent_x + (parent_width - toast_width) // 2
            y = parent_y + 60 + vertical_offset  # Base position + stacking offset
            
            # Ensure toast stays within screen bounds
            toast.geometry(f"{toast_width}x{toast_height}+{x}+{y}")
            
            # Make toast follow parent window (bind to parent configure event)
            def update_position(event=None):
                try:
                    if toast.winfo_exists():
                        new_parent_x = self.parent.winfo_rootx()
                        new_parent_y = self.parent.winfo_rooty()
                        new_parent_width = self.parent.winfo_width()
                        
                        # Recalculate position for this specific toast
                        toast_index = self._get_toast_index(toast)
                        new_vertical_offset = toast_index * (toast_height + self.toast_spacing)
                        
                        new_x = new_parent_x + (new_parent_width - toast_width) // 2
                        new_y = new_parent_y + 60 + new_vertical_offset
                        
                        toast.geometry(f"{toast_width}x{toast_height}+{new_x}+{new_y}")
                except:
                    pass
            
            # Bind position update to parent window movement
            self.parent.bind('<Configure>', update_position, add='+')
            
        except Exception as e:
            # Fallback positioning if there's an error
            fallback_y = 100 + len(self.active_toasts) * 100
            toast.geometry(f"450x90+100+{fallback_y}")
    
    def _calculate_vertical_offset(self):
        """Calculate vertical offset for new toast based on existing toasts"""
        # Clean up destroyed toasts first
        self._cleanup_destroyed_toasts()
        
        # Count active toasts (excluding the current one being positioned)
        active_count = len(self.active_toasts) - 1  # -1 because current toast is already in the list
        
        # Each toast takes up its height + spacing
        toast_height = 90
        return active_count * (toast_height + self.toast_spacing)
    
    def _get_toast_index(self, toast):
        """Get the index of a toast in the active toasts list"""
        try:
            self._cleanup_destroyed_toasts()
            return self.active_toasts.index(toast)
        except ValueError:
            return 0
    
    def _fade_in(self, toast, duration):
        """Fade in animation and auto-hide with proper cleanup"""
        def animate():
            try:
                # Fade in
                for alpha in [i/10.0 for i in range(0, 10)]:
                    if not toast.winfo_exists():
                        return
                    toast.attributes('-alpha', alpha)
                    toast.update()
                    threading.Event().wait(0.05)
                
                # Wait for duration
                threading.Event().wait(duration/1000.0)
                
                # Fade out
                for alpha in [i/10.0 for i in range(9, -1, -1)]:
                    if not toast.winfo_exists():
                        return
                    try:
                        toast.attributes('-alpha', alpha)
                        toast.update()
                        threading.Event().wait(0.05)
                    except Exception:
                        break
                
            except Exception:
                pass
            finally:
                # Safe cleanup
                try:
                    if toast.winfo_exists():
                        # Remove from active toasts list
                        if toast in self.active_toasts:
                            self.active_toasts.remove(toast)
                        
                        # Unbind events before destroying
                        self.parent.unbind('<Configure>')
                        toast.after(10, lambda: self._safe_destroy(toast))
                        
                        # Reposition remaining toasts
                        self._reposition_remaining_toasts()
                except Exception:
                    pass
        
        # Run animation in separate thread
        thread = threading.Thread(target=animate, daemon=True)
        thread.start()
    
    def _safe_destroy(self, toast):
        """Safely destroy toast window"""
        try:
            if toast.winfo_exists():
                toast.destroy()
        except Exception:
            pass
    
    def _reposition_remaining_toasts(self):
        """Reposition remaining toasts after one is removed"""
        threading.Thread(target=self._reposition_toasts_worker, daemon=True).start()
    
    def _reposition_toasts_worker(self):
        """Worker function to reposition toasts"""
        try:
            # Small delay to ensure toast is fully removed
            threading.Event().wait(0.1)
            
            # Clean up and reposition
            self._cleanup_destroyed_toasts()
            
            # Update positions for remaining toasts
            for i, toast in enumerate(self.active_toasts):
                if self._is_toast_alive(toast):
                    try:
                        parent_x = self.parent.winfo_rootx()
                        parent_y = self.parent.winfo_rooty()
                        parent_width = self.parent.winfo_width()
                        
                        toast_width = 450
                        toast_height = 90
                        
                        x = parent_x + (parent_width - toast_width) // 2
                        y = parent_y + 60 + (i * (toast_height + self.toast_spacing))
                        
                        toast.geometry(f"{toast_width}x{toast_height}+{x}+{y}")
                    except Exception:
                        pass
        except Exception:
            pass


class BaseView:
    """Base class for all views"""
    
    def __init__(self, parent):
        self.parent = parent
        self.frame = None
        self.colors = get_theme_colors()  # Get current theme colors
    
    def create_frame(self) -> ctk.CTkFrame:
        """Create main frame for the view"""
        if not self.frame:
            self.frame = ctk.CTkFrame(self.parent, fg_color=self.colors["frame_bg"])
        return self.frame
    
    def update_theme(self):
        """Update colors based on current theme"""
        self.colors = get_theme_colors()


class ConnectionView(BaseView):
    """View for connection configuration"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.server_combobox = None
        self.username_entry = None
        self.password_entry = None
        self.connect_callback = None
        self.command_callback = None
    
    def create(self) -> ctk.CTkFrame:
        """Create connection view components"""
        frame = self.create_frame()
        
        # Title
        title_label = ctk.CTkLabel(frame, text="AD Hardening Tool", 
                                 font=("Arial", 24, "bold"), text_color=self.colors["text_primary"])
        title_label.grid(row=0, column=0, columnspan=2, pady=(10, 20))
        
        # Server IP ComboBox
        server_label = ctk.CTkLabel(frame, text="Sunucu IP Adresi:", 
                                  font=("Arial", 14), text_color=self.colors["text_secondary"])
        server_label.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        
        self.server_combobox = ctk.CTkComboBox(frame, width=300, values=["Taranıyor..."])
        self.server_combobox.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        
        # Username
        username_label = ctk.CTkLabel(frame, text="Kullanıcı Adı:", 
                                    font=("Arial", 14), text_color=self.colors["text_secondary"])
        username_label.grid(row=2, column=0, sticky="w", padx=10, pady=5)
        
        self.username_entry = ctk.CTkEntry(frame, placeholder_text="Administrator", width=300)
        self.username_entry.insert(0, "Administrator")
        self.username_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=5)
        
        # Password
        password_label = ctk.CTkLabel(frame, text="Şifre:", 
                                    font=("Arial", 14), text_color=self.colors["text_secondary"])
        password_label.grid(row=3, column=0, sticky="w", padx=10, pady=5)
        
        self.password_entry = ctk.CTkEntry(frame, show="*", placeholder_text="Şifre", width=300)
        self.password_entry.grid(row=3, column=1, sticky="ew", padx=10, pady=5)
        
        # Buttons
        button_frame = ctk.CTkFrame(frame, fg_color="transparent")
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        connect_btn = ctk.CTkButton(button_frame, text="Bağlan", 
                                  command=self._on_connect_click,
                                  fg_color=self.colors["success"], 
                                  hover_color=self.colors["success_hover"],
                                  text_color="white", font=("Arial", 14))
        connect_btn.pack(side="left", padx=(0, 10))
        
        command_btn = ctk.CTkButton(button_frame, text="Komut", 
                                  command=self._on_command_click,
                                  fg_color=self.colors["warning"], 
                                  hover_color=self.colors["warning_hover"],
                                  text_color="white", font=("Arial", 14))
        command_btn.pack(side="left")
        
        # Configure grid weights
        frame.grid_columnconfigure(1, weight=1)
        
        return frame
    
    def update_devices(self, devices: List[NetworkDevice]) -> None:
        """Update server combobox with discovered devices"""
        if self.server_combobox and devices:
            device_strings = [str(device) for device in devices]
            self.server_combobox.configure(values=device_strings)
            if not self.server_combobox.get() or self.server_combobox.get() == "Taranıyor...":
                self.server_combobox.set(device_strings[0])
    
    def get_connection_config(self) -> ConnectionConfig:
        """Get connection configuration from UI"""
        return ConnectionConfig(
            server=self.server_combobox.get() if self.server_combobox else "",
            username=self.username_entry.get() if self.username_entry else "",
            password=self.password_entry.get() if self.password_entry else ""
        )
    
    def set_connect_callback(self, callback: Callable[[], None]) -> None:
        """Set callback for connect button"""
        self.connect_callback = callback
    
    def set_command_callback(self, callback: Callable[[], None]) -> None:
        """Set callback for command button"""
        self.command_callback = callback
    
    def _on_connect_click(self):
        """Handle connect button click"""
        if self.connect_callback:
            self.connect_callback()
    
    def _on_command_click(self):
        """Handle command button click"""
        if self.command_callback:
            self.command_callback()


class HardeningTasksView(BaseView):
    """View for hardening tasks configuration"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.tasks = []
        self.switches = []
        self.admin_rename_entry = None
        self.admin_input_frame = None
        self.task_config = TaskConfiguration()
        self.apply_callback = None
        self.toast = None  # Toast notification system
    
    def set_toast(self, toast: 'ToastNotification') -> None:
        """Set toast notification system"""
        self.toast = toast
    
    def create(self, tasks: List[HardeningTask]) -> ctk.CTkFrame:
        """Create hardening tasks view"""
        self.tasks = tasks
        frame = self.create_frame()
        
        # Title
        title_label = ctk.CTkLabel(frame, text="Güvenlik Ayarları", 
                                 font=("Arial", 18, "bold"), text_color=self.colors["text_primary"])
        title_label.grid(row=0, column=0, columnspan=2, pady=(10, 10))
        
        # Scrollable area
        scrollable_frame = ctk.CTkFrame(frame, fg_color=self.colors["frame_bg"])
        scrollable_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        
        canvas = ctk.CTkCanvas(scrollable_frame, bg=self.colors["canvas_bg"], highlightthickness=0)
        scrollbar = ctk.CTkScrollbar(scrollable_frame, orientation="vertical", command=canvas.yview)
        scrollable_content = ctk.CTkFrame(canvas, fg_color=self.colors["frame_bg"])
        
        scrollable_content.bind("<Configure>", 
                              lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Create task switches
        self._create_task_switches(scrollable_content)
        
        # Apply button
        apply_btn = ctk.CTkButton(frame, text="Uygula", 
                                command=self._on_apply_click,
                                fg_color=self.colors["primary"], 
                                hover_color=self.colors["primary_hover"],
                                text_color="white", font=("Arial", 14))
        apply_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Configure grid weights
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        scrollable_frame.grid_columnconfigure(0, weight=1)
        
        return frame
    
    def _create_task_switches(self, parent) -> None:
        """Create switches for hardening tasks"""
        for i, task in enumerate(self.tasks):
            # Special handling for Administrator rename - create horizontal layout
            if "Administrator'ı yeniden adlandır" in task.name:
                # Create horizontal frame for switch and input
                admin_frame = ctk.CTkFrame(parent, fg_color="transparent")
                admin_frame.pack(fill="x", pady=5, padx=10)
                
                # Create switch
                switch = ctk.CTkSwitch(admin_frame, text=task.name, 
                                     font=("Arial", 12), text_color=self.colors["text_primary"])
                switch.pack(side="left", anchor="w")
                
                # Create input (always visible)
                self._create_admin_rename_input(admin_frame, switch)
            else:
                # Regular switch for other tasks
                switch = ctk.CTkSwitch(parent, text=task.name, 
                                     font=("Arial", 12), text_color=self.colors["text_primary"])
                switch.pack(anchor="w", pady=5, padx=10)
            
            self.switches.append(switch)
    
    def _create_admin_rename_input(self, parent, switch) -> None:
        """Create input for administrator rename with visibility control"""
        # Create a frame for label and input (initially hidden)
        self.admin_input_frame = ctk.CTkFrame(parent, fg_color="transparent")
        
        # Create label and input in the frame
        self.admin_label = ctk.CTkLabel(self.admin_input_frame, text="Yeni Admin Adı:", 
                                       font=("Arial", 10), text_color=self.colors["text_secondary"])
        self.admin_label.pack(side="left", padx=(20, 5))
        
        self.admin_rename_entry = ctk.CTkEntry(self.admin_input_frame, 
                                             placeholder_text="YeniAdminAdi", 
                                             width=150, height=25)
        self.admin_rename_entry.pack(side="left", padx=(0, 10))
        
        # Initially hide the input frame
        # self.admin_input_frame.pack_forget()  # Don't pack initially
        
        # Configure switch command to toggle input visibility
        switch.configure(command=lambda: self._toggle_admin_input(switch))
    
    def _toggle_admin_input(self, switch) -> None:
        """Toggle administrator input visibility"""
        if switch.get():
            # Show input frame and set default value
            self.admin_input_frame.pack(side="left", padx=(10, 0))
            if not self.admin_rename_entry.get():
                self.admin_rename_entry.insert(0, "SecureAdmin")
        else:
            # Hide input frame and clear value
            self.admin_input_frame.pack_forget()
            self.admin_rename_entry.delete(0, tk.END)
    
    def get_task_configuration(self) -> TaskConfiguration:
        """Get task configuration from UI"""
        # Update task configuration
        for i, switch in enumerate(self.switches):
            self.task_config.set_task_state(i, switch.get())
        
        # Update admin name if input is visible and has value
        if (hasattr(self, 'admin_input_frame') and 
            self.admin_input_frame.winfo_ismapped() and 
            self.admin_rename_entry and 
            self.admin_rename_entry.get()):
            try:
                self.task_config.set_admin_name(self.admin_rename_entry.get().strip())
            except ValidationError as e:
                admin_name = self.admin_rename_entry.get().strip()
                app_logger.log_validation_error("admin_name", admin_name, e)
                if self.toast:
                    user_message = app_logger.get_user_friendly_message("validation", e)
                    self.toast.show_error(user_message)
                raise
        
        return self.task_config
    
    def set_apply_callback(self, callback: Callable[[], None]) -> None:
        """Set callback for apply button"""
        self.apply_callback = callback
    
    def _on_apply_click(self):
        """Handle apply button click"""
        if self.apply_callback:
            self.apply_callback()


class TerminalView:
    """View for command terminal window"""
    
    def __init__(self, parent, server: str):
        self.parent = parent
        self.server = server
        self.window = None
        self.terminal_output = None
        self.command_entry = None
        self.execute_callback = None
        self.colors = get_theme_colors()  # Get current theme colors
    
    def create(self) -> ctk.CTkToplevel:
        """Create terminal window"""
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title(f"Komut Terminali - {self.server}")
        self.window.geometry("800x600")
        
        # Terminal output area
        output_frame = ctk.CTkFrame(self.window, fg_color=self.colors["frame_bg"])
        output_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Use theme-appropriate terminal colors
        terminal_bg = "#000000" if self.colors == get_theme_colors("dark") else "#1e1e1e"
        terminal_fg = "#00ff00" if self.colors == get_theme_colors("dark") else "#00aa00"
        
        # Create terminal with better font and encoding support
        # Use a more comprehensive font fallback list for better character support
        fonts_to_try = [
            ("Consolas", 11),
            ("Courier New", 11),
            ("DejaVu Sans Mono", 11),
            ("Lucida Console", 10),
            ("Monaco", 11),
            ("Menlo", 11)
        ]
        
        terminal_font = None
        for font_name, font_size in fonts_to_try:
            try:
                terminal_font = (font_name, font_size)
                break
            except:
                continue
        
        if terminal_font is None:
            terminal_font = ("TkFixedFont", 11)
        
        self.terminal_output = tk.Text(output_frame, bg=terminal_bg, fg=terminal_fg, 
                                     font=terminal_font, wrap=tk.WORD,
                                     insertbackground=terminal_fg)
        
        # Configure text widget for better character support and encoding
        self.terminal_output.configure(relief="flat", borderwidth=0)
        # Add better text rendering options
        try:
            self.terminal_output.configure(spacing1=2, spacing3=2)  # Better line spacing
        except:
            pass
        self.terminal_output.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Command input frame
        input_frame = ctk.CTkFrame(self.window, fg_color=self.colors["frame_bg"])
        input_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.command_entry = ctk.CTkEntry(input_frame, placeholder_text="Komut girin...", width=600)
        self.command_entry.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        
        execute_btn = ctk.CTkButton(input_frame, text="Çalıştır", 
                                  command=self._on_execute_click, width=100)
        execute_btn.pack(side="right", padx=5, pady=5)
        
        # Bind Enter key
        self.command_entry.bind("<Return>", lambda event: self._on_execute_click())
        
        # Initial welcome message
        self._show_welcome_message()
        
        # Focus on command entry
        self.command_entry.focus()
        
        return self.window
    
    def _show_welcome_message(self) -> None:
        """Show welcome message in terminal"""
        self.terminal_output.insert(tk.END, f"Windows PowerShell Uzak Terminal\n")
        self.terminal_output.insert(tk.END, f"Bağlantı: {self.server}\n")
        self.terminal_output.insert(tk.END, f"{'='*50}\n\n")
    
    def add_command(self, command: str) -> None:
        """Add command to terminal output"""
        self.terminal_output.insert(tk.END, f"PS C:\\> {command}\n")
        # Add a simple progress indicator
        self.terminal_output.insert(tk.END, "Çalıştırılıyor...\n")
        self.terminal_output.see(tk.END)
        self.terminal_output.update()  # Force UI update
    
    def add_output(self, output: str) -> None:
        """Add command output to terminal with proper encoding"""
        try:
            # Handle different types of output
            if isinstance(output, bytes):
                # Try multiple encoding strategies for Turkish characters
                encodings = ['utf-8', 'cp1254', 'windows-1254', 'iso-8859-9', 'latin1']
                decoded_output = None
                
                for encoding in encodings:
                    try:
                        decoded_output = output.decode(encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                
                if decoded_output is None:
                    # Final fallback with error replacement
                    decoded_output = output.decode('utf-8', errors='replace')
            else:
                decoded_output = str(output)
            
            # Clean and normalize the output for better display
            import re
            # Remove control characters but keep important ones
            # Keep: space (0x20), printable ASCII (0x21-0x7E), newline (0x0A), carriage return (0x0D), tab (0x09)
            # Keep: Turkish characters and common Unicode characters
            cleaned_output = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', decoded_output)
            
            # Replace problematic box characters that show as empty boxes
            cleaned_output = cleaned_output.replace('□', '').replace('■', '').replace('▫', '').replace('▪', '')
            
            # Remove excessive whitespace but preserve formatting
            lines = cleaned_output.split('\n')
            cleaned_lines = []
            for line in lines:
                # Remove trailing whitespace and control characters
                clean_line = line.rstrip()
                cleaned_lines.append(clean_line)
            
            final_output = '\n'.join(cleaned_lines)
            
            # Add to terminal with proper encoding
            self.terminal_output.insert(tk.END, final_output)
            if not final_output.endswith('\n'):
                self.terminal_output.insert(tk.END, "\n")
            self.terminal_output.see(tk.END)
            
        except Exception as e:
            # Fallback: show cleaned raw output with error indication
            safe_output = str(output).replace('\x00', '').replace('\x01', '').replace('\x02', '')
            self.terminal_output.insert(tk.END, f"[OUTPUT] {safe_output}")
            self.terminal_output.insert(tk.END, "\n")
            self.terminal_output.see(tk.END)
    
    def clear_command(self) -> None:
        """Clear command input"""
        self.command_entry.delete(0, tk.END)
    
    def get_command(self) -> str:
        """Get current command from input"""
        return self.command_entry.get().strip()
    
    def set_execute_callback(self, callback: Callable[[str], None]) -> None:
        """Set callback for command execution"""
        self.execute_callback = callback
    
    def _on_execute_click(self):
        """Handle execute button click"""
        command = self.get_command()
        if command and self.execute_callback:
            self.execute_callback(command)
