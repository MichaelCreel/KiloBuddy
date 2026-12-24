#!/usr/bin/env python3

import subprocess
import sys
import time
import venv
import os
import platform
import shutil
import zipfile
import urllib.request
import filecmp
import hashlib

REQUIRED_PACKAGES = ["google-genai", "openai", "anthropic", "sounddevice", "tk", "requests", "customtkinter", "vosk", "psutil", "PyQt5", "send2trash", "rapidfuzz"]

WINDOWS_PACKAGES = []
MACOS_PACKAGES = []
LINUX_PACKAGES = []

LOCAL_MODELS = [
    "gemma4:e2b",
    "gemma4:e4b",
]

SYSTEM_PACKAGE_HINTS = {
    "Linux": [
        "If you encounter issues with audio input, ensure that your microphone is functioning properly.",
        "If your microphone is functioning, ensure the correct drivers are installed on your system."
    ],
    "Windows": [
        "If you encounter issues with audio input, ensure that your microphone is functioning properly.",
        "If your microphone is functioning, ensure that you have the correct audio drivers using check for updates in system settings."
    ],
    "Darwin": [
        "If you encounter issues with audio input, ensure that your microphone is functioning properly.",
        "If your microphone is functioning, ensure the correct drivers are installed on your system."
    ]
}

# Compare files
def files_are_different(file1, file2):
    if not os.path.exists(file1) or not os.path.exists(file2):
        return True
    return not filecmp.cmp(file1, file2, shallow=False)

def get_file_hash(filepath):
    if not os.path.exists(filepath):
        return None
    
    hash_sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    except Exception:
        return None

# Remove old installation if exists
def remove_old_installation(install_dir):
    if os.path.exists(install_dir):
        print(f"Removing old installation at: {install_dir}")
        shutil.rmtree(install_dir)

# Get the installation directory for the platform
def get_install_directory():
    system = platform.system()
    if system == "Windows":
        # Windows: %APPDATA%\KiloBuddy
        return os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), 'KiloBuddy')
    else:
        # Unix (Linux/macOS): ~/.kilobuddy
        return os.path.expanduser('~/.kilobuddy')

# Create and set up directory of installation
def setup_install_directory():
    install_dir = get_install_directory()
    
    if not os.path.exists(install_dir):
        print(f"Creating installation directory: {install_dir}")
        os.makedirs(install_dir, exist_ok=True)
    
    # Copy current files to install directory for all systems
    current_files = ['KiloBuddy.py', 'initial_prompt', 'prompt', 'os_version', 'version', 'StackSansText-ExtraLight.ttf', 'StackSansText-Light.ttf', 'StackSansText-Medium.ttf', 'tutorial_images']
    windows_current_files = ['icon.ico']
    macos_current_files = ['icon.png']
    linux_current_files = ['icon.png']
    # Files that should always be updated (core application files)
    always_update_files = ['KiloBuddy.py', 'version', 'prompt', 'icon.png', 'icon.ico']
    # Files that should NOT be overwritten if they exist (user just configured them)
    user_configured_files = ['settings', 'updates']
    
    if platform.system() == "Windows":
        current_files += windows_current_files
    if platform.system() == "Darwin":
        current_files += macos_current_files
    if platform.system() == "Linux":
        current_files += linux_current_files

    for file in current_files:
        dest_path = os.path.join(install_dir, file)
        if os.path.isdir(file):
            print(f"Copying directory {file}...")
            shutil.copytree(file, dest_path, dirs_exist_ok=True)
        elif os.path.exists(file):
            
            if file in always_update_files:
                # Always update core application files
                print(f"Updating {file} in installation directory...")
                shutil.copy2(file, dest_path)
            elif file in user_configured_files:
                if os.path.exists(dest_path):
                    # Don't overwrite user-configured files that already exist
                    print(f"Preserving user-configured {file}")
                else:
                    # Copy default file if user hasn't configured it yet
                    print(f"Copying default {file} to installation directory...")
                    shutil.copy2(file, dest_path)
            else:
                # Copy other files if they don't exist, or update if different
                if os.path.exists(dest_path):
                    if files_are_different(file, dest_path):
                        print(f"Updating {file} (changes detected)...")
                        shutil.copy2(file, dest_path)
                    else:
                        print(f"Preserving existing {file} (no changes)")
                else:
                    print(f"Copying {file} to installation directory...")
                    shutil.copy2(file, dest_path)
    
    return install_dir

# Ask user about update preferences
def ask_update_preferences(install_dir):
    import tkinter as tk
    from tkinter import messagebox

    preference = {"value": "release"}

    def show_update_preference_dialog():
        try:
            dialog = tk.Toplevel()
            dialog.title("Update Notifications")
            dialog.geometry("1000x550")
            dialog.configure(bg="#1e1e1e")
            dialog.resizable(False, False)
            dialog.transient()
            dialog.grab_set()
            
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
            y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
            dialog.geometry(f"+{x}+{y}")

            if os.path.exists("icon.png"):
                try:
                    dialog.iconphoto(False, tk.PhotoImage(file="icon.png"))
                except:
                    pass
            
            main_frame = tk.Frame(dialog, bg="#1e1e1e", padx=30, pady=30)
            main_frame.pack(fill="both", expand=True)
            
            title_label = tk.Label(main_frame, text="Update Notifications", 
                                 font=("Arial", 18, "bold"), 
                                 fg="#4CAF50", bg="#1e1e1e")
            title_label.pack(pady=(0, 20))
            
            desc_text = ("KiloBuddy can notify you when updates are available.\n"
                        "Choose which types of updates you'd like to be notified about:")
            desc_label = tk.Label(main_frame, text=desc_text, 
                                font=("Arial", 11), 
                                fg="white", bg="#1e1e1e",
                                justify="left", wraplength=400)
            desc_label.pack(pady=(0, 25))
            
            radio_frame = tk.Frame(main_frame, bg="#1e1e1e")
            radio_frame.pack(pady=(0, 30))
            
            choice_var = tk.StringVar(value="release")
            
            stable_radio = tk.Radiobutton(radio_frame, 
                                        text="Stable releases only (Recommended)", 
                                        variable=choice_var, 
                                        value="release",
                                        font=("Arial", 11, "bold"),
                                        fg="#B4D2B5", bg="#1e1e1e",
                                        selectcolor="#2e2e2e",
                                        activebackground="#1e1e1e",
                                        activeforeground="#CEFFCF")
            stable_radio.pack(anchor="w", pady=(0, 5))
            
            all_radio = tk.Radiobutton(radio_frame, 
                                     text="All releases", 
                                     variable=choice_var, 
                                     value="pre-release",
                                     font=("Arial", 11, "bold"),
                                     fg="#D8B3B3", bg="#1e1e1e",
                                     selectcolor="#2e2e2e",
                                     activebackground="#1e1e1e",
                                     activeforeground="#FFC8C8")
            all_radio.pack(anchor="w", pady=(0, 5))

            none_radio = tk.Radiobutton(radio_frame,
                                     text="None", 
                                     variable=choice_var, 
                                     value="none",
                                     font=("Arial", 11, "bold"),
                                     fg="#C9B79B", bg="#1e1e1e",
                                     selectcolor="#2e2e2e",
                                     activebackground="#1e1e1e",
                                     activeforeground="#FFEBC5")
            none_radio.pack(anchor="w", pady=(0, 5))
            
            button_frame = tk.Frame(main_frame, bg="#1e1e1e")
            button_frame.pack(pady=(20, 0))
            
            def save_and_close():
                preference["value"] = choice_var.get()
                dialog.destroy()
            
            ok_btn = tk.Button(button_frame, text="Continue", 
                             command=save_and_close,
                             bg="#4CAF50", fg="white", 
                             font=("Arial", 11, "bold"),
                             padx=30, pady=10,
                             relief="flat",
                             cursor="hand2")
            ok_btn.pack()

            dialog.wait_window()
            
        except Exception as e:
            print(f"Error showing update preference dialog: {e}")
            preference["value"] = "release"
    
    show_update_preference_dialog()
    
    # Save the preference to updates file
    try:
        updates_file = os.path.join(install_dir, "updates")
        with open(updates_file, "w") as f:
            f.write(preference["value"])
        print(f"Update preference saved: {preference['value']}")
    except Exception as e:
        print(f"Failed to save update preference: {e}")
    
    return preference["value"]

