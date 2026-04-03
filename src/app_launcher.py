"""
Application Launcher Module - Launches apps and controls system settings
"""
import subprocess
import os
from logger import setup_logger
from config import APPS, SYSTEM_COMMANDS

logger = setup_logger(__name__)


class AppLauncher:
    """
    Launches applications and executes system commands on Mac
    """

    @staticmethod
    def launch_app(app_name):
        """
        Launch an application by name

        Args:
            app_name: Application name (key from APPS dict)

        Returns:
            Boolean indicating success
        """
        app_name_lower = app_name.lower().strip()

        # Normalize app name
        if app_name_lower in APPS:
            app_path = APPS[app_name_lower]
        else:
            logger.warning(f"Unknown application: {app_name}")
            return False

        try:
            logger.info(f"Launching application: {app_name}")

            if os.path.exists(app_path):
                subprocess.Popen(["open", app_path])
                return True
            else:
                logger.warning(f"Application not found at: {app_path}")
                return False

        except Exception as e:
            logger.error(f"Error launching {app_name}: {e}")
            return False

    @staticmethod
    def execute_system_command(command_key):
        """
        Execute a system command

        Args:
            command_key: Key from SYSTEM_COMMANDS dict

        Returns:
            Boolean indicating success
        """
        command_key_lower = command_key.lower().strip()

        if command_key_lower not in SYSTEM_COMMANDS:
            logger.warning(f"Unknown system command: {command_key}")
            return False

        command = SYSTEM_COMMANDS[command_key_lower]

        try:
            logger.info(f"Executing system command: {command_key}")
            subprocess.run(command, shell=True, check=False, capture_output=True)
            return True

        except Exception as e:
            logger.error(f"Error executing system command {command_key}: {e}")
            return False

    @staticmethod
    def open_url(url):
        """
        Open a URL in default browser

        Args:
            url: URL to open

        Returns:
            Boolean indicating success
        """
        try:
            logger.info(f"Opening URL: {url}")
            subprocess.run(["open", url], check=True)
            return True
        except Exception as e:
            logger.error(f"Error opening URL: {e}")
            return False

    @staticmethod
    def run_command(command):
        """
        Run arbitrary shell command (with restrictions)

        Args:
            command: Shell command to run

        Returns:
            Command output or error message
        """
        # Security: Only allow safe commands
        dangerous_commands = ["rm -rf", "sudo", "pkill", "killall", "reboot", "shutdown"]

        for dangerous in dangerous_commands:
            if dangerous in command.lower():
                logger.warning(f"Blocked potentially dangerous command: {command}")
                return "I cannot execute that command for security reasons."

        try:
            logger.info(f"Running command: {command}")
            result = subprocess.run(
                command,
                shell=True,
                check=False,
                capture_output=True,
                timeout=5,
                text=True
            )

            output = result.stdout.strip() if result.stdout else result.stderr.strip()
            if output:
                logger.debug(f"Command output: {output}")
                return output
            return "Command executed successfully"

        except subprocess.TimeoutExpired:
            logger.warning(f"Command timed out: {command}")
            return "Command took too long to execute"
        except Exception as e:
            logger.error(f"Error running command: {e}")
            return f"Error: {str(e)}"

    @staticmethod
    def get_available_apps():
        """
        Get list of available applications

        Returns:
            List of app names that are available
        """
        available = []
        for app_name, app_path in APPS.items():
            if os.path.exists(app_path):
                available.append(app_name)
        return available

    @staticmethod
    def get_available_commands():
        """
        Get list of available system commands

        Returns:
            List of available command keys
        """
        return list(SYSTEM_COMMANDS.keys())

    @staticmethod
    def cleanup():
        """Clean up resources"""
        logger.info("App Launcher cleaned up")


# Demo/testing function
if __name__ == "__main__":
    launcher = AppLauncher()

    try:
        print("Testing App Launcher...")

        print("\n1. Available Applications:")
        apps = launcher.get_available_apps()
        for app in apps:
            print(f"  - {app}")

        print("\n2. Available System Commands:")
        commands = launcher.get_available_commands()
        for cmd in commands[:5]:  # Show first 5
            print(f"  - {cmd}")

        print("\n3. Testing App Launch (example - comment out to test):")
        # Uncomment to test:
        # success = launcher.launch_app("vscode")
        # print(f"Launch VSCode: {'Success' if success else 'Failed'}")

        print("\n4. Testing System Control Commands:")
        print("  (These would control volume, brightness, etc.)")

        print("\n5. Testing URL Opening:")
        # Uncomment to test:
        # launcher.open_url("https://www.google.com")

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        launcher.cleanup()
