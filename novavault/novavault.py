import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import json
import os
import sys
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import pyperclip
from datetime import datetime
import hashlib
import re

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class NovaVault:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("NovaVault - Secure API Key Manager")
        self.root.geometry("1300x750")
        
        # Set window icon if available
        if os.path.exists("novavault.ico"):
            self.root.iconbitmap("novavault.ico")
        
        # Set minimum window size
        self.root.minsize(1000, 600)
        self.root.resizable(True, True)
        
        # Load logo if available
        self.logo_image = None
        self.load_logo()
        
        # Service icons mapping (emoji placeholders - will be replaced with actual logos)
        self.service_icons = {
            "openai": "🤖",
            "chatgpt": "🤖",
            "gpt": "🤖",
            "anthropic": "🧠",
            "claude": "🧠",
            "huggingface": "🤗",
            "hugging face": "🤗",
            "github": "🐙",
            "gitlab": "🦊",
            "aws": "☁️",
            "amazon": "☁️",
            "azure": "☁️",
            "microsoft": "🪟",
            "google": "🔍",
            "gcp": "☁️",
            "firebase": "🔥",
            "stripe": "💳",
            "paypal": "💰",
            "twilio": "📱",
            "sendgrid": "📧",
            "mailgun": "📬",
            "discord": "💬",
            "slack": "💼",
            "telegram": "✈️",
            "twitter": "🐦",
            "x": "✖️",
            "facebook": "📘",
            "meta": "♾️",
            "instagram": "📷",
            "youtube": "📺",
            "spotify": "🎵",
            "notion": "📝",
            "linear": "📊",
            "jira": "📋",
            "confluence": "📚",
            "mongodb": "🍃",
            "postgresql": "🐘",
            "mysql": "🐬",
            "redis": "🔴",
            "elasticsearch": "🔎",
            "docker": "🐳",
            "kubernetes": "☸️",
            "vercel": "▲",
            "netlify": "🔷",
            "heroku": "🟪",
            "digitalocean": "🌊",
            "linode": "🟢",
            "cloudflare": "🔶",
            "supabase": "⚡",
            "pinecone": "🌲",
            "cohere": "🔮",
            "stability": "🎨",
            "midjourney": "🎨",
            "replicate": "🔁",
            "deepmind": "🧬",
            "nvidia": "🎮",
            "default": "🔑"
        }
        
        # Data storage
        self.data_file = "novavault_keys.encrypted"
        self.config_file = "novavault_config.json"
        self.master_key = None
        self.cipher_suite = None
        self.api_keys = []
        self.filtered_keys = []
        self.selected_index = None
        
        
        # Check if first run
        if not os.path.exists(self.config_file):
            self.setup_master_password()
        else:
            self.login_screen()
    
    def load_logo(self):
        """Load the NovaVault logo for display in the UI"""
        try:
            # Try different paths for the logo
            logo_paths = [
                "assets/logo_128.png",
                "assets/novavault_logo.png",
                "novavault_logo.png"
            ]
            
            for path in logo_paths:
                if os.path.exists(path):
                    from PIL import Image
                    img = Image.open(path)
                    # Resize to appropriate size for UI
                    img = img.resize((128, 128), Image.Resampling.LANCZOS)
                    self.logo_image = ctk.CTkImage(light_image=img, dark_image=img, size=(128, 128))
                    break
        except Exception as e:
            print(f"Could not load logo: {e}")
            self.logo_image = None
    
    def get_service_icon(self, key_name, category=None, url=None):
        """Detect service from key name, category, or URL and return appropriate icon"""
        # Combine all text for searching
        search_text = f"{key_name} {category or ''} {url or ''}".lower()
        
        # Check for service keywords
        for service, icon in self.service_icons.items():
            if service in search_text:
                return icon
        
        # Check URL domain
        if url:
            domain = re.findall(r'(?:https?://)?(?:www\.)?([^/]+)', url.lower())
            if domain:
                domain_name = domain[0].split('.')[0]
                if domain_name in self.service_icons:
                    return self.service_icons[domain_name]
        
        return self.service_icons["default"]
    
    def setup_master_password(self):
        self.clear_window()
        
        # Main container
        main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        main_container.pack(fill="both", expand=True)
        
        # Setup frame with gradient-like effect
        setup_frame = ctk.CTkFrame(main_container, corner_radius=20, width=500, height=600)
        setup_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Logo/Brand section
        brand_frame = ctk.CTkFrame(setup_frame, fg_color="transparent")
        brand_frame.pack(padx=40, pady=(40, 20))
        
        # Display logo if available
        if self.logo_image:
            logo_label = ctk.CTkLabel(brand_frame, image=self.logo_image, text="")
            logo_label.pack(pady=(0, 10))
        else:
            # NovaVault brand text with gradient effect
            text_brand = ctk.CTkFrame(brand_frame, fg_color="transparent")
            text_brand.pack()
            
            nova_label = ctk.CTkLabel(text_brand, text="Nova", 
                                      font=ctk.CTkFont(size=42, weight="bold"),
                                      text_color="#3B82F6")
            nova_label.pack(side="left")
            
            vault_label = ctk.CTkLabel(text_brand, text="Vault", 
                                       font=ctk.CTkFont(size=42, weight="bold"),
                                       text_color="#8B5CF6")
            vault_label.pack(side="left")
        
        # Security badge
        security_text = ctk.CTkLabel(setup_frame, text="🔒 Military-Grade Encryption", 
                                     font=ctk.CTkFont(size=12),
                                     text_color="#10B981")
        security_text.pack(pady=(0, 20))
        
        # Welcome text
        welcome_text = ctk.CTkLabel(setup_frame, text="Create Your Master Password", 
                                    font=ctk.CTkFont(size=18))
        welcome_text.pack(padx=40, pady=(10, 30))
        
        # Password fields with modern styling
        self.setup_pass1 = ctk.CTkEntry(setup_frame, placeholder_text="Enter Master Password", 
                                        show="•", width=350, height=45,
                                        corner_radius=10)
        self.setup_pass1.pack(padx=40, pady=10)
        
        self.setup_pass2 = ctk.CTkEntry(setup_frame, placeholder_text="Confirm Master Password", 
                                        show="•", width=350, height=45,
                                        corner_radius=10)
        self.setup_pass2.pack(padx=40, pady=10)
        
        # Password strength indicator with progress bar
        strength_frame = ctk.CTkFrame(setup_frame, fg_color="transparent")
        strength_frame.pack(fill="x", padx=40, pady=10)
        
        self.strength_progress = ctk.CTkProgressBar(strength_frame, width=350, height=8)
        self.strength_progress.pack(pady=5)
        self.strength_progress.set(0)
        
        self.strength_label = ctk.CTkLabel(strength_frame, text="", font=ctk.CTkFont(size=12))
        self.strength_label.pack(pady=2)
        
        self.setup_pass1.bind("<KeyRelease>", self.check_password_strength)
        
        # Create vault button
        create_btn = ctk.CTkButton(setup_frame, text="Create Secure Vault", 
                                   width=350, height=45,
                                   command=self.create_master_password,
                                   font=ctk.CTkFont(size=15, weight="bold"),
                                   corner_radius=10)
        create_btn.pack(padx=40, pady=(20, 10))
        
        # Security tips
        tips_label = ctk.CTkLabel(setup_frame, 
                                  text="💡 Tip: Use a combination of letters, numbers, and symbols",
                                  font=ctk.CTkFont(size=11),
                                  text_color="gray")
        tips_label.pack(pady=(10, 30))
    
    def check_password_strength(self, event=None):
        password = self.setup_pass1.get()
        strength = 0
        feedback = []
        
        if len(password) >= 8:
            strength += 1
        else:
            feedback.append("8+ chars")
            
        if any(c.isupper() for c in password):
            strength += 1
        else:
            feedback.append("uppercase")
            
        if any(c.islower() for c in password):
            strength += 1
        else:
            feedback.append("lowercase")
            
        if any(c.isdigit() for c in password):
            strength += 1
        else:
            feedback.append("number")
            
        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            strength += 1
        else:
            feedback.append("special char")
        
        # Update progress bar
        self.strength_progress.set(strength / 5)
        
        if strength <= 2:
            self.strength_label.configure(text=f"Weak - Add: {', '.join(feedback)}", 
                                         text_color="#EF4444")
        elif strength == 3:
            self.strength_label.configure(text="Medium Strength", 
                                         text_color="#F59E0B")
        elif strength == 4:
            self.strength_label.configure(text="Strong Password", 
                                         text_color="#EAB308")
        else:
            self.strength_label.configure(text="Very Strong Password!", 
                                         text_color="#10B981")
    
    def create_master_password(self):
        pass1 = self.setup_pass1.get()
        pass2 = self.setup_pass2.get()
        
        if not pass1 or not pass2:
            messagebox.showerror("Error", "Please enter a password")
            return
        
        if pass1 != pass2:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        if len(pass1) < 8:
            messagebox.showerror("Error", "Password must be at least 8 characters")
            return
        
        # Generate salt and derive key
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(pass1.encode()))
        self.cipher_suite = Fernet(key)
        self.master_key = key
        
        # Hash password for verification
        password_hash = hashlib.sha256(pass1.encode()).hexdigest()
        
        # Save config
        config = {
            "password_hash": password_hash,
            "salt": base64.b64encode(salt).decode(),
            "app_name": "NovaVault",
            "version": "1.0.0"
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config, f)
        
        # Initialize empty data file
        self.save_data()
        
        messagebox.showinfo("Success", "NovaVault created successfully!")
        self.main_interface()
    
    def login_screen(self):
        self.clear_window()
        
        # Background gradient effect
        bg_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        bg_frame.pack(fill="both", expand=True)
        
        # Login frame
        login_frame = ctk.CTkFrame(bg_frame, corner_radius=20, width=450, height=500)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # NovaVault Logo/Brand
        brand_frame = ctk.CTkFrame(login_frame, fg_color="transparent")
        brand_frame.pack(padx=60, pady=(50, 30))
        
        # Display logo if available
        if self.logo_image:
            logo_label = ctk.CTkLabel(brand_frame, image=self.logo_image, text="")
            logo_label.pack(pady=(0, 10))
        else:
            text_brand = ctk.CTkFrame(brand_frame, fg_color="transparent")
            text_brand.pack()
            
            nova_label = ctk.CTkLabel(text_brand, text="Nova", 
                                      font=ctk.CTkFont(size=48, weight="bold"),
                                      text_color="#3B82F6")
            nova_label.pack(side="left")
            
            vault_label = ctk.CTkLabel(text_brand, text="Vault", 
                                       font=ctk.CTkFont(size=48, weight="bold"),
                                       text_color="#8B5CF6")
            vault_label.pack(side="left")
        
        # Lock icon and status
        lock_icon = ctk.CTkLabel(login_frame, text="🔐", font=ctk.CTkFont(size=64))
        lock_icon.pack(pady=20)
        
        status_label = ctk.CTkLabel(login_frame, text="Vault Locked", 
                                    font=ctk.CTkFont(size=14),
                                    text_color="gray")
        status_label.pack(pady=(0, 30))
        
        # Password field
        self.login_pass = ctk.CTkEntry(login_frame, placeholder_text="Enter Master Password", 
                                       show="•", width=320, height=45,
                                       corner_radius=10)
        self.login_pass.pack(padx=60, pady=10)
        self.login_pass.bind("<Return>", lambda e: self.verify_login())
        
        # Unlock button
        unlock_btn = ctk.CTkButton(login_frame, text="Unlock Vault", 
                                   width=320, height=45,
                                   command=self.verify_login,
                                   font=ctk.CTkFont(size=15, weight="bold"),
                                   corner_radius=10)
        unlock_btn.pack(padx=60, pady=(20, 50))
    
    def verify_login(self):
        password = self.login_pass.get()
        
        if not password:
            messagebox.showerror("Error", "Please enter password")
            return
        
        # Load config
        with open(self.config_file, 'r') as f:
            config = json.load(f)
        
        # Verify password
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        if password_hash != config["password_hash"]:
            messagebox.showerror("Error", "Invalid password")
            return
        
        # Derive key from password
        salt = base64.b64decode(config["salt"])
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        self.cipher_suite = Fernet(key)
        self.master_key = key
        
        # Load data
        self.load_data()
        
        # Show main interface
        self.main_interface()
    
    def main_interface(self):
        self.clear_window()
        
        # Configure grid
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=2)
        self.root.grid_rowconfigure(0, weight=1)
        
        # Left panel with gradient
        left_panel = ctk.CTkFrame(self.root, corner_radius=0)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        
        # NovaVault branding in sidebar
        brand_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        brand_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        nova_text = ctk.CTkLabel(brand_frame, text="Nova", 
                                 font=ctk.CTkFont(size=20, weight="bold"),
                                 text_color="#3B82F6")
        nova_text.pack(side="left")
        
        vault_text = ctk.CTkLabel(brand_frame, text="Vault", 
                                  font=ctk.CTkFont(size=20, weight="bold"),
                                  text_color="#8B5CF6")
        vault_text.pack(side="left")
        
        # Add new key button
        add_btn = ctk.CTkButton(left_panel, text="+ Add New Key", 
                                width=200, height=40,
                                command=self.show_add_dialog,
                                font=ctk.CTkFont(size=14, weight="bold"),
                                corner_radius=10)
        add_btn.pack(padx=20, pady=15)
        
        # Search bar
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_keys)
        search_entry = ctk.CTkEntry(left_panel, placeholder_text="🔍 Search keys...", 
                                    textvariable=self.search_var, height=38,
                                    corner_radius=10)
        search_entry.pack(fill="x", padx=20, pady=(0, 10))
        
        # Category filter
        self.category_var = tk.StringVar(value="All Categories")
        categories = ["All Categories"] + list(set([key.get("category", "Uncategorized") 
                                                    for key in self.api_keys]))
        
        if len(categories) > 1:
            category_menu = ctk.CTkOptionMenu(left_panel, values=categories,
                                             variable=self.category_var,
                                             command=self.filter_keys, 
                                             height=35,
                                             corner_radius=10)
            category_menu.pack(fill="x", padx=20, pady=(0, 15))
        
        # Keys list header
        list_header = ctk.CTkLabel(left_panel, text="Your API Keys", 
                                   font=ctk.CTkFont(size=14, weight="bold"))
        list_header.pack(anchor="w", padx=20, pady=(10, 5))
        
        # Keys list frame
        list_frame = ctk.CTkFrame(left_panel)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(5, 20))
        
        # Scrollable frame for keys
        self.keys_scroll = ctk.CTkScrollableFrame(list_frame, corner_radius=10)
        self.keys_scroll.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Right panel (details)
        self.right_panel = ctk.CTkFrame(self.root, corner_radius=0)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        
        # Initial state
        self.show_empty_state()
        self.refresh_list()
    
    def refresh_list(self):
        # Clear existing widgets
        for widget in self.keys_scroll.winfo_children():
            widget.destroy()
        
        if not hasattr(self, 'filtered_keys'):
            self.filtered_keys = self.api_keys
        
        # Create modern key cards
        for i, key in enumerate(self.filtered_keys):
            self.create_key_card(key, i)
        
        if not self.filtered_keys:
            empty_label = ctk.CTkLabel(self.keys_scroll, 
                                       text="No API keys found",
                                       font=ctk.CTkFont(size=14),
                                       text_color="gray")
            empty_label.pack(pady=50)
    
    def create_key_card(self, key_data, index):
        """Create a modern card-style key item"""
        card = ctk.CTkFrame(self.keys_scroll, corner_radius=10, height=70)
        card.pack(fill="x", padx=5, pady=5)
        
        # Make card clickable
        card.bind("<Button-1>", lambda e: self.select_key_card(index))
        
        # Content frame
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=12)
        content.bind("<Button-1>", lambda e: self.select_key_card(index))
        
        # Service icon
        icon = self.get_service_icon(key_data["name"], 
                                     key_data.get("category"),
                                     key_data.get("url"))
        icon_label = ctk.CTkLabel(content, text=icon, 
                                  font=ctk.CTkFont(size=24))
        icon_label.pack(side="left", padx=(0, 10))
        icon_label.bind("<Button-1>", lambda e: self.select_key_card(index))
        
        # Text info
        text_frame = ctk.CTkFrame(content, fg_color="transparent")
        text_frame.pack(side="left", fill="both", expand=True)
        text_frame.bind("<Button-1>", lambda e: self.select_key_card(index))
        
        name_label = ctk.CTkLabel(text_frame, text=key_data["name"],
                                  font=ctk.CTkFont(size=14, weight="bold"),
                                  anchor="w")
        name_label.pack(fill="x")
        name_label.bind("<Button-1>", lambda e: self.select_key_card(index))
        
        category_label = ctk.CTkLabel(text_frame, 
                                      text=key_data.get("category", "Uncategorized"),
                                      font=ctk.CTkFont(size=11),
                                      text_color="gray",
                                      anchor="w")
        category_label.pack(fill="x")
        category_label.bind("<Button-1>", lambda e: self.select_key_card(index))
    
    def select_key_card(self, index):
        """Handle key card selection"""
        if index < len(self.filtered_keys):
            key_data = self.filtered_keys[index]
            self.selected_index = self.api_keys.index(key_data)
            self.show_key_details(key_data)
    
    def show_empty_state(self):
        for widget in self.right_panel.winfo_children():
            widget.destroy()
        
        empty_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        empty_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        empty_icon = ctk.CTkLabel(empty_frame, text="🗝️", 
                                  font=ctk.CTkFont(size=72))
        empty_icon.pack(pady=10)
        
        empty_label = ctk.CTkLabel(empty_frame, text="Select an API key to view details",
                                   font=ctk.CTkFont(size=16), text_color="gray")
        empty_label.pack(pady=5)
        
        tip_label = ctk.CTkLabel(empty_frame, text="💡 Click '+ Add New Key' to get started",
                                font=ctk.CTkFont(size=12), text_color="gray")
        tip_label.pack(pady=10)
    
    def show_key_details(self, key_data):
        for widget in self.right_panel.winfo_children():
            widget.destroy()
        
        # Header with service icon
        header = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(30, 20))
        
        # Service icon and name
        info_frame = ctk.CTkFrame(header, fg_color="transparent")
        info_frame.pack(side="left")
        
        icon = self.get_service_icon(key_data["name"], 
                                     key_data.get("category"),
                                     key_data.get("url"))
        icon_label = ctk.CTkLabel(info_frame, text=icon, 
                                  font=ctk.CTkFont(size=36))
        icon_label.pack(side="left", padx=(0, 15))
        
        name_label = ctk.CTkLabel(info_frame, text=key_data["name"],
                                  font=ctk.CTkFont(size=28, weight="bold"))
        name_label.pack(side="left")
        
        # Action buttons
        actions_frame = ctk.CTkFrame(header, fg_color="transparent")
        actions_frame.pack(side="right")
        
        delete_btn = ctk.CTkButton(actions_frame, text="🗑️ Delete", width=90, height=35,
                                   command=lambda: self.delete_key(self.selected_index),
                                   fg_color="#EF4444", hover_color="#DC2626",
                                   corner_radius=8)
        delete_btn.pack(side="right", padx=5)
        
        edit_btn = ctk.CTkButton(actions_frame, text="✏️ Edit", width=90, height=35,
                                command=lambda: self.show_edit_dialog(self.selected_index),
                                corner_radius=8)
        edit_btn.pack(side="right", padx=5)
        
        # Details container
        details_frame = ctk.CTkScrollableFrame(self.right_panel, corner_radius=10)
        details_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        # Category badge
        if key_data.get("category"):
            cat_frame = ctk.CTkFrame(details_frame, corner_radius=8)
            cat_frame.pack(fill="x", pady=10)
            
            cat_label = ctk.CTkLabel(cat_frame, text="Category", 
                                     font=ctk.CTkFont(size=12, weight="bold"))
            cat_label.pack(anchor="w", padx=15, pady=(10, 5))
            
            cat_badge = ctk.CTkFrame(cat_frame, corner_radius=15, height=30)
            cat_badge.pack(anchor="w", padx=15, pady=(0, 10))
            
            badge_text = ctk.CTkLabel(cat_badge, text=key_data["category"],
                                     font=ctk.CTkFont(size=12))
            badge_text.pack(padx=15, pady=5)
        
        # API Key section with enhanced UI
        key_frame = ctk.CTkFrame(details_frame, corner_radius=8)
        key_frame.pack(fill="x", pady=15)
        
        key_header = ctk.CTkFrame(key_frame, fg_color="transparent")
        key_header.pack(fill="x", padx=15, pady=(10, 5))
        
        key_label = ctk.CTkLabel(key_header, text="API Key", 
                                 font=ctk.CTkFont(size=12, weight="bold"))
        key_label.pack(side="left")
        
        # Security indicator
        secure_label = ctk.CTkLabel(key_header, text="🔒 Encrypted",
                                    font=ctk.CTkFont(size=10),
                                    text_color="#10B981")
        secure_label.pack(side="right")
        
        key_display = ctk.CTkFrame(key_frame)
        key_display.pack(fill="x", padx=15, pady=(0, 15))
        
        # Masked key display
        masked_key = key_data["key"][:8] + "•" * (len(key_data["key"]) - 13) + key_data["key"][-5:]
        self.key_text = ctk.CTkLabel(key_display, text=masked_key, 
                                     font=ctk.CTkFont(family="Consolas", size=14),
                                     anchor="w")
        self.key_text.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        
        # Action buttons for key
        btn_frame = ctk.CTkFrame(key_display, fg_color="transparent")
        btn_frame.pack(side="right", padx=5)
        
        copy_btn = ctk.CTkButton(btn_frame, text="📋 Copy", width=85, height=32,
                                 command=lambda: self.copy_key(key_data["key"]),
                                 corner_radius=8)
        copy_btn.pack(side="left", padx=2)
        
        self.show_key_var = tk.BooleanVar(value=False)
        self.show_btn = ctk.CTkButton(btn_frame, text="👁️ Show", width=85, height=32,
                                      command=lambda: self.toggle_key_visibility(key_data["key"]),
                                      corner_radius=8)
        self.show_btn.pack(side="left", padx=2)
        
        # Description
        if key_data.get("description"):
            desc_frame = ctk.CTkFrame(details_frame, corner_radius=8)
            desc_frame.pack(fill="x", pady=10)
            
            desc_label = ctk.CTkLabel(desc_frame, text="Description", 
                                     font=ctk.CTkFont(size=12, weight="bold"))
            desc_label.pack(anchor="w", padx=15, pady=(10, 5))
            
            desc_text = ctk.CTkTextbox(desc_frame, height=80, font=ctk.CTkFont(size=12))
            desc_text.insert("1.0", key_data["description"])
            desc_text.configure(state="disabled")
            desc_text.pack(fill="x", padx=15, pady=(0, 10))
        
        # URL
        if key_data.get("url"):
            url_frame = ctk.CTkFrame(details_frame, corner_radius=8)
            url_frame.pack(fill="x", pady=10)
            
            url_label = ctk.CTkLabel(url_frame, text="API Endpoint", 
                                    font=ctk.CTkFont(size=12, weight="bold"))
            url_label.pack(anchor="w", padx=15, pady=(10, 5))
            
            url_text = ctk.CTkLabel(url_frame, text=key_data["url"], 
                                   font=ctk.CTkFont(size=12),
                                   text_color="#3B82F6",
                                   anchor="w")
            url_text.pack(fill="x", padx=15, pady=(0, 10))
        
        # Metadata
        meta_frame = ctk.CTkFrame(details_frame, corner_radius=8)
        meta_frame.pack(fill="x", pady=10)
        
        meta_label = ctk.CTkLabel(meta_frame, text="Metadata", 
                                  font=ctk.CTkFont(size=12, weight="bold"))
        meta_label.pack(anchor="w", padx=15, pady=(10, 5))
        
        if key_data.get("created_at"):
            created_text = ctk.CTkLabel(meta_frame, 
                                        text=f"Created: {key_data['created_at']}", 
                                        font=ctk.CTkFont(size=11),
                                        text_color="gray",
                                        anchor="w")
            created_text.pack(fill="x", padx=15, pady=2)
        
        if key_data.get("updated_at"):
            updated_text = ctk.CTkLabel(meta_frame, 
                                        text=f"Last Updated: {key_data['updated_at']}", 
                                        font=ctk.CTkFont(size=11),
                                        text_color="gray",
                                        anchor="w")
            updated_text.pack(fill="x", padx=15, pady=(2, 10))
    
    def toggle_key_visibility(self, key):
        if self.show_key_var.get():
            masked = key[:8] + "•" * (len(key) - 13) + key[-5:]
            self.key_text.configure(text=masked)
            self.show_btn.configure(text="👁️ Show")
            self.show_key_var.set(False)
        else:
            self.key_text.configure(text=key)
            self.show_btn.configure(text="👁️ Hide")
            self.show_key_var.set(True)
    
    def show_add_dialog(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Add New API Key - NovaVault")
        dialog.geometry("550x700")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Title
        title = ctk.CTkLabel(dialog, text="Add New API Key", 
                             font=ctk.CTkFont(size=22, weight="bold"))
        title.pack(pady=25)
        
        # Form container
        form_scroll = ctk.CTkScrollableFrame(dialog, corner_radius=10)
        form_scroll.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        # Service detection hint
        hint_frame = ctk.CTkFrame(form_scroll, corner_radius=8)
        hint_frame.pack(fill="x", pady=(0, 15))
        
        hint_text = ctk.CTkLabel(hint_frame, 
                                text="💡 NovaVault will automatically detect the service",
                                font=ctk.CTkFont(size=11),
                                text_color="#3B82F6")
        hint_text.pack(padx=10, pady=8)
        
        # Name field
        name_label = ctk.CTkLabel(form_scroll, text="Key Name *", 
                                 font=ctk.CTkFont(size=12, weight="bold"),
                                 anchor="w")
        name_label.pack(fill="x", pady=(10, 5))
        name_entry = ctk.CTkEntry(form_scroll, placeholder_text="e.g., OpenAI Production Key",
                                  height=40, corner_radius=8)
        name_entry.pack(fill="x", pady=(0, 15))
        
        # API Key field
        key_label = ctk.CTkLabel(form_scroll, text="API Key *", 
                                font=ctk.CTkFont(size=12, weight="bold"),
                                anchor="w")
        key_label.pack(fill="x", pady=(10, 5))
        key_entry = ctk.CTkEntry(form_scroll, placeholder_text="sk-...", 
                                height=40, corner_radius=8)
        key_entry.pack(fill="x", pady=(0, 15))
        
        # Category field
        category_label = ctk.CTkLabel(form_scroll, text="Category", 
                                     font=ctk.CTkFont(size=12, weight="bold"),
                                     anchor="w")
        category_label.pack(fill="x", pady=(10, 5))
        
        existing_categories = list(set([key.get("category", "Uncategorized") 
                                        for key in self.api_keys]))
        if not existing_categories:
            existing_categories = ["Development", "Production", "Testing", "Personal", "Staging"]
        
        category_entry = ctk.CTkComboBox(form_scroll, values=existing_categories,
                                         height=40, corner_radius=8)
        category_entry.pack(fill="x", pady=(0, 15))
        
        # URL field
        url_label = ctk.CTkLabel(form_scroll, text="API Endpoint URL", 
                                font=ctk.CTkFont(size=12, weight="bold"),
                                anchor="w")
        url_label.pack(fill="x", pady=(10, 5))
        url_entry = ctk.CTkEntry(form_scroll, placeholder_text="https://api.example.com",
                                 height=40, corner_radius=8)
        url_entry.pack(fill="x", pady=(0, 15))
        
        # Description field
        desc_label = ctk.CTkLabel(form_scroll, text="Description", 
                                 font=ctk.CTkFont(size=12, weight="bold"),
                                 anchor="w")
        desc_label.pack(fill="x", pady=(10, 5))
        desc_entry = ctk.CTkTextbox(form_scroll, height=100, corner_radius=8)
        desc_entry.pack(fill="x", pady=(0, 15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=120, height=40,
                                   command=dialog.destroy,
                                   fg_color="gray", hover_color="darkgray",
                                   corner_radius=8)
        cancel_btn.pack(side="left", padx=5)
        
        save_btn = ctk.CTkButton(btn_frame, text="Save Key", width=120, height=40,
                                 command=lambda: self.save_new_key(
                                     name_entry.get(),
                                     key_entry.get(),
                                     category_entry.get(),
                                     url_entry.get(),
                                     desc_entry.get("1.0", "end-1c"),
                                     dialog
                                 ),
                                 corner_radius=8)
        save_btn.pack(side="right", padx=5)
    
    def show_edit_dialog(self, index):
        key_data = self.api_keys[index]
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Edit API Key - NovaVault")
        dialog.geometry("550x700")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Title
        title = ctk.CTkLabel(dialog, text="Edit API Key", 
                             font=ctk.CTkFont(size=22, weight="bold"))
        title.pack(pady=25)
        
        # Form container
        form_scroll = ctk.CTkScrollableFrame(dialog, corner_radius=10)
        form_scroll.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        # Name field
        name_label = ctk.CTkLabel(form_scroll, text="Key Name *", 
                                 font=ctk.CTkFont(size=12, weight="bold"),
                                 anchor="w")
        name_label.pack(fill="x", pady=(10, 5))
        name_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8)
        name_entry.insert(0, key_data["name"])
        name_entry.pack(fill="x", pady=(0, 15))
        
        # API Key field
        key_label = ctk.CTkLabel(form_scroll, text="API Key *", 
                                font=ctk.CTkFont(size=12, weight="bold"),
                                anchor="w")
        key_label.pack(fill="x", pady=(10, 5))
        key_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8)
        key_entry.insert(0, key_data["key"])
        key_entry.pack(fill="x", pady=(0, 15))
        
        # Category field
        category_label = ctk.CTkLabel(form_scroll, text="Category", 
                                     font=ctk.CTkFont(size=12, weight="bold"),
                                     anchor="w")
        category_label.pack(fill="x", pady=(10, 5))
        
        existing_categories = list(set([key.get("category", "Uncategorized") 
                                        for key in self.api_keys]))
        category_entry = ctk.CTkComboBox(form_scroll, values=existing_categories,
                                         height=40, corner_radius=8)
        category_entry.set(key_data.get("category", ""))
        category_entry.pack(fill="x", pady=(0, 15))
        
        # URL field
        url_label = ctk.CTkLabel(form_scroll, text="API Endpoint URL", 
                                font=ctk.CTkFont(size=12, weight="bold"),
                                anchor="w")
        url_label.pack(fill="x", pady=(10, 5))
        url_entry = ctk.CTkEntry(form_scroll, height=40, corner_radius=8)
        url_entry.insert(0, key_data.get("url", ""))
        url_entry.pack(fill="x", pady=(0, 15))
        
        # Description field
        desc_label = ctk.CTkLabel(form_scroll, text="Description", 
                                 font=ctk.CTkFont(size=12, weight="bold"),
                                 anchor="w")
        desc_label.pack(fill="x", pady=(10, 5))
        desc_entry = ctk.CTkTextbox(form_scroll, height=100, corner_radius=8)
        desc_entry.insert("1.0", key_data.get("description", ""))
        desc_entry.pack(fill="x", pady=(0, 15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=120, height=40,
                                   command=dialog.destroy,
                                   fg_color="gray", hover_color="darkgray",
                                   corner_radius=8)
        cancel_btn.pack(side="left", padx=5)
        
        save_btn = ctk.CTkButton(btn_frame, text="Save Changes", width=140, height=40,
                                 command=lambda: self.update_key(
                                     index,
                                     name_entry.get(),
                                     key_entry.get(),
                                     category_entry.get(),
                                     url_entry.get(),
                                     desc_entry.get("1.0", "end-1c"),
                                     dialog
                                 ),
                                 corner_radius=8)
        save_btn.pack(side="right", padx=5)
    
    def save_new_key(self, name, key, category, url, description, dialog):
        if not name or not key:
            messagebox.showerror("Error", "Name and API Key are required")
            return
        
        new_key = {
            "name": name,
            "key": key,
            "category": category or "Uncategorized",
            "url": url,
            "description": description,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.api_keys.append(new_key)
        self.save_data()
        self.refresh_list()
        dialog.destroy()
        
        # Show success notification
        messagebox.showinfo("Success", f"API key '{name}' added successfully!")
    
    def update_key(self, index, name, key, category, url, description, dialog):
        if not name or not key:
            messagebox.showerror("Error", "Name and API Key are required")
            return
        
        self.api_keys[index]["name"] = name
        self.api_keys[index]["key"] = key
        self.api_keys[index]["category"] = category or "Uncategorized"
        self.api_keys[index]["url"] = url
        self.api_keys[index]["description"] = description
        self.api_keys[index]["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.save_data()
        self.refresh_list()
        self.show_key_details(self.api_keys[index])
        dialog.destroy()
        messagebox.showinfo("Success", "API key updated successfully!")
    
    def delete_key(self, index):
        key_name = self.api_keys[index]['name']
        result = messagebox.askyesno("Confirm Delete", 
                                     f"Are you sure you want to delete '{key_name}'?\n\nThis action cannot be undone.")
        if result:
            del self.api_keys[index]
            self.save_data()
            self.refresh_list()
            self.show_empty_state()
            messagebox.showinfo("Success", f"API key '{key_name}' deleted successfully")
    
    def copy_key(self, key):
        pyperclip.copy(key)
        # Show temporary success message
        messagebox.showinfo("Copied!", "API key copied to clipboard successfully!")
    
    def filter_keys(self, *args):
        search_term = self.search_var.get().lower()
        category = self.category_var.get() if hasattr(self, 'category_var') else "All Categories"
        
        self.filtered_keys = []
        for key in self.api_keys:
            if category != "All Categories" and key.get("category", "Uncategorized") != category:
                continue
            
            if search_term:
                if (search_term in key["name"].lower() or 
                    search_term in key.get("category", "").lower() or
                    search_term in key.get("description", "").lower() or
                    search_term in key.get("url", "").lower()):
                    self.filtered_keys.append(key)
            else:
                self.filtered_keys.append(key)
        
        self.refresh_list()
    
    def save_data(self):
        if self.cipher_suite:
            data_json = json.dumps(self.api_keys)
            encrypted_data = self.cipher_suite.encrypt(data_json.encode())
            
            with open(self.data_file, 'wb') as f:
                f.write(encrypted_data)
    
    def load_data(self):
        if os.path.exists(self.data_file) and self.cipher_suite:
            try:
                with open(self.data_file, 'rb') as f:
                    encrypted_data = f.read()
                
                if encrypted_data:
                    decrypted_data = self.cipher_suite.decrypt(encrypted_data)
                    self.api_keys = json.loads(decrypted_data.decode())
                else:
                    self.api_keys = []
            except:
                self.api_keys = []
        else:
            self.api_keys = []
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = NovaVault()
    app.run()