# Check if environments needs to be rebuilt (python version mismatch)
def needs_rebuild(venv_path):
    cfg = os.path.join(venv_path, "pyvenv.cfg")
    if not os.path.exists(cfg):
        return True
    with open(cfg, "r") as f:
        for line in f:
            if line.startswith("version"):
                version = line.split("=")[1].strip()
                current = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
                return version != current
    return True

# Create a virtual environment for the app
def create_virtual_env(install_dir):
    venv_path = os.path.join(install_dir, "kilobuddy_env")
    if needs_rebuild(venv_path):
        shutil.rmtree(venv_path, ignore_errors=True)
    print(f"Creating virtual environment at: {venv_path}")
    venv.create(venv_path, with_pip=True)
    return venv_path

def print_system_package_hints():
    system = platform.system()
    hints = SYSTEM_PACKAGE_HINTS.get(system)
    if hints:
        print("\nSystem package hints:")
        for hint in hints:
            print(hint)

# Install packages into the virtual environment
def install_packages(install_dir):
    # Use the virtual environment python instead of system python
    venv_path = os.path.join(install_dir, "kilobuddy_env")
    python_path = os.path.join(venv_path, "bin", "python") if platform.system() != "Windows" else os.path.join(venv_path, "Scripts", "python.exe")

    print_system_package_hints()

    for package in REQUIRED_PACKAGES:
        print(f"Installing {package}...")
        subprocess.check_call([python_path, "-m", "pip", "install", package])

    system = platform.system()
    if system == "Windows":
        for package in WINDOWS_PACKAGES:
            print(f"Installing Windows-specific package {package}...")
            subprocess.check_call([python_path, "-m", "pip", "install", package])
    elif system == "Darwin":
        for package in MACOS_PACKAGES:
            print(f"Installing macOS-specific package {package}...")
            subprocess.check_call([python_path, "-m", "pip", "install", package])
    elif system == "Linux":
        for package in LINUX_PACKAGES:
            print(f"Installing Linux-specific package {package}...")
            subprocess.check_call([python_path, "-m", "pip", "install", package])

    print("KiloBuddy installed successfully. The original download folder can now be deleted.")

# Download and install Ollama
def install_ollama():
    system = platform.system()
    if system == "Windows":
        try:
            ollama_msi_url = "https://ollama.com/download/OllamaSetup.exe"
            msi_path = os.path.join(os.getenv("TEMP"), "OllamaSetup.exe")

            print("Downloading Ollama for Windows...")
            urllib.request.urlretrieve(ollama_msi_url, msi_path)

            print("Running Ollama Installer...")
            subprocess.run([msi_path, "/S"], check=True)

            print("Ollama installed successfully.")
            return True
        except Exception as e:
            print(f"Failed to install Ollama on Windows: {e}")
            return False

    if system == "Darwin":
        try:
            ollama_dmg_url = "https://ollama.com/download/Ollama.dmg"
            dmg_path = os.path.join("/tmp", "Ollama.dmg")

            print("Downloading Ollama for macOS...")
            import ssl
            ssl_context = ssl._create_unverified_context()
            with urllib.request.urlopen(ollama_dmg_url, context=ssl_context) as response, open(dmg_path, 'wb') as out_file:
                out_file.write(response.read())

            print("Mounting DMG...")
            subprocess.run(["hdiutil", "attach", dmg_path, "-nobrowse"], check=True)

            #print("Copying Ollama to Applications...")
            #subprocess.run(["cp", "-R", "/Volumes/Ollama/Ollama.app", "/Applications/"], check=True)

            user_apps_dir = "/Applications"
            os.makedirs(user_apps_dir, exist_ok=True)
            ollama_dest = os.path.join(user_apps_dir, "Ollama.app")

            if os.path.exists(ollama_dest):
                shutil.rmtree(ollama_dest)

            print("Copying Ollama to user Applications...")
            subprocess.run(["cp", "-R", "/Volumes/Ollama/Ollama.app", user_apps_dir], check=True)

            print("Unmounting DMG...")
            subprocess.run(["hdiutil", "detach", "/Volumes/Ollama", "-quiet"], check=True)

            print("Ollama installed successfully.")
            return True
        except Exception as e:
            print(f"Failed to install Ollama on macOS: {e}")
            return False
    if system == "Linux":
        try:
            print("Installing Ollama for Linux...")
            subprocess.run(["bash", "-c", "curl -s https://ollama.com/install.sh | sh"], check=True)

            print("Ollama installed successfully.")
            return True
        except Exception as e:
            print(f"Failed to install Ollama on Linux: {e}")
            return False
    else:
        print("Unsupported OS for Ollama installation. Please install Ollama manually.")
        return False

def get_ollama_executable():
    if platform.system() == "Darwin":
        paths = [
            os.path.expanduser("~/Applications/Ollama.app/Contents/Resources/ollama"),
            "/Applications/Ollama.app/Contents/Resources/ollama"
        ]
        for path in paths:
            if os.path.exists(path):
                return path
    return "ollama"

# Download a local model
def install_local_model(model_name):
    print(f"Installing local model: {model_name}")
    try:
        ollama_executable = get_ollama_executable()
        subprocess.run([ollama_executable, "pull", model_name], check=True)
        print(f"Model {model_name} installed successfully.")
        return True
    except Exception as e:
        print(f"Failed to install {model_name}: {e}")
        return False

# Download and install Vosk model
def install_vosk_model(install_dir):
    model_dir = os.path.join(install_dir, "vosk-model")
    if os.path.exists(model_dir):
        print("Vosk model already exists, skipping download...")
        return True
    
    print("Downloading Vosk speech recognition model...")
    model_url = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
    model_zip = os.path.join(install_dir, "vosk-model.zip")
    
    try:
        if platform.system() == "Darwin":
            import ssl
            ssl_context = ssl._create_unverified_context()
            with urllib.request.urlopen(model_url, context=ssl_context) as response, open(model_zip, 'wb') as out_file:
                out_file.write(response.read())
        else:
            urllib.request.urlretrieve(model_url, model_zip)

        print("Extracting Vosk model...")
        
        with zipfile.ZipFile(model_zip, 'r') as zip_ref:
            zip_ref.extractall(install_dir)
        
        extracted_dir = os.path.join(install_dir, "vosk-model-small-en-us-0.15")
        if os.path.exists(extracted_dir):
            os.rename(extracted_dir, model_dir)
        
        os.remove(model_zip)
        print("Vosk model installed successfully")
        return True
    except Exception as e:
        print(f"Failed to download Vosk model: {e}")
        return False

