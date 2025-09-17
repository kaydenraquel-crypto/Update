import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import json
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import pyperclip
from datetime import datetime
import hashlib

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class APIKeyManager:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("API Key Vault")
        self.root.geometry("1200x700")
        
        # Set window icon (optional)
        self.root.resizable(True, True)
        
        # Data storage
        self.data_file = "api_keys.encrypted"
        self.config_file = "config.json"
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
    
    def setup_master_password(self):
        self.clear_window()
        
        # Setup frame
        setup_frame = ctk.CTkFrame(self.root, corner_radius=20)
        setup_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        title = ctk.CTkLabel(setup_frame, text="Welcome to API Key Vault", 
                             font=ctk.CTkFont(size=28, weight="bold"))
        title.pack(padx=40, pady=(30, 10))
        
        subtitle = ctk.CTkLabel(setup_frame, text="Create your master password", 
                                font=ctk.CTkFont(size=14))
        subtitle.pack(padx=40, pady=(0, 20))
        
        # Password fields
        self.setup_pass1 = ctk.CTkEntry(setup_frame, placeholder_text="Master Password", 
                                        show="•", width=300, height=40)
        self.setup_pass1.pack(padx=40, pady=10)
        
        self.setup_pass2 = ctk.CTkEntry(setup_frame, placeholder_text="Confirm Password", 
                                        show="•", width=300, height=40)
        self.setup_pass2.pack(padx=40, pady=10)
        
        # Password strength indicator
        self.strength_label = ctk.CTkLabel(setup_frame, text="", font=ctk.CTkFont(size=12))
        self.strength_label.pack(padx=40, pady=5)
        
        self.setup_pass1.bind("<KeyRelease>", self.check_password_strength)
        
        # Create button
        create_btn = ctk.CTkButton(setup_frame, text="Create Vault", width=300, height=40,
                                   command=self.create_master_password,
                                   font=ctk.CTkFont(size=14, weight="bold"))
        create_btn.pack(padx=40, pady=(20, 30))
    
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
        
        if strength <= 2:
            self.strength_label.configure(text=f"Weak - Add: {', '.join(feedback)}", text_color="red")
        elif strength == 3:
            self.strength_label.configure(text="Medium", text_color="orange")
        elif strength == 4:
            self.strength_label.configure(text="Good", text_color="yellow")
        else:
            self.strength_label.configure(text="Strong", text_color="green")
    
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
            "salt": base64.b64encode(salt).decode()
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config, f)
        
        # Initialize empty data file
        self.save_data()
        
        messagebox.showinfo("Success", "Vault created successfully!")
        self.main_interface()
    
    def login_screen(self):
        self.clear_window()
        
        # Login frame
        login_frame = ctk.CTkFrame(self.root, corner_radius=20)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        title = ctk.CTkLabel(login_frame, text="API Key Vault", 
                             font=ctk.CTkFont(size=32, weight="bold"))
        title.pack(padx=60, pady=(40, 10))
        
        # Lock icon (text representation)
        lock_icon = ctk.CTkLabel(login_frame, text="🔒", font=ctk.CTkFont(size=48))
        lock_icon.pack(pady=10)
        
        # Password field
        self.login_pass = ctk.CTkEntry(login_frame, placeholder_text="Enter Master Password", 
                                       show="•", width=300, height=40)
        self.login_pass.pack(padx=60, pady=20)
        self.login_pass.bind("<Return>", lambda e: self.verify_login())
        
        # Login button
        login_btn = ctk.CTkButton(login_frame, text="Unlock Vault", width=300, height=40,
                                  command=self.verify_login,
                                  font=ctk.CTkFont(size=14, weight="bold"))
        login_btn.pack(padx=60, pady=(10, 40))
    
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
        
        # Left panel
        left_panel = ctk.CTkFrame(self.root, corner_radius=0)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        
        # Header
        header_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(header_frame, text="API Keys", 
                             font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(side="left")
        
        # Add button
        add_btn = ctk.CTkButton(header_frame, text="+ Add Key", width=100, height=32,
                                command=self.show_add_dialog,
                                font=ctk.CTkFont(size=13, weight="bold"))
        add_btn.pack(side="right")
        
        # Search bar
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_keys)
        search_entry = ctk.CTkEntry(left_panel, placeholder_text="🔍 Search keys...", 
                                    textvariable=self.search_var, height=35)
        search_entry.pack(fill="x", padx=20, pady=10)
        
        # Category filter
        self.category_var = tk.StringVar(value="All")
        categories = ["All"] + list(set([key.get("category", "Uncategorized") 
                                         for key in self.api_keys]))
        
        if len(categories) > 1:
            category_menu = ctk.CTkOptionMenu(left_panel, values=categories,
                                             variable=self.category_var,
                                             command=self.filter_keys, height=32)
            category_menu.pack(fill="x", padx=20, pady=(0, 10))
        
        # Keys list with scrollbar
        list_frame = ctk.CTkFrame(left_panel)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        self.keys_listbox = tk.Listbox(list_frame, bg="#212121", fg="white",
                                       selectbackground="#1f538d", selectforeground="white",
                                       font=("Segoe UI", 11), bd=0, highlightthickness=0)
        self.keys_listbox.pack(side="left", fill="both", expand=True)
        self.keys_listbox.bind("<<ListboxSelect>>", self.on_key_select)
        
        scrollbar = ctk.CTkScrollbar(list_frame, command=self.keys_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.keys_listbox.config(yscrollcommand=scrollbar.set)
        
        # Right panel (details)
        self.right_panel = ctk.CTkFrame(self.root, corner_radius=0)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        
        # Initial state
        self.show_empty_state()
        self.refresh_list()
    
    def show_empty_state(self):
        for widget in self.right_panel.winfo_children():
            widget.destroy()
        
        empty_label = ctk.CTkLabel(self.right_panel, text="Select an API key to view details",
                                   font=ctk.CTkFont(size=16), text_color="gray")
        empty_label.place(relx=0.5, rely=0.5, anchor="center")
    
    def on_key_select(self, event):
        selection = self.keys_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        if index < len(self.filtered_keys):
            key_data = self.filtered_keys[index]
            self.selected_index = self.api_keys.index(key_data)
            self.show_key_details(key_data)
    
    def show_key_details(self, key_data):
        for widget in self.right_panel.winfo_children():
            widget.destroy()
        
        # Header with actions
        header = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(30, 20))
        
        name_label = ctk.CTkLabel(header, text=key_data["name"],
                                  font=ctk.CTkFont(size=28, weight="bold"))
        name_label.pack(side="left")
        
        # Action buttons
        actions_frame = ctk.CTkFrame(header, fg_color="transparent")
        actions_frame.pack(side="right")
        
        delete_btn = ctk.CTkButton(actions_frame, text="Delete", width=80, height=32,
                                   command=lambda: self.delete_key(self.selected_index),
                                   fg_color="red", hover_color="darkred")
        delete_btn.pack(side="right", padx=5)
        
        edit_btn = ctk.CTkButton(actions_frame, text="Edit", width=80, height=32,
                                command=lambda: self.show_edit_dialog(self.selected_index))
        edit_btn.pack(side="right", padx=5)
        
        # Details container
        details_frame = ctk.CTkScrollableFrame(self.right_panel)
        details_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        # Category
        if key_data.get("category"):
            self.create_detail_row(details_frame, "Category", key_data["category"])
        
        # API Key
        key_frame = ctk.CTkFrame(details_frame)
        key_frame.pack(fill="x", pady=15)
        
        key_label = ctk.CTkLabel(key_frame, text="API Key", 
                                 font=ctk.CTkFont(size=12, weight="bold"))
        key_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        key_display = ctk.CTkFrame(key_frame)
        key_display.pack(fill="x", padx=10, pady=(0, 10))
        
        # Masked key display
        masked_key = key_data["key"][:10] + "•" * (len(key_data["key"]) - 15) + key_data["key"][-5:]
        key_text = ctk.CTkLabel(key_display, text=masked_key, 
                                font=ctk.CTkFont(family="Consolas", size=13))
        key_text.pack(side="left", padx=10, pady=10)
        
        # Copy button
        copy_btn = ctk.CTkButton(key_display, text="📋 Copy", width=100, height=32,
                                 command=lambda: self.copy_key(key_data["key"]))
        copy_btn.pack(side="right", padx=10)
        
        # Show/Hide button
        self.show_key_var = tk.BooleanVar(value=False)
        show_btn = ctk.CTkButton(key_display, text="👁 Show", width=100, height=32,
                                 command=lambda: self.toggle_key_visibility(key_data["key"], 
                                                                            key_text, show_btn))
        show_btn.pack(side="right", padx=5)
        
        # Description
        if key_data.get("description"):
            self.create_detail_row(details_frame, "Description", key_data["description"], multiline=True)
        
        # URL
        if key_data.get("url"):
            self.create_detail_row(details_frame, "URL", key_data["url"])
        
        # Metadata
        if key_data.get("created_at"):
            self.create_detail_row(details_frame, "Created", key_data["created_at"])
        
        if key_data.get("updated_at"):
            self.create_detail_row(details_frame, "Last Updated", key_data["updated_at"])
    
    def create_detail_row(self, parent, label, value, multiline=False):
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="x", pady=10)
        
        label_widget = ctk.CTkLabel(frame, text=label, 
                                   font=ctk.CTkFont(size=12, weight="bold"))
        label_widget.pack(anchor="w", padx=10, pady=(10, 5))
        
        if multiline:
            value_widget = ctk.CTkTextbox(frame, height=80, font=ctk.CTkFont(size=12))
            value_widget.insert("1.0", value)
            value_widget.configure(state="disabled")
            value_widget.pack(fill="x", padx=10, pady=(0, 10))
        else:
            value_widget = ctk.CTkLabel(frame, text=value, font=ctk.CTkFont(size=13))
            value_widget.pack(anchor="w", padx=10, pady=(0, 10))
    
    def toggle_key_visibility(self, key, label, button):
        if self.show_key_var.get():
            masked = key[:10] + "•" * (len(key) - 15) + key[-5:]
            label.configure(text=masked)
            button.configure(text="👁 Show")
            self.show_key_var.set(False)
        else:
            label.configure(text=key)
            button.configure(text="👁 Hide")
            self.show_key_var.set(True)
    
    def show_add_dialog(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Add API Key")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Title
        title = ctk.CTkLabel(dialog, text="Add New API Key", 
                             font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(pady=20)
        
        # Form fields
        fields_frame = ctk.CTkFrame(dialog)
        fields_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        # Name
        name_label = ctk.CTkLabel(fields_frame, text="Name *", 
                                 font=ctk.CTkFont(size=12, weight="bold"))
        name_label.pack(anchor="w", pady=(10, 5))
        name_entry = ctk.CTkEntry(fields_frame, placeholder_text="e.g., OpenAI Production")
        name_entry.pack(fill="x", pady=(0, 15))
        
        # API Key
        key_label = ctk.CTkLabel(fields_frame, text="API Key *", 
                                font=ctk.CTkFont(size=12, weight="bold"))
        key_label.pack(anchor="w", pady=(10, 5))
        key_entry = ctk.CTkEntry(fields_frame, placeholder_text="sk-...")
        key_entry.pack(fill="x", pady=(0, 15))
        
        # Category
        category_label = ctk.CTkLabel(fields_frame, text="Category", 
                                     font=ctk.CTkFont(size=12, weight="bold"))
        category_label.pack(anchor="w", pady=(10, 5))
        
        existing_categories = list(set([key.get("category", "Uncategorized") 
                                        for key in self.api_keys]))
        if not existing_categories:
            existing_categories = ["Development", "Production", "Testing", "Personal"]
        
        category_entry = ctk.CTkComboBox(fields_frame, values=existing_categories)
        category_entry.pack(fill="x", pady=(0, 15))
        
        # URL
        url_label = ctk.CTkLabel(fields_frame, text="URL", 
                                font=ctk.CTkFont(size=12, weight="bold"))
        url_label.pack(anchor="w", pady=(10, 5))
        url_entry = ctk.CTkEntry(fields_frame, placeholder_text="https://api.example.com")
        url_entry.pack(fill="x", pady=(0, 15))
        
        # Description
        desc_label = ctk.CTkLabel(fields_frame, text="Description", 
                                 font=ctk.CTkFont(size=12, weight="bold"))
        desc_label.pack(anchor="w", pady=(10, 5))
        desc_entry = ctk.CTkTextbox(fields_frame, height=80)
        desc_entry.pack(fill="x", pady=(0, 15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=100,
                                   command=dialog.destroy,
                                   fg_color="gray", hover_color="darkgray")
        cancel_btn.pack(side="left", padx=5)
        
        save_btn = ctk.CTkButton(btn_frame, text="Save", width=100,
                                 command=lambda: self.save_new_key(
                                     name_entry.get(),
                                     key_entry.get(),
                                     category_entry.get(),
                                     url_entry.get(),
                                     desc_entry.get("1.0", "end-1c"),
                                     dialog
                                 ))
        save_btn.pack(side="right", padx=5)
    
    def show_edit_dialog(self, index):
        key_data = self.api_keys[index]
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Edit API Key")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Title
        title = ctk.CTkLabel(dialog, text="Edit API Key", 
                             font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(pady=20)
        
        # Form fields
        fields_frame = ctk.CTkFrame(dialog)
        fields_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        # Name
        name_label = ctk.CTkLabel(fields_frame, text="Name *", 
                                 font=ctk.CTkFont(size=12, weight="bold"))
        name_label.pack(anchor="w", pady=(10, 5))
        name_entry = ctk.CTkEntry(fields_frame)
        name_entry.insert(0, key_data["name"])
        name_entry.pack(fill="x", pady=(0, 15))
        
        # API Key
        key_label = ctk.CTkLabel(fields_frame, text="API Key *", 
                                font=ctk.CTkFont(size=12, weight="bold"))
        key_label.pack(anchor="w", pady=(10, 5))
        key_entry = ctk.CTkEntry(fields_frame)
        key_entry.insert(0, key_data["key"])
        key_entry.pack(fill="x", pady=(0, 15))
        
        # Category
        category_label = ctk.CTkLabel(fields_frame, text="Category", 
                                     font=ctk.CTkFont(size=12, weight="bold"))
        category_label.pack(anchor="w", pady=(10, 5))
        
        existing_categories = list(set([key.get("category", "Uncategorized") 
                                        for key in self.api_keys]))
        category_entry = ctk.CTkComboBox(fields_frame, values=existing_categories)
        category_entry.set(key_data.get("category", ""))
        category_entry.pack(fill="x", pady=(0, 15))
        
        # URL
        url_label = ctk.CTkLabel(fields_frame, text="URL", 
                                font=ctk.CTkFont(size=12, weight="bold"))
        url_label.pack(anchor="w", pady=(10, 5))
        url_entry = ctk.CTkEntry(fields_frame)
        url_entry.insert(0, key_data.get("url", ""))
        url_entry.pack(fill="x", pady=(0, 15))
        
        # Description
        desc_label = ctk.CTkLabel(fields_frame, text="Description", 
                                 font=ctk.CTkFont(size=12, weight="bold"))
        desc_label.pack(anchor="w", pady=(10, 5))
        desc_entry = ctk.CTkTextbox(fields_frame, height=80)
        desc_entry.insert("1.0", key_data.get("description", ""))
        desc_entry.pack(fill="x", pady=(0, 15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=100,
                                   command=dialog.destroy,
                                   fg_color="gray", hover_color="darkgray")
        cancel_btn.pack(side="left", padx=5)
        
        save_btn = ctk.CTkButton(btn_frame, text="Save Changes", width=120,
                                 command=lambda: self.update_key(
                                     index,
                                     name_entry.get(),
                                     key_entry.get(),
                                     category_entry.get(),
                                     url_entry.get(),
                                     desc_entry.get("1.0", "end-1c"),
                                     dialog
                                 ))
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
        messagebox.showinfo("Success", "API key added successfully")
    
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
        messagebox.showinfo("Success", "API key updated successfully")
    
    def delete_key(self, index):
        result = messagebox.askyesno("Confirm Delete", 
                                     f"Are you sure you want to delete '{self.api_keys[index]['name']}'?")
        if result:
            del self.api_keys[index]
            self.save_data()
            self.refresh_list()
            self.show_empty_state()
            messagebox.showinfo("Success", "API key deleted successfully")
    
    def copy_key(self, key):
        pyperclip.copy(key)
        messagebox.showinfo("Copied", "API key copied to clipboard")
    
    def filter_keys(self, *args):
        search_term = self.search_var.get().lower()
        category = self.category_var.get() if hasattr(self, 'category_var') else "All"
        
        self.filtered_keys = []
        for key in self.api_keys:
            if category != "All" and key.get("category", "Uncategorized") != category:
                continue
            
            if search_term:
                if (search_term in key["name"].lower() or 
                    search_term in key.get("category", "").lower() or
                    search_term in key.get("description", "").lower()):
                    self.filtered_keys.append(key)
            else:
                self.filtered_keys.append(key)
        
        self.refresh_list()
    
    def refresh_list(self):
        self.keys_listbox.delete(0, tk.END)
        
        if not hasattr(self, 'filtered_keys'):
            self.filtered_keys = self.api_keys
        
        for key in self.filtered_keys:
            display_text = f"  {key['name']}"
            if key.get("category"):
                display_text += f"  [{key['category']}]"
            self.keys_listbox.insert(tk.END, display_text)
    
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
    app = APIKeyManager()
    app.run()