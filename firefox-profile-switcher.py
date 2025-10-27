#!/usr/bin/env python3
"""
Firefox Profile Switcher (Format-Preserving Version)
Allows switching between different Firefox profiles by setting the default profile.
"""

import os
import sys
import re
from pathlib import Path
import shutil


def get_firefox_dir():
    """Get the Firefox profile directory path."""
    home = Path.home()
    firefox_dir = home / ".mozilla" / "firefox"
    
    if not firefox_dir.exists():
        print(f"Error: Firefox directory not found at {firefox_dir}")
        sys.exit(1)
    
    return firefox_dir


def parse_profiles_ini(content):
    """Parse profiles.ini content manually to preserve format."""
    profiles = []
    current_section = None
    current_profile = {}
    
    for line in content.split('\n'):
        line_stripped = line.strip()
        
        # Check for section header
        if line_stripped.startswith('[') and line_stripped.endswith(']'):
            # Save previous profile if it was a Profile section
            if current_section and current_section.startswith('Profile'):
                profiles.append(current_profile)
            
            current_section = line_stripped[1:-1]
            current_profile = {'section': current_section, 'lines': []}
        
        # Store the line for this section
        if current_section:
            current_profile['lines'].append(line)
            
            # Parse key=value pairs
            if '=' in line_stripped and not line_stripped.startswith('['):
                key, value = line_stripped.split('=', 1)
                key = key.strip()
                value = value.strip()
                current_profile[key] = value
    
    # Don't forget the last profile
    if current_section and current_section.startswith('Profile'):
        profiles.append(current_profile)
    
    return profiles, content


def display_profiles(profiles, firefox_dir):
    """Display all available profiles."""
    print("\nAvailable Firefox Profiles:")
    print("-" * 60)
    
    for idx, profile in enumerate(profiles, 1):
        name = profile.get('Name', 'Unnamed')
        path = profile.get('Path', '')
        is_relative = profile.get('IsRelative', '1') == '1'
        is_default = profile.get('Default', '0') == '1'
        
        # Check if profile directory exists
        if is_relative:
            profile_path = firefox_dir / path
        else:
            profile_path = Path(path)
        
        exists = "✓" if profile_path.exists() else "✗"
        default_marker = " [CURRENT DEFAULT]" if is_default else ""
        
        print(f"{idx}. {name}{default_marker}")
        print(f"   Path: {path}")
        print(f"   Exists: {exists}")
        print()
    
    return profiles


def update_profiles_ini(content, profiles, selected_idx):
    """Update profiles.ini content with new default profile."""
    selected_profile = profiles[selected_idx]
    selected_path = selected_profile.get('Path', '')
    
    # Build a mapping of section names to whether they should be default
    default_sections = {}
    for idx, profile in enumerate(profiles):
        default_sections[profile['section']] = (idx == selected_idx)
    
    # Process the content line by line
    new_lines = []
    current_section = None
    
    for line in content.split('\n'):
        line_stripped = line.strip()
        
        # Detect section changes
        if line_stripped.startswith('[') and line_stripped.endswith(']'):
            current_section = line_stripped[1:-1]
            new_lines.append(line)
        # Update Default= lines for Profile sections
        elif current_section and current_section.startswith('Profile') and line_stripped.startswith('Default='):
            if current_section in default_sections:
                # Preserve the original line's spacing/format
                indent = len(line) - len(line.lstrip())
                new_value = '1' if default_sections[current_section] else '0'
                new_lines.append(' ' * indent + f'Default={new_value}')
            else:
                new_lines.append(line)
        # Update Default= lines for Install sections
        elif current_section and current_section.startswith('Install') and line_stripped.startswith('Default='):
            # Set to the selected profile's path
            indent = len(line) - len(line.lstrip())
            new_lines.append(' ' * indent + f'Default={selected_path}')
        else:
            new_lines.append(line)
    
    return '\n'.join(new_lines)


def backup_profiles_ini(firefox_dir):
    """Create a backup of profiles.ini."""
    profiles_ini = firefox_dir / "profiles.ini"
    backup_path = firefox_dir / "profiles.ini.backup"
    
    try:
        shutil.copy(profiles_ini, backup_path)
        print(f"✓ Backup created: {backup_path}")
        return True
    except Exception as e:
        print(f"Warning: Could not create backup: {e}")
        return False


def main():
    print("=" * 60)
    print("Firefox Profile Switcher")
    print("=" * 60)
    
    firefox_dir = get_firefox_dir()
    profiles_ini_path = firefox_dir / "profiles.ini"
    
    if not profiles_ini_path.exists():
        print(f"Error: profiles.ini not found at {profiles_ini_path}")
        sys.exit(1)
    
    # Read the original content
    try:
        with open(profiles_ini_path, 'r') as f:
            original_content = f.read()
    except Exception as e:
        print(f"Error reading profiles.ini: {e}")
        sys.exit(1)
    
    profiles, content = parse_profiles_ini(original_content)
    
    if not profiles:
        print("No profiles found!")
        sys.exit(1)
    
    display_profiles(profiles, firefox_dir)
    
    # Get user selection
    try:
        selection = input(f"Select profile to set as default (1-{len(profiles)}) or 'q' to quit: ").strip()
        
        if selection.lower() == 'q':
            print("Exiting without changes.")
            sys.exit(0)
        
        selected_idx = int(selection) - 1
        
        if selected_idx < 0 or selected_idx >= len(profiles):
            print("Invalid selection!")
            sys.exit(1)
        
    except (ValueError, KeyboardInterrupt):
        print("\nExiting without changes.")
        sys.exit(0)
    
    selected_profile = profiles[selected_idx]
    
    # Confirm selection
    print(f"\nYou selected: {selected_profile.get('Name', 'Unnamed')}")
    confirm = input("Set this as default profile? (y/n): ").strip().lower()
    
    if confirm != 'y':
        print("Cancelled.")
        sys.exit(0)
    
    # Backup and update
    backup_profiles_ini(firefox_dir)
    
    # Update content
    new_content = update_profiles_ini(original_content, profiles, selected_idx)
    
    # Write changes
    try:
        with open(profiles_ini_path, 'w') as f:
            f.write(new_content)
        print(f"\n✓ Successfully set '{selected_profile.get('Name', 'Unnamed')}' as default profile!")
        print("\nPlease restart Firefox for changes to take effect.")
    except Exception as e:
        print(f"\n✗ Error writing profiles.ini: {e}")
        print("Your backup is still available at profiles.ini.backup")
        sys.exit(1)


if __name__ == "__main__":
    main()