def run_terminal_installer():
    print("=== KiloBuddy Installer Terminal Mode ===")
    
    # Get installation directory and create it
    install_dir = get_install_directory()
    
    if not os.path.exists(install_dir):
        print(f"Creating installation directory: {install_dir}")
        os.makedirs(install_dir, exist_ok=True)
    
    # Collect all settings
    settings_content = []
    
    # Get API keys from user
    print("\n=== AI API Keys Setup ===")
    print("KiloBuddy supports multiple AI providers. You can enter keys for any or all of them.")
    
    # Gemini API Key
    print("Gemini API (Google):")
    print("Get your API key from: https://aistudio.google.com/api-keys")
    gemini_key = input("Enter your Gemini API Key (or press Enter to skip): ").strip()
    
    # ChatGPT API Key
    print("\nChatGPT API (OpenAI):")
    print("Get your API key from: https://platform.openai.com/api-keys")
    chatgpt_key = input("Enter your ChatGPT API Key (or press Enter to skip): ").strip()
    
    # Claude API Key
    print("\nClaude API (Anthropic):")
    print("Get your API key from: https://console.anthropic.com/")
    claude_key = input("Enter your Claude API Key (or press Enter to skip): ").strip()
    
    # Check if at least one key was provided
    keys_provided = [gemini_key, chatgpt_key, claude_key]
    if not any(key and key not in ["null", "", "none"] for key in keys_provided):
        print("WARNING: No API keys provided. KiloBuddy will not function properly without at least one AI provider. API keys will need to be manually saved.")
        continue_choice = input("Continue installation anyway? (y/n): ").lower()
        if continue_choice not in ['y', 'yes']:
            return
    
    print("\n=== Local Model Management ===")
    print("Do you want to use local models?")

    while True:
        choice = input("Enter your choice (y/n): ").lower().strip()
        if choice == "y":
            use_local_models = True
            break
        elif choice == "n":
            use_local_models = False
            break
        else:
            print("Enter 'y' or 'n'")

    do_install_ollama = False
    manage_ollama = False
    if use_local_models:
        print("Do you want to install Ollama? (Required for local models)")
        print("If you have already installed Ollama, type 'n'.")
        
        while True:
            choice = input("Enter your choice (y/n): ").lower().strip()
            if choice == "y":
                do_install_ollama = True
                break
            elif choice == "n":
                do_install_ollama = False
                break
            else:
                print("Enter 'y' or 'n'")

        print("Do you want KiloBuddy to manage Ollama?")

        while True:
            choice = input("Enter your choice (y/n): ").lower().strip()
            if choice == "y":
                manage_ollama = True
                settings_content.append("manage_ollama: true")
                break
            elif choice == "n":
                manage_ollama = False
                settings_content.append("manage_ollama: false")
                break
            else:
                print("Enter 'y' or 'n'")

    # Ask for AI preference
    print("\n=== AI Provider Preference ===")
    print("KiloBuddy can try multiple AI providers in order of preference.")
    print("Enter up to 3 AI providers in order of preference (capitalization doesn't matter):")
    if use_local_models:
        print("Available providers: gemini, chatgpt, claude, " + ", ".join(LOCAL_MODELS))
    else:
        print("Available providers: gemini, chatgpt, claude")
    print("Example: gemini, chatgpt, claude")
    
    ai_preferences = []
    valid_providers = ["gemini", "chatgpt", "claude"]

    if use_local_models:
        valid_providers = valid_providers + list(LOCAL_MODELS)
    
    for i in range(3):
        while True:
            if i == 0:
                prompt = f"Enter 1st preference AI provider: "
            elif i == 1:
                prompt = f"Enter 2nd preference AI provider (or press Enter to skip): "
            else:
                prompt = f"Enter 3rd preference AI provider (or press Enter to skip): "
            
            preference = input(prompt).strip().lower()
            
            if preference == "" and i > 0:
                break  # Skip optional preferences
            elif preference in valid_providers and preference not in ai_preferences:
                ai_preferences.append(preference)
                break
            elif preference in ai_preferences:
                print(f"'{preference}' already selected. Choose a different provider.")
            elif preference not in valid_providers and preference != "":
                print(f"Invalid provider '{preference}'. Choose from: {', '.join(valid_providers)}")
            elif preference == "" and i == 0:
                print("First preference is required.")
    
    # Add AI preference to settings
    if ai_preferences:
        ai_preference_str = ", ".join(ai_preferences)
        settings_content.append(f"preference: {ai_preference_str}")
        print(f"AI preference set: {ai_preference_str}")
    else:
        settings_content.append("preference: gemini, chatgpt, claude")
    
    # Ask for wake word
    print("\n=== Wake Word Configuration ===")
    print("Choose a short wake word or phrase to activate KiloBuddy listening.")
    
    while True:
        wake_word = input("Enter your wake word (default: computer): ").strip().lower()
        if wake_word == "":
            wake_word = "computer"
            break
        elif len(wake_word.split()) <= 3 and len(wake_word) >= 2:
            break
        else:
            print("Wake word should be 1-3 words and at least 2 characters long.")
    
    settings_content.append(f"wake_word: {wake_word}")
    print(f"Wake word set: {wake_word}")
    
    # Ask for API timeout
    print("\n=== API Timeout Configuration ===")
    print("Set the timeout for AI API responses (in seconds).")
    print("Recommended: 15-30 seconds")
    print("Minimum: 5 seconds, Maximum: 120 seconds")
    
    while True:
        timeout_input = input("Enter API timeout in seconds (default: 15): ").strip()
        if timeout_input == "":
            api_timeout = "15"
            break
        try:
            timeout_value = int(timeout_input)
            if 5 <= timeout_value <= 120:
                api_timeout = str(timeout_value)
                break
            else:
                print("API timeout should be between 5 and 120 seconds.")
        except ValueError:
            print("Please enter a valid number.")
    
    settings_content.append(f"timeout: {api_timeout}")
    print(f"API timeout set: {api_timeout} seconds")
    
    # Add API keys to settings
    if gemini_key and gemini_key not in ["null", "", "none"]:
        settings_content.append(f"gemini_api_key: {gemini_key}")
        print("Gemini API key added to settings")
    else:
        settings_content.append("gemini_api_key: [empty]")
    
    if chatgpt_key and chatgpt_key not in ["null", "", "none"]:
        settings_content.append(f"chatgpt_api_key: {chatgpt_key}")
        print("ChatGPT API key added to settings")
    else:
        settings_content.append("chatgpt_api_key: [empty]")
    
    if claude_key and claude_key not in ["null", "", "none"]:
        settings_content.append(f"claude_api_key: {claude_key}")
        print("Claude API key added to settings")
    else:
        settings_content.append("claude_api_key: [empty]")
    
    # Write all settings to single file
    try:
        settings_file = os.path.join(install_dir, "settings")
        with open(settings_file, "w") as f:
            f.write("\n".join(settings_content))
        print(f"\nAll settings saved to: {settings_file}")
    except Exception as e:
        print(f"Failed to save settings: {e}")
        return
    # Write all settings to single file
    try:
        settings_file = os.path.join(install_dir, "settings")
        with open(settings_file, "w") as f:
            f.write("\n".join(settings_content))
        print(f"\nAll settings saved to: {settings_file}")
    except Exception as e:
        print(f"Failed to save settings: {e}")
        return
    
    # Ask for update preferences
    print("\n=== Update Notifications ===")
    print("KiloBuddy can notify you when updates are available.")
    print("Choose which types of updates you'd like to be notified about:")
    print("1. Stable releases only (Recommended)")
    print("2. All releases")
    
    while True:
        choice = input("\nEnter your choice (1 or 2): ").strip()
        if choice == "1":
            update_preference = "release"
            print("Will notify for stable releases only")
            break
        elif choice == "2":
            update_preference = "pre-release"
            print("Will notify for all releases including pre-releases")
            break
        else:
            print("Please enter 1 or 2")
    
    # Save update preference to separate file (this is still needed for version/update tracking)
    try:
        updates_file = os.path.join(install_dir, "updates")
        with open(updates_file, "w") as f:
            f.write(update_preference)
        print(f"Update preference saved: {update_preference}")
    except Exception as e:
        print(f"Failed to save update preference: {e}")
    
    try:
        # Set up installation directory
        print("\nSetting up installation directory...")
        install_dir = setup_install_directory()
        
        # Create virtual environment if it doesn't exist
        venv_path = os.path.join(install_dir, "kilobuddy_env")
        if not os.path.exists(venv_path):
            create_virtual_env(install_dir)
        
        install_packages(install_dir)

        # Download and install Ollama if selected
        if use_local_models:
            if do_install_ollama:
                if install_ollama():
                    print("Ollama installed successfully.")
                else:
                    print("Warning: Failed to install Ollama. Local models may not work.")

            running_ollama = False

            # Start Ollama if needed
            if any(model in LOCAL_MODELS for model in ai_preferences):
                print("Starting Ollama for local model install.")
                # Run Ollama
                ollama_executable = get_ollama_executable()
                ollama_thread = subprocess.Popen(
                    [ollama_executable, "serve"],
                    stdout = subprocess.PIPE,
                    stderr = subprocess.PIPE,
                    text = True
                )
                # Give time for output production
                time.sleep(5)
                # Read error outputs
                error_output = ollama_thread.stderr.readline()

                if "address already in use" in error_output.lower():
                    print("Ollama already running.")
                    ollama_thread = None
                else:
                    print("Ollama managed by installer, starting.")
                    running_ollama = True
                    # Give Ollama more time to start
                    time.sleep(10)

            # Download local models if necessary
            for model in ai_preferences:
                if model in LOCAL_MODELS:
                    if install_local_model(model):
                        print(f"Local model {model} installed successfully.")
                    else:
                        print(f"Warning: Failed to install local model {model}.")

            # Stop Ollama if started by installer
            if running_ollama and ollama_thread is not None:
                print("Stopping Ollama.")
                ollama_thread.terminate()
                ollama_thread.wait()
                ollama_thread = None
            if install_local_model(model):
                print(f"Local model {model} installed successfully.")
            else:
                print(f"Warning: Failed to install local model {model}.")
        
        # Download and install Vosk model
        if not install_vosk_model(install_dir):
            print("Warning: Failed to install Vosk model. Speech recognition may not work.")
        
        print(f"\nKiloBuddy installed successfully!")
        print(f"Installation location: {install_dir}")
        
        # Create system shortcuts
        try:
            create_system_shortcuts(install_dir)
        except Exception as e:
            print(f"Could not create shortcuts: {e}")
        
        launch_choice = input("Launch KiloBuddy now? (y/n): ").lower()
        if launch_choice in ['y', 'yes']:
            launch_app(install_dir)
    except subprocess.CalledProcessError as e:
        print(f"Error installing packages: {e}")
    except FileNotFoundError:
        print("Error: Virtual environment not found. Please run installer again.")
    input("Press Enter to exit...")

