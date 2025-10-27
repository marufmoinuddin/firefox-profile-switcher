#!/usr/bin/env python3
"""
Restore Firefox profiles.ini from backup
"""

import shutil
from pathlib import Path

firefox_dir = Path.home() / ".mozilla" / "firefox"
backup = firefox_dir / "profiles.ini.backup"
profiles_ini = firefox_dir / "profiles.ini"

if backup.exists():
    shutil.copy(backup, profiles_ini)
    print(f"✓ Restored profiles.ini from backup")
    print(f"\nBackup content:")
    print(profiles_ini.read_text())
else:
    print(f"Error: Backup file not found at {backup}")
