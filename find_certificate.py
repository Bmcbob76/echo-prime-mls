#!/usr/bin/env python3
"""Find credit counseling certificate in common locations"""
import os
import glob
from datetime import datetime, timedelta

# Common download/document locations
search_paths = [
    r"C:\Users\bobmc\Downloads",
    r"C:\Users\bobmc\Desktop",
    r"C:\Users\bobmc\Documents",
    r"C:\Users\bobmc\Desktop\bree",
    r"P:\ECHO_PRIME\DOWNLOADS"
]

# Look for PDFs modified in last 6 months (180 days)
cutoff_date = datetime.now() - timedelta(days=180)

keywords = [
    "certificate",
    "counseling",
    "completion",
    "briefing",
    "credit"
]

found_files = []

for path in search_paths:
    if not os.path.exists(path):
        continue
    
    print(f"\n🔍 Searching: {path}")
    
    # Get all PDFs
    pdfs = glob.glob(os.path.join(path, "*.pdf"))
    
    for pdf in pdfs:
        try:
            # Check modification date
            mod_time = datetime.fromtimestamp(os.path.getmtime(pdf))
            
            # Check if within 180 days
            if mod_time < cutoff_date:
                continue
            
            filename_lower = os.path.basename(pdf).lower()
            
            # Check if filename contains keywords
            if any(keyword in filename_lower for keyword in keywords):
                print(f"\n✅ MATCH: {os.path.basename(pdf)}")
                print(f"   Path: {pdf}")
                print(f"   Modified: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
                found_files.append(pdf)
        except:
            pass

if not found_files:
    print("\n\n❌ NO certificate PDFs found in common locations")
    print("\nSearched locations:")
    for path in search_paths:
        print(f"   - {path}")
else:
    print(f"\n\n✅ Found {len(found_files)} potential certificates")

