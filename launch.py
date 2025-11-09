#!/usr/bin/env python3
"""
MASTER LAUNCHER ULTIMATE - FINAL LAUNCH SCRIPT
Commander Bobby Don McWilliams II - Authority Level 11.0

Complete production launch with validation
"""

import sys
import os
import subprocess
import time
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent
PYTHON = "H:\\Tools\\python.exe"


def print_header():
    """Print launch header"""
    print("\n" + "="*80)
    print("🎖️  MASTER LAUNCHER ULTIMATE - FINAL LAUNCH")
    print("Commander Bobby Don McWilliams II - Authority Level 11.0")
    print("="*80)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Location: {PROJECT_ROOT}")
    print("="*80 + "\n")


def check_python():
    """Check Python installation"""
    print("🔍 Checking Python...")
    
    if not Path(PYTHON).exists():
        print(f"❌ Python not found at {PYTHON}")
        return False
    
    try:
        result = subprocess.run(
            [PYTHON, '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        version = result.stdout.strip()
        print(f"✅ {version}")
        return True
    except Exception as e:
        print(f"❌ Python check failed: {e}")
        return False


def check_dependencies():
    """Check required dependencies"""
    print("\n🔍 Checking dependencies...")
    
    required = ['PyQt6', 'yaml', 'psutil']
    optional = ['GPUtil']
    
    all_ok = True
    
    for package in required:
        try:
            result = subprocess.run(
                [PYTHON, '-c', f'import {package}'],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                print(f"✅ {package}")
            else:
                print(f"❌ {package} - REQUIRED")
                all_ok = False
        except:
            print(f"❌ {package} - REQUIRED")
            all_ok = False
    
    for package in optional:
        try:
            result = subprocess.run(
                [PYTHON, '-c', f'import {package}'],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                print(f"✅ {package} (optional)")
            else:
                print(f"⚠️  {package} - optional but recommended")
        except:
            print(f"⚠️  {package} - optional but recommended")
    
    return all_ok


def check_files():
    """Check required files"""
    print("\n🔍 Checking files...")
    
    required_files = [
        'master_launcher.py',
        'config.yaml',
        'requirements.txt'
    ]
    
    required_dirs = [
        'authentication',
        'voice',
        'core',
        'discovery',
        'monitoring',
        'integrations',
        'gui'
    ]
    
    all_ok = True
    
    for file in required_files:
        if (PROJECT_ROOT / file).exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - REQUIRED")
            all_ok = False
    
    for dir in required_dirs:
        if (PROJECT_ROOT / dir).exists():
            print(f"✅ {dir}/")
        else:
            print(f"❌ {dir}/ - REQUIRED")
            all_ok = False
    
    return all_ok


def check_servers():
    """Check server directory"""
    print("\n🔍 Checking servers...")
    
    server_path = Path("E:\\ECHO_XV4\\MLS\\servers")
    
    if server_path.exists():
        servers = [d for d in server_path.iterdir() if d.is_dir()]
        print(f"✅ Server directory exists")
        print(f"   Found {len(servers)} server(s)")
        return True
    else:
        print(f"⚠️  Server directory not found: {server_path}")
        print("   System will work but with no servers to manage")
        return True


def run_tests():
    """Run test suite"""
    print("\n🧪 Running tests...")
    
    test_file = PROJECT_ROOT / "tests" / "test_suite.py"
    
    if not test_file.exists():
        print("⚠️  Test suite not found - skipping tests")
        return True
    
    try:
        result = subprocess.run(
            [PYTHON, str(test_file)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            print("✅ All tests passed")
            return True
        else:
            print("❌ Some tests failed")
            print(result.stdout[-500:])  # Last 500 chars
            return False
    except Exception as e:
        print(f"⚠️  Test execution failed: {e}")
        return False


def show_summary(checks):
    """Show validation summary"""
    print("\n" + "="*80)
    print("📊 VALIDATION SUMMARY")
    print("="*80)
    
    total = len(checks)
    passed = sum(1 for c in checks.values() if c)
    
    for name, status in checks.items():
        symbol = "✅" if status else "❌"
        print(f"{symbol} {name}")
    
    print(f"\nResult: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 ALL SYSTEMS GO!")
        return True
    else:
        print("\n⚠️  SOME CHECKS FAILED")
        return False


def launch_system():
    """Launch the system"""
    print("\n" + "="*80)
    print("🚀 LAUNCHING SYSTEM")
    print("="*80 + "\n")
    
    try:
        print("Starting Master Launcher Ultimate...")
        print(f"Command: {PYTHON} master_launcher.py")
        print()
        
        # Launch with direct output
        subprocess.run(
            [PYTHON, str(PROJECT_ROOT / "master_launcher.py")],
            cwd=str(PROJECT_ROOT)
        )
        
    except KeyboardInterrupt:
        print("\n\n⏸️  Launch interrupted by user")
    except Exception as e:
        print(f"\n❌ Launch failed: {e}")


def main():
    """Main launch sequence"""
    print_header()
    
    # Run all checks
    checks = {
        'Python Installation': check_python(),
        'Dependencies': check_dependencies(),
        'Required Files': check_files(),
        'Server Directory': check_servers(),
        'Test Suite': run_tests()
    }
    
    # Show summary
    all_ok = show_summary(checks)
    
    if not all_ok:
        print("\n⚠️  Fix issues before launching")
        print("Run: H:\\Tools\\python.exe -m pip install -r requirements.txt")
        sys.exit(1)
    
    # Ask to launch
    print("\n" + "="*80)
    response = input("Launch Master Launcher Ultimate? (y/n): ")
    
    if response.lower() == 'y':
        launch_system()
    else:
        print("\n✅ Launch cancelled")


if __name__ == '__main__':
    main()
