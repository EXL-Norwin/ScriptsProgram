import subprocess
import sys
import os
import platform
import distro

def clear_screen():
    if platform.system() == "Windows":
        os.system('cls')
    else:
        os.system('clear')

def get_os_specific_scripts_dir():
    install_dir = os.path.dirname(os.path.realpath(sys.executable))
    os_type = platform.system()
    directory = None
    
    if os_type == "Windows":
        directory = os.path.join(install_dir, "scripts", "windows")
    elif os_type == "Linux":
        dist_info = distro.linux_distribution(full_distribution_name=False)
        dist_id, dist_name, dist_like = dist_info[0], dist_info[1].lower(), dist_info[2].split()
        # Mapping distros to their specific script directories
        fedora_rhel_variants = ["fedora", "centos", "rocky", "almalinux", "clearos", "rhel"]
        debian_variants = ["ubuntu", "mint", "debian", "kali", "raspbian", "deepin",
                           "steamos", "mx", "parrot", "tails", "devuan", "pop!_os"]
        
        if any(x in dist_like or x == dist_id for x in fedora_rhel_variants):
            print(f"Detected Fedora/RHEL-based distribution: {dist_name}")
            directory = os.path.join(install_dir, "scripts", "linux-fedora")
        elif any(x in dist_name for x in debian_variants):
            print(f"Detected Debian-based distribution: {dist_name}")
            directory = os.path.join(install_dir, "scripts", "linux-debian")
        else:
            print(f"Unsupported Linux distribution: {dist_name}")
            directory = choose_fallback_script_dir(install_dir)
    elif os_type == "Darwin":
        directory = os.path.join(install_dir, "scripts", "macos")
    else:
        print(f"Unsupported operating system: {os_type}")
        sys.exit(1)
    
    return directory

def choose_fallback_script_dir(install_dir):
    print("This Linux distribution is not directly supported.")
    choice = input("Choose script flavor (1 for RHEL/Fedora, 2 for Debian): ").strip()
    if choice == '1':
        return os.path.join(install_dir, "scripts", "linux-fedora")
    elif choice == '2':
        return os.path.join(install_dir, "scripts", "linux-debian")
    else:
        print("Invalid input. Exiting.")
        sys.exit(1)

directory = get_os_specific_scripts_dir()

def main_menu():
    options = {"1": "Troubleshooting", "2": "Configuration", "3": "Help", "4": "Exit"}
    while True:
        clear_screen()
        print("If scripts are failing, re-open them as Administrator or Root (sudo).")
        print("\nAvailable options:")
        for key, val in options.items():
            print(f"{key}. {val}")
        
        choice = input("Select an option: ").strip().lower()
        if choice in ["1", "troubleshooting"]:
            menu("Troubleshooting", "troubleshoot")
        elif choice in ["2", "configuration"]:
            menu("Configuration", "config")
        elif choice in ["3", "help"]:
            print("Enter the number or name of the option you desire. \nIf there you find issues such as choices \nnot working as desired please let \nme know. So I can look into it. :)")
            input("\nPress Enter to continue...")
        elif choice in ["4", "exit"]:
            print("Exiting. Thank you for using this script.")
            break
        else:
            print("Invalid option. Please try again.")
            input("\nPress Enter to continue...")

def menu(title, subfolder):
    while True:
        clear_screen()
        print(f"\n{title} Menu")
        scripts_folder_path = os.path.join(directory, subfolder)
        if not os.path.exists(scripts_folder_path):
            print("No scripts folder found. Please check the directory.")
            input("\nPress Enter to continue...")
            return
        
        extensions = {
            '.py': ['python'],
            '.sh': ['bash'],
            '.js': ['node'],
            '.php': ['php'],
            '.ps1': ['powershell', '-ExecutionPolicy', 'Bypass', '-File'],
            '.cmd': ['cmd', '/C'],
            '.bat': ['cmd', '/C']
        }
        scripts = {str(i + 1): os.path.join(scripts_folder_path, file) 
                   for i, file in enumerate(os.listdir(scripts_folder_path)) 
                   if os.path.splitext(file)[1] in extensions}
        
        print("Available scripts:")
        for key, script_path in scripts.items():
            print(f"{key}. {os.path.basename(script_path)}")  # Display filename
        choice = input("Select a script or type 'back' to return to the main menu \nor, 'exit' to close the application: ").strip().lower()
        if choice in scripts:
            execute_script(scripts[choice])
        elif choice == 'back':
            input("\nPress Enter to continue...")
            break
        elif choice in ['exit', 'close']:
            sys.exit()
        else:
            print("Invalid option. Please try again.")
            input("\nPress Enter to continue...")

def execute_script(script_path):
    print(f"Executing {script_path}...")
    extension = os.path.splitext(script_path)[1]
    commands = {
        '.py': ['python'],
        '.sh': ['bash'],
        '.js': ['node'],
        '.php': ['php'],
        '.ps1': ['powershell', '-ExecutionPolicy', 'Bypass', '-File'],
        '.cmd': ['cmd', '/C'],
        '.bat': ['cmd', '/C']
    }
    if extension in commands:
        try:
            subprocess.run(commands[extension] + [script_path], check=True)
        except subprocess.CalledProcessError as e:
            print(f"An error occurred while executing the script: {e}")
    else:
        print(f"Unsupported script type: {extension}")
    input("\nPress Enter to continue...")

if __name__ == "__main__":
    main_menu()