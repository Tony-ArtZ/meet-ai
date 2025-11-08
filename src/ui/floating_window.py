"""Transparent floating window UI using CustomTkinter."""
import tkinter as tk
from tkinter import messagebox, simpledialog
import customtkinter as ctk
from typing import Optional, Callable, List
import threading

from src.config import Config


class FloatingWindow:
    """Main floating window for the meeting assistant."""
    
    def __init__(self):
        """Initialize the floating window."""
        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("Meet AI Assistant")
        
        # Window configuration
        self.root.geometry(f"{Config.WINDOW_WIDTH}x{Config.WINDOW_HEIGHT}")
        self.root.attributes('-alpha', Config.WINDOW_ALPHA)
        self.root.attributes('-topmost', True)
        
        # Make window transparent and always on top
        self.root.overrideredirect(False)  # Keep window decorations
        
        # Callbacks
        self.on_start_meeting: Optional[Callable] = None
        self.on_end_meeting: Optional[Callable] = None
        self.on_create_profile: Optional[Callable] = None
        
        # State
        self.is_meeting_active = False
        
        # Build UI
        self._build_ui()
        
        # Position window (top-right corner)
        self._position_window()
    
    def _position_window(self):
        """Position window in top-right corner."""
        screen_width = self.root.winfo_screenwidth()
        x = screen_width - Config.WINDOW_WIDTH - 20
        y = 20
        self.root.geometry(f"+{x}+{y}")
    
    def _build_ui(self):
        """Build the UI components."""
        # Main container with padding
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="🤖 Meet AI Assistant",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Meeting Setup Section
        setup_frame = ctk.CTkFrame(main_frame)
        setup_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            setup_frame,
            text="Meeting Setup",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)
        
        # Participant name entry
        self.participant_entry = ctk.CTkEntry(
            setup_frame,
            placeholder_text="Participant name",
            width=250
        )
        self.participant_entry.pack(pady=5)

        # Email entry (optional)
        self.email_entry = ctk.CTkEntry(
            setup_frame,
            placeholder_text="Email (optional)",
            width=250
        )
        self.email_entry.pack(pady=5)
        
        # Meeting purpose entry
        self.purpose_entry = ctk.CTkEntry(
            setup_frame,
            placeholder_text="Meeting purpose (optional)",
            width=250
        )
        self.purpose_entry.pack(pady=5)
        
        # LinkedIn URL entry (optional)
        self.linkedin_entry = ctk.CTkEntry(
            setup_frame,
            placeholder_text="LinkedIn URL (optional - for auto-scraping)",
            width=250
        )
        self.linkedin_entry.pack(pady=5)
        
        # Company entry (optional)
        self.company_entry = ctk.CTkEntry(
            setup_frame,
            placeholder_text="Company (optional - for better search)",
            width=250
        )
        self.company_entry.pack(pady=5)
        
        # Auto-scrape checkbox
        self.auto_scrape_var = ctk.BooleanVar(value=True)
        self.auto_scrape_check = ctk.CTkCheckBox(
            setup_frame,
            text="Auto-scrape web info (uses LinkedIn + web search)",
            variable=self.auto_scrape_var
        )
        self.auto_scrape_check.pack(pady=5)
        
        # Buttons frame
        button_frame = ctk.CTkFrame(setup_frame)
        button_frame.pack(pady=10)
        
        self.create_profile_btn = ctk.CTkButton(
            button_frame,
            text="Manual Profile",
            command=self._handle_create_profile,
            width=110
        )
        self.create_profile_btn.grid(row=0, column=0, padx=3)
        
        self.auto_profile_btn = ctk.CTkButton(
            button_frame,
            text="Auto Profile",
            command=self._handle_auto_profile,
            width=110,
            fg_color="orange"
        )
        self.auto_profile_btn.grid(row=0, column=1, padx=3)
        
        self.start_btn = ctk.CTkButton(
            button_frame,
            text="Start Meeting",
            command=self._handle_start_meeting,
            fg_color="green",
            width=110
        )
        self.start_btn.grid(row=0, column=2, padx=3)
        
        # Status Section
        status_frame = ctk.CTkFrame(main_frame)
        status_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            status_frame,
            text="Status",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Ready to start",
            text_color="gray"
        )
        self.status_label.pack(pady=5)
        
        # Emotion Display
        emotion_frame = ctk.CTkFrame(main_frame)
        emotion_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            emotion_frame,
            text="Current Emotion",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)
        
        self.emotion_label = ctk.CTkLabel(
            emotion_frame,
            text="--",
            font=ctk.CTkFont(size=12)
        )
        self.emotion_label.pack(pady=5)
        
        # Suggestions Section
        suggestions_frame = ctk.CTkFrame(main_frame)
        suggestions_frame.pack(fill="both", expand=True, pady=10)
        
        ctk.CTkLabel(
            suggestions_frame,
            text="Suggestions",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)
        
        # Scrollable suggestions
        self.suggestions_text = ctk.CTkTextbox(
            suggestions_frame,
            height=200,
            wrap="word"
        )
        self.suggestions_text.pack(fill="both", expand=True, pady=5)
        self.suggestions_text.insert("1.0", "Start a meeting to see suggestions...")
        self.suggestions_text.configure(state="disabled")
        
        # End meeting button (initially hidden)
        self.end_btn = ctk.CTkButton(
            main_frame,
            text="End Meeting & Generate Report",
            command=self._handle_end_meeting,
            fg_color="red",
            width=250
        )
        # Don't pack initially
    
    def _handle_start_meeting(self):
        """Handle start meeting button click."""
        participant_name = self.participant_entry.get().strip()
        
        if not participant_name:
            messagebox.showwarning("Missing Info", "Please enter participant name")
            return
        
        meeting_purpose = self.purpose_entry.get().strip()
        
        if self.on_start_meeting:
            # Disable start button, show end button
            self.start_btn.configure(state="disabled")
            self.create_profile_btn.configure(state="disabled")
            self.participant_entry.configure(state="disabled")
            self.purpose_entry.configure(state="disabled")
            self.end_btn.pack(pady=10)
            
            self.is_meeting_active = True
            self.update_status("Meeting in progress...", "green")
            
            # Call callback in separate thread to avoid blocking UI
            threading.Thread(
                target=self.on_start_meeting,
                args=(participant_name, meeting_purpose),
                daemon=True
            ).start()
    
    def _handle_end_meeting(self):
        """Handle end meeting button click."""
        if self.on_end_meeting:
            self.update_status("Generating report...", "orange")
            self.on_end_meeting()
        
        # Re-enable controls
        self.start_btn.configure(state="normal")
        self.create_profile_btn.configure(state="normal")
        self.participant_entry.configure(state="normal")
        self.purpose_entry.configure(state="normal")
        self.end_btn.pack_forget()
        
        self.is_meeting_active = False
        self.update_status("Meeting ended", "gray")
        self.update_suggestions(["Meeting ended. Start a new meeting to continue."])
    
    def _handle_create_profile(self):
        """Handle manual profile creation button click."""
        if self.on_create_profile:
            participant_name = self.participant_entry.get().strip()
            if not participant_name:
                messagebox.showwarning("Missing Info", "Please enter participant name first")
                return
            
            self.on_create_profile(participant_name, auto_scrape=False)
    
    def _handle_auto_profile(self):
        """Handle auto profile creation button click."""
        participant_name = self.participant_entry.get().strip()
        
        if not participant_name:
            messagebox.showwarning("Missing Info", "Please enter participant name first")
            return
        
        # Get optional inputs
        linkedin_url = self.linkedin_entry.get().strip() or None
        company = self.company_entry.get().strip() or None
        
        if self.on_create_profile:
            self.update_status("Auto-scraping profile...", "orange")
            
            # Run in thread to avoid blocking UI
            def scrape_thread():
                self.on_create_profile(participant_name, auto_scrape=True, 
                                      linkedin_url=linkedin_url, company=company)
                # After successful auto-populate, disable auto-profile controls
                try:
                    self.auto_profile_btn.configure(state="disabled")
                    self.auto_scrape_check.configure(state="disabled")
                except Exception:
                    pass
                self.update_status("Profile auto-populated", "green")
            
            threading.Thread(target=scrape_thread, daemon=True).start()
    
    def update_status(self, message: str, color: str = "gray"):
        """Update status message."""
        self.status_label.configure(text=message, text_color=color)
    
    def update_emotion(self, emotion_text: str):
        """Update emotion display."""
        self.emotion_label.configure(text=emotion_text)
    
    def update_suggestions(self, suggestions: List[str]):
        """Update suggestions display."""
        self.suggestions_text.configure(state="normal")
        self.suggestions_text.delete("1.0", "end")
        
        for i, suggestion in enumerate(suggestions, 1):
            self.suggestions_text.insert("end", f"{i}. {suggestion}\n\n")
        
        self.suggestions_text.configure(state="disabled")
    
    def show_profile_dialog(self, existing_profile=None):
        """Show dialog for creating/editing profile."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Create/Edit Profile")
        dialog.geometry("400x500")
        dialog.attributes('-topmost', True)
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (500 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        frame = ctk.CTkFrame(dialog)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            frame,
            text="Profile Information",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        # Profile fields
        entries = {}
        
        # Name (read-only)
        ctk.CTkLabel(frame, text="Name:").pack(anchor="w", pady=(10, 0))
        name_entry = ctk.CTkEntry(frame, width=300)
        name_entry.pack(pady=5)
        if existing_profile:
            name_entry.insert(0, existing_profile.name)
        name_entry.configure(state="readonly")
        entries['name'] = name_entry
        
        # Role
        ctk.CTkLabel(frame, text="Role:").pack(anchor="w", pady=(10, 0))
        role_entry = ctk.CTkEntry(frame, width=300, placeholder_text="e.g., CEO, Developer")
        role_entry.pack(pady=5)
        if existing_profile and existing_profile.role:
            role_entry.insert(0, existing_profile.role)
        entries['role'] = role_entry
        
        # Company
        ctk.CTkLabel(frame, text="Company:").pack(anchor="w", pady=(10, 0))
        company_entry = ctk.CTkEntry(frame, width=300)
        company_entry.pack(pady=5)
        if existing_profile and existing_profile.company:
            company_entry.insert(0, existing_profile.company)
        entries['company'] = company_entry
        
        # Interests
        ctk.CTkLabel(frame, text="Interests (comma-separated):").pack(anchor="w", pady=(10, 0))
        interests_entry = ctk.CTkEntry(frame, width=300, placeholder_text="e.g., AI, Sports, Music")
        interests_entry.pack(pady=5)
        if existing_profile and existing_profile.interests:
            interests_entry.insert(0, ", ".join(existing_profile.interests))
        entries['interests'] = interests_entry
        
        # Communication style
        ctk.CTkLabel(frame, text="Communication Style:").pack(anchor="w", pady=(10, 0))
        style_entry = ctk.CTkEntry(frame, width=300, placeholder_text="e.g., Direct, Friendly")
        style_entry.pack(pady=5)
        if existing_profile and existing_profile.communication_style:
            style_entry.insert(0, existing_profile.communication_style)
        entries['communication_style'] = style_entry
        
        # Notes
        ctk.CTkLabel(frame, text="Notes:").pack(anchor="w", pady=(10, 0))
        notes_text = ctk.CTkTextbox(frame, width=300, height=80)
        notes_text.pack(pady=5)
        if existing_profile and existing_profile.notes:
            notes_text.insert("1.0", existing_profile.notes)
        entries['notes'] = notes_text
        
        # Save button
        result = {}
        
        def save_profile():
            result['data'] = entries
            dialog.destroy()
        
        ctk.CTkButton(
            frame,
            text="Save Profile",
            command=save_profile,
            width=200
        ).pack(pady=20)
        
        dialog.wait_window()
        return result.get('data')
    
    def run(self):
        """Run the application main loop."""
        self.root.mainloop()
    
    def quit(self):
        """Quit the application."""
        self.root.quit()
