# main.py - Application Entry Point
"""
Refactored AD Hardening Tool with improved architecture
Using MVC pattern, dependency injection, and separation of concerns
"""

import customtkinter as ctk

from config import (WINDOW_TITLE, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, 
                   HARDENING_TASKS, detect_system_theme, update_colors)
from models import HardeningTask
from services import NetworkScanner, WinRMService
from views import ConnectionView, HardeningTasksView
from controllers import ApplicationController
from logger import app_logger


class Application:
    """Main application class"""
    
    def __init__(self):
        self.root = None
        self.controller = None
    
    def setup_ui(self) -> None:
        """Setup the user interface"""
        # Detect and set theme based on system
        theme_mode = detect_system_theme()
        ctk.set_appearance_mode(theme_mode.title())  # "Light" or "Dark"
        ctk.set_default_color_theme("blue")
        
        # Update colors based on detected theme
        update_colors()
        
        # Create main window
        self.root = ctk.CTk()
        self.root.title(WINDOW_TITLE)
        
        # Configure window
        self.root.update_idletasks()
        initial_width = max(self.root.winfo_reqwidth(), WINDOW_MIN_WIDTH)
        initial_height = max(self.root.winfo_reqheight(), WINDOW_MIN_HEIGHT)
        self.root.geometry(f"{initial_width}x{initial_height}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Create main frame with theme-appropriate colors
        colors = update_colors()
        main_frame = ctk.CTkFrame(self.root, corner_radius=15, fg_color=colors["background"])
        main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
    
    def setup_dependencies(self) -> None:
        """Setup dependency injection"""
        # Create services
        network_scanner = NetworkScanner()
        winrm_service = WinRMService()
        
        # Create main frame for views
        main_frame = self.root.winfo_children()[0]  # Get the main frame we created
        
        # Create views
        connection_view = ConnectionView(main_frame)
        connection_frame = connection_view.create()
        connection_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        # Create hardening tasks
        hardening_tasks = [
            HardeningTask(name=name, commands=commands) 
            for name, commands in HARDENING_TASKS
        ]
        
        hardening_view = HardeningTasksView(main_frame)
        hardening_frame = hardening_view.create(hardening_tasks)
        hardening_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        # Create controller
        self.controller = ApplicationController(
            network_scanner=network_scanner,
            winrm_service=winrm_service,
            connection_view=connection_view,
            hardening_view=hardening_view
        )
    
    def run(self) -> None:
        """Run the application"""
        self.setup_ui()
        self.setup_dependencies()
        
        # Initialize controller
        self.controller.initialize()
        
        # Start main loop
        self.root.mainloop()


def main():
    """Application entry point"""
    app = Application()
    app.run()


if __name__ == "__main__":
    main()