# Launch KiloBuddy from the installation folder
def launch_app(install_dir):
    venv_path = os.path.join(install_dir, "kilobuddy_env")
    python_path = os.path.join(venv_path, "bin", "python") if platform.system() != "Windows" else os.path.join(venv_path, "Scripts", "python.exe")
    kilobuddy_script = os.path.join(install_dir, "KiloBuddy.py")
    
    print(f"Launching KiloBuddy from: {install_dir}")
    subprocess.run([python_path, kilobuddy_script], cwd=install_dir)

# Create shortcuts for the app
def create_system_shortcuts(install_dir, venv_path=None):
    system = platform.system()
    
    if system == "Linux":
        create_linux_shortcuts(install_dir)
    elif system == "Windows":
        if venv_path is not None:
            create_windows_shortcuts(install_dir, venv_path)
    elif system == "Darwin":  # macOS
        create_macos_shortcuts(install_dir)

# Linux Shortcuts
def create_linux_shortcuts(install_dir):
    venv_path = os.path.join(install_dir, "kilobuddy_env")
    python_path = os.path.join(venv_path, "bin", "python")
    kilobuddy_script = os.path.join(install_dir, "KiloBuddy.py")
    icon_path = os.path.join(install_dir, "icon.png")
    
    # Create background launcher script
    launcher_script = os.path.join(install_dir, "launch_kilobuddy.sh")
    with open(launcher_script, 'w') as f:
        f.write(f"""#!/bin/bash
# Launch KiloBuddy without terminal window
cd "{install_dir}"
nohup "{python_path}" "{kilobuddy_script}" > /dev/null 2>&1 &
""")
    os.chmod(launcher_script, 0o755)
    
    # Create .desktop file content (background mode)
    desktop_content = f"""[Desktop Entry]
Version=1.5
Type=Application
Name=KiloBuddy
Comment=AI Voice Assistant (Background Mode)
Exec={launcher_script}
Icon={icon_path}
Path={install_dir}
Terminal=false
StartupNotify=false
Categories=Utility;AudioVideo;
Keywords=AI;Assistant;Voice;Gemini;
NoDisplay=false
"""
    
    # Create system menu entry
    applications_dir = os.path.expanduser('~/.local/share/applications')
    os.makedirs(applications_dir, exist_ok=True)
    
    desktop_file_path = os.path.join(applications_dir, 'kilobuddy.desktop')
    with open(desktop_file_path, 'w') as f:
        f.write(desktop_content)
    
    # Make it executable
    os.chmod(desktop_file_path, 0o755)
    print("Added KiloBuddy to system menu")
    
    # For GUI mode, create desktop shortcut by default
    # For terminal mode, ask the user
    if hasattr(create_linux_shortcuts, '_gui_mode') and create_linux_shortcuts._gui_mode:
        # GUI mode - create desktop shortcut automatically
        desktop_dir = os.path.expanduser('~/Desktop')
        if os.path.exists(desktop_dir):
            desktop_shortcut_path = os.path.join(desktop_dir, 'KiloBuddy.desktop')
            with open(desktop_shortcut_path, 'w') as f:
                f.write(desktop_content)
            os.chmod(desktop_shortcut_path, 0o755)
            print("Desktop shortcut created")
    else:
        # Terminal mode - ask user
        create_desktop = input("Create desktop shortcut? (y/n): ").lower().strip()
        if create_desktop in ['y', 'yes']:
            desktop_dir = os.path.expanduser('~/Desktop')
            if os.path.exists(desktop_dir):
                desktop_shortcut_path = os.path.join(desktop_dir, 'KiloBuddy.desktop')
                with open(desktop_shortcut_path, 'w') as f:
                    f.write(desktop_content)
                os.chmod(desktop_shortcut_path, 0o755)
                print("Desktop shortcut created")
                print("Desktop shortcut created")
            else:
                print("Desktop directory not found")

