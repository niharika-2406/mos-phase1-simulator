#!/usr/bin/env python3
"""
🖥️ TERMINAL OS - Multi-Programming Phase 1
Command-Line Interface Operating System
Complete OS with processes, files, and system commands
"""

import os
import sys
import time
import platform
import random
from datetime import datetime
from pathlib import Path

class TerminalOS:
    def __init__(self):
        self.running = True
        self.current_dir = "/home/user"
        self.filesystem = {
            "/": {
                "type": "dir",
                "contents": ["home", "bin", "etc", "tmp", "var"]
            },
            "/home": {
                "type": "dir", 
                "contents": ["user"]
            },
            "/home/user": {
                "type": "dir",
                "contents": ["documents", "downloads", "projects", "readme.txt"]
            },
            "/home/user/documents": {
                "type": "dir",
                "contents": ["notes.txt", "todo.txt"]
            },
            "/home/user/downloads": {
                "type": "dir",
                "contents": []
            },
            "/home/user/projects": {
                "type": "dir",
                "contents": ["os_simulator"]
            },
            "/home/user/projects/os_simulator": {
                "type": "dir",
                "contents": ["main.py", "README.md"]
            },
            "/bin": {
                "type": "dir",
                "contents": ["ls", "cd", "mkdir", "rm", "cp", "mv", "cat", "echo", "ps", "kill", "calc", "logic", "help", "clear", "exit", "whoami", "date", "pwd", "touch"]
            },
            "/etc": {
                "type": "dir",
                "contents": ["passwd", "os.conf"]
            },
            "/tmp": {
                "type": "dir",
                "contents": []
            },
            "/var": {
                "type": "dir", 
                "contents": ["log"]
            },
            "/var/log": {
                "type": "dir",
                "contents": ["system.log"]
            }
        }
        
        self.files = {
            "/home/user/readme.txt": "Welcome to Terminal OS v1.0\n\nThis is a multi-programming operating system.\nType 'help' to see available commands.",
            "/home/user/documents/notes.txt": "Project Notes:\n- Build OS simulator\n- Implement process management\n- Add file system operations",
            "/home/user/documents/todo.txt": "TODO:\n1. Complete OS architecture\n2. Test all commands\n3. Document system calls",
            "/home/user/projects/os_simulator/README.md": "# OS Simulator\n\nMulti-Programming OS Phase 1\n\n## Features:\n- Process Management\n- File System Operations\n- Arithmetic & Logical Instructions\n- Terminal Interface",
            "/home/user/projects/os_simulator/main.py": "#!/usr/bin/env python3\n# OS Simulator Main Module\nprint('OS Simulator starting...')",
            "/etc/passwd": "user:x:1000:1000:User:/home/user:/bin/bash\nroot:x:0:0:Root:/root:/bin/bash",
            "/etc/os.conf": "OS_NAME=TerminalOS\nOS_VERSION=1.0\nOS_PHASE=1",
            "/var/log/system.log": f"{datetime.now()} - System initialized\n{datetime.now()} - All services started"
        }
        
        self.processes = [
            {"pid": 1, "name": "init", "user": "root", "cpu": 0.1, "mem": 2, "status": "running"},
            {"pid": 2, "name": "terminal", "user": "user", "cpu": 1.2, "mem": 8, "status": "running"},
            {"pid": 3, "name": "shell", "user": "user", "cpu": 0.5, "mem": 4, "status": "running"}
        ]
        
        self.next_pid = 4
        self.user = "user"
        self.hostname = "terminal-os"
        
    def run(self):
        """Main OS loop"""
        self.clear_screen()
        self.show_boot_sequence()
        
        while self.running:
            try:
                prompt = self.get_prompt()
                command = input(prompt).strip()
                
                if command:
                    self.execute_command(command)
                    
            except KeyboardInterrupt:
                print("\n^C")
                continue
            except EOFError:
                print("\nlogout")
                break
