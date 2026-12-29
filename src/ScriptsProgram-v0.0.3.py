import subprocess
import sys
import os
import platform
import distro

def clear_screen(persistent_message=None):
    try:
        if platform.system() == "Windows":
            os.system('cls')
        else:
            os.system('clear')
        if persistent_message:
            print(persistent_message)
    except Exception as e:
        print(f"Failed to clear screen: {e}")

def get_os_specific_scripts_dir():
    install_dir = os.path.dirname(os.path.realpath(sys.executable))
    os_type = platform.system()
    directory = None
    
    if os_type == "Windows":
        directory = os.path.join(install_dir, "scripts", "windows")
    elif os_type == "Linux":
        dist_info = distro.linux_distribution(full_distribution_name=False)
        dist_id, dist_name, dist_like = dist_info[0], dist_info[1].lower(), dist_info[2].split()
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
    try:
        choice = input("Choose script flavor (1 for RHEL/Fedora, 2 for Debian): ").strip()
    except RuntimeError as e:
        print(f"Runtime error occurred during input: {e}")
        sys.exit(1)
    
    if choice == '1':
        return os.path.join(install_dir, "scripts", "linux-fedora")
    elif choice == '2':
        return os.path.join(install_dir, "scripts", "linux-debian")
    else:
        print("Invalid input. Exiting.")
        sys.exit(1)

directory = get_os_specific_scripts_dir()

def get_single_key_input():
    os_type = platform.system()
    if os_type == 'Windows':
        import msvcrt
        key = msvcrt.getch()
        return key.decode() if isinstance(key, bytes) else key
    else:
        import sys, tty, termios
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            key = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return key

def main_menu():
    options = {"1": "Troubleshooting", "2": "Configuration", "3": "Manual Command", "4": "Help", "5": "Exit"}
    while True:
        clear_screen()
        print("If scripts are failing, re-open them as Administrator or Root (sudo).")
        print("\nAvailable options:")
        for key, val in options.items():
            print(f"{key}. {val}")
        
        try:
            print("Select an option: ", end="", flush=True)
            choice = get_single_key_input().strip().lower()
            print(choice)  # To show the user the selected option
        except RuntimeError as e:
            print(f"Runtime error occurred during input: {e}")
            sys.exit(1)
        
        if choice in ["1", "troubleshooting"]:
            menu("Troubleshooting", "troubleshoot")
        elif choice in ["2", "configuration"]:
            menu("Configuration", "config")
        elif choice in ["3", "manual command"]:
            manual_command_menu()
        elif choice in ["4", "help"]:
            print("Enter the number or name of the option you desire. \nIf there you find issues such as choices \nnot working as desired please let \nme know. So I can look into it. :)")
            try:
                input("\nPress Enter to continue...")
            except RuntimeError as e:
                print(f"Runtime error occurred during input: {e}")
                sys.exit(1)
        elif choice in ["5", "exit"]:
            print("Exiting. Thank you for using this script.")
            break
        else:
            print("Invalid option. Please try again.")
            try:
                input("\nPress Enter to continue...")
            except RuntimeError as e:
                print(f"Runtime error occurred during input: {e}")
                sys.exit(1)

def menu(title, subfolder):
    while True:
        clear_screen()
        print(f"\n{title} Menu")
        scripts_folder_path = os.path.join(directory, subfolder)
        if not os.path.exists(scripts_folder_path):
            print("No scripts folder found. Please check the directory.")
            try:
                input("\nPress Enter to continue...")
            except RuntimeError as e:
                print(f"Runtime error occurred during input: {e}")
                sys.exit(1)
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
        try:
            choice = input("Select a script or type 'back' to return to the main menu \nor, 'exit' to close the application: ").strip().lower()
        except RuntimeError as e:
            print(f"Runtime error occurred during input: {e}")
            sys.exit(1)
        
        if choice in scripts:
            execute_script(scripts[choice])
        elif choice == 'back':
            break  # Immediately return to the main menu without requiring an additional Enter press
        elif choice in ['exit', 'close']:
            sys.exit()
        else:
            print("Invalid option. Please try again.")
            try:
                input("\nPress Enter to continue...")
            except RuntimeError as e:
                print(f"Runtime error occurred during input: {e}")
                sys.exit(1)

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
    try:
        input("\nPress Enter to continue...")
    except RuntimeError as e:
        print(f"Runtime error occurred during input: {e}")
        sys.exit(1)

def manual_command_menu():
    os_type = platform.system()
    if os_type == "Windows":
        cmd_prompt = "CMD"
        powershell_prompt = "PowerShell"
        active_prompt = cmd_prompt  # Default to CMD prompt
    elif os_type in ["Linux", "Darwin"]:
        active_prompt = "Shell"
    else:
        active_prompt = ">>>"

    persistent_message = (f"Entering {active_prompt} mode. Type 'back' to return to the main menu.\n"
                          f"You can switch between CMD and PowerShell by typing 'powershell' or 'cmd'.")

    clear_screen(persistent_message=persistent_message)

    while True:
        try:
            command = input(f"{active_prompt} > ").strip()
        except RuntimeError as e:
            print(f"Runtime error occurred during input: {e}")
            sys.exit(1)

        if command.lower() == 'back':
            break
        elif command.lower() == 'exit':
            sys.exit()
        elif command.lower() == 'cls' or command.lower() == 'clear':
            clear_screen(persistent_message=persistent_message)
        elif os_type == "Windows" and command.lower() == "powershell":
            active_prompt = powershell_prompt
            persistent_message = (f"Entering {active_prompt} mode. Type 'back' to return to the main menu.\n"
                                  f"You can switch between CMD and PowerShell by typing 'powershell' or 'cmd'.")
            clear_screen(persistent_message=persistent_message)
        elif os_type == "Windows" and command.lower() == "cmd":
            active_prompt = cmd_prompt
            persistent_message = (f"Entering {active_prompt} mode. Type 'back' to return to the main menu.\n"
                                  f"You can switch between CMD and PowerShell by typing 'powershell' or 'cmd'.")
            clear_screen(persistent_message=persistent_message)
        else:
            execute_manual_command(command, os_type, shell="cmd" if active_prompt == cmd_prompt else "powershell")
        print()  # Add an extra line break after command execution to improve readability

def execute_manual_command(command, os_type, shell):
    try:
        if os_type == "Windows":
            if shell == "powershell":
                subprocess.run(["powershell", "-Command", command], check=True)
            else:
                subprocess.run(["cmd", "/C", command], check=True)
        else:  # For Linux and macOS
            subprocess.run(command, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"An error occurred while executing the command: {e}")

if __name__ == "__main__":
    main_menu()