# Windows Shortcuts
def create_windows_shortcuts(install_dir, venv_path):
    target_path = os.path.join(venv_path, 'Scripts', 'pythonw.exe')
    arguments = f"\"{os.path.join(install_dir, 'KiloBuddy.py')}\""
    icon_path = os.path.join(install_dir, 'icon.ico')

    # Create start menu and desktop shortcut
    ps_script = f"""
    $WshShell = New-Object -ComObject WScript.Shell
    
    # Desktop Shortcut
    $DesktopPath = [Environment]::GetFolderPath('Desktop')
    $DesktopShortcutPath = Join-Path $DesktopPath 'KiloBuddy.lnk'
    $DesktopShortcut = $WshShell.CreateShortcut($DesktopShortcutPath)
    $DesktopShortcut.TargetPath = '{target_path}'
    $DesktopShortcut.Arguments = '{arguments}'
    $DesktopShortcut.WorkingDirectory = '{install_dir}'
    $DesktopShortcut.IconLocation = '{icon_path}'
    $DesktopShortcut.Save()
    
    # Start Menu Shortcut
    $StartMenuPath = [Environment]::GetFolderPath('Programs')
    $StartMenuDir = Join-Path $StartMenuPath 'KiloBuddy'
    
    # Create a dedicated folder in the Start Menu for KiloBuddy
    if (-not (Test-Path $StartMenuDir)) {{
        New-Item -ItemType Directory -Force -Path $StartMenuDir | Out-Null
    }}
    
    $StartMenuShortcutPath = Join-Path $StartMenuDir 'KiloBuddy.lnk'
    $StartMenuShortcut = $WshShell.CreateShortcut($StartMenuShortcutPath)
    $StartMenuShortcut.TargetPath = '{target_path}'
    $StartMenuShortcut.Arguments = '{arguments}'
    $StartMenuShortcut.WorkingDirectory = '{install_dir}'
    $StartMenuShortcut.IconLocation = '{icon_path}'
    $StartMenuShortcut.Save()
    """

    try:
        subprocess.check_call(["powershell", "-NoProfile", "-Command", ps_script])
        print("Shortcuts created successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to create shortcuts: {e}")

# MacOS Shortcuts
def create_macos_shortcuts(install_dir):
    venv_path = os.path.join(install_dir, "kilobuddy_env")
    python_path = os.path.join(venv_path, "bin", "python")
    kilobuddy_script = os.path.join(install_dir, "KiloBuddy.py")

    # Create icons
    png_path = os.path.join(install_dir, "icon.png")
    iconset_dir = os.path.join(install_dir, "temp_icon.iconset")
    os.makedirs(iconset_dir, exist_ok=True)

    try:
        sizes = [16, 32, 64, 128, 256, 512, 1024]
        for size in sizes:
            subprocess.run(["sips", "-z", str(size), str(size), png_path, "--out", os.path.join(iconset_dir, f"icon_{size}x{size}.png")], check = True, capture_output = True)

            if size < 1024:
                double_size = size * 2
                subprocess.run(["sips", "-z", str(double_size), str(double_size), png_path, "--out", os.path.join(iconset_dir, f"icon_{size}x{size}@2x.png")], check = True, capture_output = True)

        subprocess.run(["iconutil", "-c", "icns", iconset_dir, "-o", os.path.join(install_dir, "icon.icns")], check = True, capture_output = True)
        print("Icons created.")
    except Exception as e:
        print(f"Failed to create icons: {e}")
    finally:
        if os.path.exists(iconset_dir):
            shutil.rmtree(iconset_dir)
    
    # Create a background launcher
    launcher_script = os.path.join(install_dir, "launch_kilobuddy.sh")
    with open(launcher_script, 'w') as f:
        f.write(f"""#!/bin/bash
cd "{install_dir}"
nohup "{python_path}" "{kilobuddy_script}" > /dev/null 2>&1 &
""")
    os.chmod(launcher_script, 0o755)
    
    # Create an AppleScript app for GUI launch (no terminal)
    app_path = os.path.join(install_dir, "KiloBuddy.app")
    contents_dir = os.path.join(app_path, "Contents")
    macos_dir = os.path.join(contents_dir, "MacOS")
    resources_dir = os.path.join(contents_dir, "Resources")
    
    # Create app bundle structure
    os.makedirs(macos_dir, exist_ok=True)
    os.makedirs(resources_dir, exist_ok=True)
    
    # Create Info.plist
    info_plist = os.path.join(contents_dir, "Info.plist")
    with open(info_plist, 'w') as f:
        f.write("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>KiloBuddy</string>
    <key>CFBundleIdentifier</key>
    <string>com.kilobuddy.app</string>
    <key>CFBundleName</key>
    <string>KiloBuddy</string>
    <key>CFBundleVersion</key>
    <string>1.5</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleIconFile</key>
    <string>icon.icns</string>
</dict>
</plist>""")

    # Create the executable launcher
    app_launcher = os.path.join(macos_dir, "KiloBuddy")
    with open(app_launcher, 'w') as f:
        f.write(f"""#!/bin/bash
cd "{install_dir}"
exec "{python_path}" "{kilobuddy_script}"
""")
    os.chmod(app_launcher, 0o755)

    # Copy icons to resources
    icns_path = os.path.join(install_dir, "icon.icns")
    if os.path.exists(icns_path):
        shutil.copy2(icns_path, os.path.join(resources_dir, "icon.icns"))
    icon_src = os.path.join(install_dir, "icon.png")
    if os.path.exists(icon_src):
        icon_dst = os.path.join(resources_dir, "icon.png")
        shutil.copy2(icon_src, icon_dst)
    
    print("Created KiloBuddy.app")
    print(f"You can run KiloBuddy with: open '{app_path}'")

    # Add to applications
    apps_dir = os.path.expanduser('~/Applications')
    os.makedirs(apps_dir, exist_ok=True)
    dest_app_path = os.path.join(apps_dir, "KiloBuddy.app")

    if os.path.exists(dest_app_path):
        shutil.rmtree(dest_app_path)

    shutil.copytree(app_path, dest_app_path)
    print(f"KiloBuddy.app added to Applications.")

    # Add desktop shortcut
    desktop_dir = os.path.expanduser('~/Desktop')
    if os.path.exists(desktop_dir):
        desktop_alias = os.path.join(desktop_dir, 'KiloBuddy.app')

        # Remove existing alias or symlink
        if os.path.lexists(desktop_alias):
            if os.path.islink(desktop_alias) or os.path.isfile(desktop_alias):
                os.remove(desktop_alias)
            else:
                shutil.rmtree(desktop_alias)

        script = f'''
        tell application "Finder"
            set targetApp to POSIX file "{dest_app_path}" as alias
            set desktopFolder to POSIX file "{desktop_dir}" as alias
            make new alias file at desktopFolder to targetApp with properties {{name:"KiloBuddy.app"}}
        end tell
        '''

        try:
            subprocess.run(['osascript', '-e', script], check = True)
            print("Desktop alias created successfully.")
        except Exception as e:
            print(f"Failed to create desktop alias: {e}")
            print("Creating symlink...")
            try:
                os.symlink(dest_app_path, desktop_alias)
                print("Symlink created successfully.")
            except Exception as e:
                print(f"Failed to create symlink: {e}")
                print("Desktop shortcut creation failed.")

def run_gui_installer():
    import tkinter as tk
    from tkinter import messagebox
    from tkinter import ttk
    import threading

    class ScrollableFrame(tk.Frame):
        def __init__(self, container, *args, **kwargs):
            super().__init__(container, *args, **kwargs)
            canvas = tk.Canvas(self, bg="#190c3a", highlightthickness=0)
            scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview, width=20)
            self.scrollable_frame = tk.Frame(canvas, bg="#190c3a")

            self.scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )

            canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=canvas.winfo_width())
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            # Windows and macOS
            canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
            # Linux (X11)
            canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
            canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

            def _on_canvas_resize(event):
                canvas.itemconfig(self.window_item, width=event.width)

            self.window_item = canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
            canvas.bind("<Configure>", _on_canvas_resize)
    try:
        from tkinter import font as tkFont
        base_dir = os.path.dirname(os.path.abspath(__file__))
        StackSans_EL = tkFont.Font(file=os.path.join(base_dir, "StackSans-Text-ExtraLight.ttf"), size=9)
        StackSans_L = tkFont.Font(file=os.path.join(base_dir, "StackSans-Text-Light.ttf"), size=12)
        StackSans_M = tkFont.Font(file=os.path.join(base_dir, "StackSans-Text-Medium.ttf"), size=22)
    except:
        StackSans_EL = ("Arial", 10)
        StackSans_L = ("Arial", 12)
        StackSans_M = ("Arial", 22)

    # Get installation directory and create it
    install_dir = get_install_directory()
    
    # Create the installation directory first
    if not os.path.exists(install_dir):
        print(f"Creating installation directory: {install_dir}")
        os.makedirs(install_dir, exist_ok=True)

    def save_api_keys():
        # Collect all settings
        settings_content = []
        
        # Save AI preference
        ai_preferences = []
        if ai_pref1_var.get() != "None":
            ai_preferences.append(ai_pref1_var.get().lower())
        if ai_pref2_var.get() != "None" and ai_pref2_var.get().lower() not in ai_preferences:
            ai_preferences.append(ai_pref2_var.get().lower())
        if ai_pref3_var.get() != "None" and ai_pref3_var.get().lower() not in ai_preferences:
            ai_preferences.append(ai_pref3_var.get().lower())
        
        if ai_preferences:
            ai_preference_str = ", ".join(ai_preferences)
            settings_content.append(f"preference: {ai_preference_str}")
        else:
            settings_content.append("preference: gemini, chatgpt, claude")
        
        # Save wake word
        wake_word = wake_word_entry.get().strip().lower()
        if wake_word == "":
            wake_word = "computer"
        settings_content.append(f"wake_word: {wake_word}")
        
        # Save API timeout
        timeout_input = timeout_entry.get().strip()
        if timeout_input == "":
            api_timeout = "15"
        else:
            try:
                timeout_value = int(timeout_input)
                if 5 <= timeout_value <= 120:
                    api_timeout = str(timeout_value)
                else:
                    messagebox.showerror("Error", "API timeout must be between 5 and 120 seconds.")
                    return False
            except ValueError:
                messagebox.showerror("Error", "API timeout must be a valid number.")
                return False
        settings_content.append(f"timeout: {api_timeout}")
        
        # Save Manage Ollama
        manage_ollama = manage_ollama_var.get()
        settings_content.append(f"manage_ollama: {str(manage_ollama).lower()}")

        # Save API keys
        gemini_key = gemini_entry.get().strip()
        if gemini_key and gemini_key not in ["null", "", "none"]:
            settings_content.append(f"gemini_api_key: {gemini_key}")
        else:
            settings_content.append("gemini_api_key: [empty]")
        
        chatgpt_key = chatgpt_entry.get().strip()
        if chatgpt_key and chatgpt_key not in ["null", "", "none"]:
            settings_content.append(f"chatgpt_api_key: {chatgpt_key}")
        else:
            settings_content.append("chatgpt_api_key: [empty]")
        
        claude_key = claude_entry.get().strip()
        if claude_key and claude_key not in ["null", "", "none"]:
            settings_content.append(f"claude_api_key: {claude_key}")
        else:
            settings_content.append("claude_api_key: [empty]")
        
        # Write all settings to single file
        try:
            settings_file = os.path.join(install_dir, "settings")
            with open(settings_file, "w") as f:
                f.write("\n".join(settings_content))
            print("Settings saved to single settings file")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {e}")
            return False
        
        # Check if at least one key was provided
        keys_provided = [gemini_key, chatgpt_key, claude_key]
        if not any(key and key not in ["null", "", "none"] for key in keys_provided):
            response = messagebox.askyesno("Warning", 
                "No API keys provided. KiloBuddy will not function properly without at least one AI provider. API keys will need to be manually saved.\n\nContinue installation anyway?")
            if not response:
                return False
        
        return True

    def start_install():
        # Save API keys first
        if not save_api_keys():
            return
        
        # Ask for update preferences
        try:
            ask_update_preferences(install_dir)
        except Exception as e:
            print(f"Failed to get update preferences: {e}")
            # Continue with installation even if preference dialog fails
            
        def install_thread():
            try:
                # Reset progress bar
                progress['value'] = 0
                install_button.config(state='disabled', text='Installing...')
                
                # Set up directory
                setup_install_directory()
                progress['value'] = 5
                root.update_idletasks()
                
                # Create virtual environment if it doesn't exist
                venv_path = os.path.join(install_dir, "kilobuddy_env")
                progress['value'] = 10
                root.update_idletasks()
                create_virtual_env(install_dir)
                
                # Use the virtual environment python
                python_path = os.path.join(venv_path, "bin", "python") if platform.system() != "Windows" else os.path.join(venv_path, "Scripts", "python.exe")
                
                total_packages = len(REQUIRED_PACKAGES)
                base_progress = 20  # 20% for setup
                for i, package in enumerate(REQUIRED_PACKAGES):
                    print(f"Installing {package}...")
                    try:
                        # subprocess.check_call([python_path, "-m", "pip", "install", package])
                        result = subprocess.run([python_path, "-m", "pip", "install", "--prefer-binary", package], capture_output = True, text = True, check = True)
                    except subprocess.CalledProcessError as e:
                        error_message = (e.stderr or "") + "\n" + (e.stdout or "") + "\n" + str(e)
                        log_path = os.path.expanduser("~/Desktop/error.log")
                        with open(log_path, "w") as f:
                            f.write(python_path + "\n" + error_message)
                        if any(keyword in error_message.lower() for keyword in ["openssl", "openssl-sys", "openssl.pc"]) and platform.system() == "Darwin":
                            print("OpenSSL is required for this package. Attempting to install...")
                            try:
                                # Try to find the OpenSSL prefix
                                try:
                                    print("Trying to install OpenSSL via Homebrew...")
                                    try:
                                        subprocess.check_call(["brew", "install", "openssl@3"])
                                        brew_prefix = subprocess.check_output(["brew", "--prefix", "openssl"], text = True).strip()
                                    except Exception as e:
                                        # Give up
                                        print(f"Failed to install OpenSSL via Homebrew: {e}")
                                        raise e
                                    brew_prefix = subprocess.check_output(["brew", "--prefix", "openssl"], text = True).strip()
                                except Exception as e:
                                    print(f"Failed to get OpenSSL prefix from Homebrew: {e}")
                                    raise e

                                print(f"Found OpenSSL at {brew_prefix}")

                                os.environ["LDFLAGS"] = f"-L{brew_prefix}/lib"
                                os.environ["CPPFLAGS"] = f"-I{brew_prefix}/include"
                                os.environ["PKG_CONFIG_PATH"] = f"{brew_prefix}/lib/pkgconfig"

                                print("OpenSSL environment variables set. Retrying installation...")
                                try:
                                    subprocess.run([python_path, "-m", "pip", "install", "--prefer-binary", package], check = True)
                                except Exception as e:
                                    print(f"Failed to install despite OpenSSL config: {e}")
                                    raise e
                            except Exception as e:
                                print(f"Failed to configure OpenSSL: {e}")
                                raise e
                        else:
                            if package == "PyQt5":
                                print("Skipping PyQt5 installation.")
                                continue
                            print(f"Failed to install {package}: {e}")
                            raise e
                    # Update progress bar (remaining 80% for packages)
                    new_val = base_progress + ((i + 1) / total_packages) * 40
                    root.after(0, lambda v=new_val: [progress.config(value=v), root.update_idletasks()])
                
                print("KiloBuddy installed successfully.")

                # Download and install Ollama if selected
                if use_local_models_var.get():
                    if install_ollama_var.get():
                        print("Installing Ollama...")
                        if not install_ollama():
                            print("Warning: Failed to install Ollama. Local models may not work.")
                        else:
                            progress['value'] = 70
                            root.update_idletasks()
                    
                    # Download local models if necessary
                    models_to_install = {
                        ai_pref1_var.get().lower(),
                        ai_pref2_var.get().lower(),
                        ai_pref3_var.get().lower()
                    }

                    running_ollama = False
                    ollama_thread = None

                    # Start Ollama if needed
                    if any(model in LOCAL_MODELS for model in models_to_install):
                        print("Starting Ollama for local model install.")
                        # Run Ollama
                        ollama_executable = get_ollama_executable()
                        ollama_thread = subprocess.Popen(
                            [ollama_executable, "serve"],
                            stdout = subprocess.PIPE,
                            stderr = subprocess.PIPE,
                            text = True
                        )
                        # Give time for output production
                        time.sleep(5)
                        # Read error outputs
                        error_output = ollama_thread.stderr.readline()

                        if "address already in use" in error_output.lower():
                            print("Ollama already running.")
                            ollama_thread = None
                        else:
                            print("Ollama managed by installer, starting.")
                            running_ollama = True
                            # Give Ollama more time to start
                            time.sleep(10)

                    # Install local models
                    for model in models_to_install:
                        if model in LOCAL_MODELS:
                            install_local_model(model)
                        progress['value'] = progress['value'] + 5
                        root.update_idletasks()

                    # Stop Ollama if started by installer
                    if running_ollama and ollama_thread is not None:
                        print("Stopping Ollama.")
                        ollama_thread.terminate()
                        ollama_thread.wait()
                        ollama_thread = None

                # Download and install Vosk model
                progress['value'] = 85
                root.update_idletasks()
                if not install_vosk_model(install_dir):
                    print("Warning: Failed to install Vosk model. Speech recognition may not work.")
                
                progress['value'] = 100
                
                # Install system specific packages required for installation
                if platform.system() == "Windows":
                    for package in WINDOWS_PACKAGES:
                        print(f"Installing Windows-specific package {package}...")
                        subprocess.check_call([python_path, "-m", "pip", "install", package])

                # Create system shortcuts
                try:
                    # Mark as GUI mode for shortcut creation
                    create_linux_shortcuts._gui_mode = True
                    create_system_shortcuts(install_dir, venv_path)
                except Exception as e:
                    print(f"Could not create shortcuts: {e}")
                
                install_button.config(state='normal', text="Launch KiloBuddy", command=lambda: launch_app(install_dir))
                messagebox.showinfo("Success", f"KiloBuddy installed successfully!\n\nLocation: {install_dir}\n\nThe original download folder can now be deleted.")
            except subprocess.CalledProcessError as e:
                install_button.config(state='normal', text="Install")
                messagebox.showerror("Error", f"Error installing packages: {e}")
            except FileNotFoundError as e:
                install_button.config(state='normal', text="Install")
                messagebox.showerror("Error", f"Virtual environment error: {e}")
        
        # Run installation in a separate thread so GUI doesn't freeze
        threading.Thread(target=install_thread, daemon=True).start()

    def update_visibility():
        # Hide local values if local models are disabled
        ai_options = ["Gemini", "ChatGPT", "Claude"]

        if not use_local_models_var.get():
            install_ollama_checkbox.pack_forget()
            manage_ollama_checkbox.pack_forget()
            ollama_help.pack_forget()

            install_ollama_var.set(False)
            manage_ollama_var.set(False)

            ai_pref1_dropdown["values"] = ai_options
            ai_pref2_dropdown["values"] = ["None"] + ai_options
            ai_pref3_dropdown["values"] = ["None"] + ai_options

            return
        
        install_ollama_checkbox.pack(pady=(0, 10))
        ollama_help.pack(pady=(0, 10))
        manage_ollama_checkbox.pack(pady=(0, 10))
    
        ai_options = LOCAL_MODELS + ai_options

        ai_pref1_dropdown["values"] = ai_options
        ai_pref2_dropdown["values"] = ["None"] + ai_options
        ai_pref3_dropdown["values"] = ["None"] + ai_options

    root = tk.Tk()
    root.title("KiloBuddy Installer")
    root.geometry("900x950")
    root.configure(bg="#190c3a")

    scroll_frame = ScrollableFrame(root)
    scroll_frame.pack(fill="both", expand=True)
    
    # Set installer window icon if icon.png exists
    if os.path.exists("icon.png"):
        try:
            root.iconphoto(False, tk.PhotoImage(file="icon.png"))
        except Exception:
            pass  # If icon fails to load, continue without it

    title = tk.Label(scroll_frame.scrollable_frame, text="Install KiloBuddy", font=StackSans_M, fg="white", bg="#190c3a")
    title.pack(pady=20)

    # Show installation directory
    install_info = tk.Label(scroll_frame.scrollable_frame, text=f"Installing to: {install_dir}", 
                           font=StackSans_EL, fg="#cccccc", bg="#190c3a")
    install_info.pack(pady=5)

    # Gemini API Key
    gemini_label = tk.Label(scroll_frame.scrollable_frame, text="Gemini API Key (Google):", font=StackSans_L, fg="white", bg="#190c3a")
    gemini_label.pack(pady=(10, 2))

    gemini_entry = tk.Entry(scroll_frame.scrollable_frame, width=60, font=StackSans_L, show="~")
    gemini_entry.pack(pady=2, padx=30, fill="x", expand=True)

    gemini_help = tk.Label(scroll_frame.scrollable_frame, text="Get your API key from: https://aistudio.google.com/api-keys", 
                          font=StackSans_EL, fg="#cccccc", bg="#190c3a")
    gemini_help.pack(pady=(0, 5))

    # ChatGPT API Key
    chatgpt_label = tk.Label(scroll_frame.scrollable_frame, text="ChatGPT API Key (OpenAI):", font=StackSans_L, fg="white", bg="#190c3a")
    chatgpt_label.pack(pady=(10, 2))

    chatgpt_entry = tk.Entry(scroll_frame.scrollable_frame, width=60, font=StackSans_L, show="~")
    chatgpt_entry.pack(pady=2, padx=30, fill="x", expand=True)

    chatgpt_help = tk.Label(scroll_frame.scrollable_frame, text="Get your API key from: https://platform.openai.com/api-keys", 
                           font=StackSans_EL, fg="#cccccc", bg="#190c3a")
    chatgpt_help.pack(pady=(0, 5))

    # Claude API Key
    claude_label = tk.Label(scroll_frame.scrollable_frame, text="Claude API Key (Anthropic):", font=StackSans_L, fg="white", bg="#190c3a")
    claude_label.pack(pady=(10, 2))

    claude_entry = tk.Entry(scroll_frame.scrollable_frame, width=60, font=StackSans_L, show="~")
    claude_entry.pack(pady=2, padx=30, fill="x", expand=True)

    claude_help = tk.Label(scroll_frame.scrollable_frame, text="Get your API key from: https://console.anthropic.com/", 
                          font=StackSans_EL, fg="#cccccc", bg="#190c3a")
    claude_help.pack(pady=(0, 10))

    install_ollama_var = tk.BooleanVar(value=False)
    use_local_models_var = tk.BooleanVar(value=False)
    manage_ollama_var = tk.BooleanVar(value=False)

    ollama_label = tk.Label(scroll_frame.scrollable_frame, text="Local Model Management:", font=StackSans_L, fg="white", bg="#190c3a")
    ollama_label.pack(pady=(10, 2))

    local_model_frame = tk.Frame(scroll_frame.scrollable_frame, bg="#190c3a")
    local_model_frame.pack(pady=(10, 10))

    if platform.system() == "Darwin" and platform.mac_ver()[0] < "14.0":
        print("MacOS Version: " + platform.mac_ver()[0])
        local_model_help = tk.Label(local_model_frame, text = "Ollama does not work on Mac versions below 14.0.\nYou are using " + platform.mac_ver()[0],
                                font=StackSans_EL, fg="#cccccc", bg="#190c3a")
        local_model_help.pack(pady=(0, 10))
    else:
        use_local_models_checkbox = tk.Checkbutton(
            local_model_frame,
            text = "Use Local AI Models",
            variable = use_local_models_var,
            font=StackSans_L,
            fg="white",
            bg="#190c3a",
            selectcolor="#2e2e2e",
            activebackground="#1e1e1e",
            activeforeground="white",
            command=lambda: update_visibility()
        )
        use_local_models_checkbox.pack(pady=(0, 10))

        install_ollama_checkbox = tk.Checkbutton(
            local_model_frame,
            text = "Install Ollama (runs local AI models)",
            variable=install_ollama_var,
            font=StackSans_L,
            fg="white",
            bg="#190c3a",
            selectcolor="#2e2e2e",
            activebackground="#1e1e1e",
            activeforeground="white",
        )

        ollama_help = tk.Label(local_model_frame, text="If you have already installed Ollama, leave this unchecked.", 
                            font=StackSans_EL, fg="#cccccc", bg="#190c3a")

        manage_ollama_checkbox = tk.Checkbutton(
            local_model_frame,
            text = "Manage Ollama",
            variable = manage_ollama_var,
            font=StackSans_L,
            fg="white",
            bg="#190c3a",
            selectcolor="#2e2e2e",
            activebackground="#1e1e1e",
            activeforeground="white",
        )

    # AI Preference section
    ai_pref_section_label = tk.Label(scroll_frame.scrollable_frame, text="AI Provider Preference", 
                                    font=StackSans_L, fg="white", bg="#190c3a")
    ai_pref_section_label.pack(pady=(20, 10))

    ai_pref_desc = tk.Label(scroll_frame.scrollable_frame, text="Choose up to 3 AI providers in order of preference:", 
                           font=StackSans_EL, fg="#cccccc", bg="#190c3a")
    ai_pref_desc.pack(pady=(0, 10))

    # AI preference dropdowns frame
    ai_pref_frame = tk.Frame(scroll_frame.scrollable_frame, bg="#190c3a")
    ai_pref_frame.pack(pady=5)

    # 1st preference
    tk.Label(ai_pref_frame, text="1st:", font=StackSans_L, fg="white", bg="#190c3a").grid(row=0, column=0, padx=(0, 5), sticky="e")
    ai_pref1_var = tk.StringVar(value="Gemini")
    ai_pref1_dropdown = ttk.Combobox(ai_pref_frame, textvariable=ai_pref1_var, values=["Gemini", "ChatGPT", "Claude"], 
                                    width=12, state="readonly")
    ai_pref1_dropdown.grid(row=0, column=1, padx=5)

    # 2nd preference
    tk.Label(ai_pref_frame, text="2nd:", font=StackSans_L, fg="white", bg="#190c3a").grid(row=0, column=2, padx=(15, 5), sticky="e")
    ai_pref2_var = tk.StringVar(value="ChatGPT")
    ai_pref2_dropdown = ttk.Combobox(ai_pref_frame, textvariable=ai_pref2_var, values=["None", "Gemini", "ChatGPT", "Claude"], 
                                    width=12, state="readonly")
    ai_pref2_dropdown.grid(row=0, column=3, padx=5)

    # 3rd preference
    tk.Label(ai_pref_frame, text="3rd:", font=StackSans_L, fg="white", bg="#190c3a").grid(row=0, column=4, padx=(15, 5), sticky="e")
    ai_pref3_var = tk.StringVar(value="Claude")
    ai_pref3_dropdown = ttk.Combobox(ai_pref_frame, textvariable=ai_pref3_var, values=["None", "Gemini", "ChatGPT", "Claude"], 
                                    width=12, state="readonly")
    ai_pref3_dropdown.grid(row=0, column=5, padx=5)

    # Wake Word and API Timeout section
    config_section_label = tk.Label(scroll_frame.scrollable_frame, text="Configuration Settings", 
                                   font=StackSans_L, fg="white", bg="#190c3a")
    config_section_label.pack(pady=(20, 10))

    # Frame for wake word and API timeout side by side
    config_frame = tk.Frame(scroll_frame.scrollable_frame, bg="#190c3a")
    config_frame.pack(pady=5)

    # Wake Word (left side)
    wake_word_frame = tk.Frame(config_frame, bg="#190c3a")
    wake_word_frame.pack(side="left", padx=(0, 30))

    wake_word_label = tk.Label(wake_word_frame, text="Wake Word:", font=StackSans_L, fg="white", bg="#190c3a")
    wake_word_label.pack(pady=(0, 5))

    wake_word_entry = tk.Entry(wake_word_frame, width=25, font=StackSans_L)
    wake_word_entry.pack(pady=2)
    wake_word_entry.insert(0, "computer")  # Default value

    wake_word_help = tk.Label(wake_word_frame, text="Examples: computer, assistant", 
                             font=StackSans_EL, fg="#cccccc", bg="#190c3a")
    wake_word_help.pack(pady=(2, 0))

    # API Timeout (right side)
    timeout_frame = tk.Frame(config_frame, bg="#190c3a")
    timeout_frame.pack(side="left")

    timeout_label = tk.Label(timeout_frame, text="API Timeout (seconds):", font=StackSans_L, fg="white", bg="#190c3a")
    timeout_label.pack(pady=(0, 5))

    timeout_entry = tk.Entry(timeout_frame, width=15, font=StackSans_L)
    timeout_entry.pack(pady=2)
    timeout_entry.insert(0, "15")  # Default value

    timeout_help = tk.Label(timeout_frame, text="Range: 5-120 seconds", 
                           font=StackSans_EL, fg="#cccccc", bg="#190c3a")
    timeout_help.pack(pady=(2, 0))

    progress = ttk.Progressbar(scroll_frame.scrollable_frame, orient="horizontal", length=750, mode="determinate")
    progress.pack(pady=15)

    note = tk.Label(scroll_frame.scrollable_frame, text="Just click the button (with internet)", font=StackSans_L, fg="white", bg="#190c3a")
    note.pack(pady=10)

    install_button = tk.Button(scroll_frame.scrollable_frame, text="Install", command=start_install, width=35, height=2)
    install_button.pack(pady=15)

    root.mainloop()

if __name__ == "__main__":
    try:
        import tkinter
        run_gui_installer()
    except ImportError:
        run_terminal_installer()