#!/usr/bin/env python3
"""Search for pre-bankruptcy credit counseling certificate from common agencies"""
import imaplib
import email
from email.header import decode_header
import os

EMAIL = "bmcii1976@gmail.com"
APP_PASSWORD = "mzvw mwok llgm czkv"
SAVE_DIR = r"P:\ECHO_PRIME\DOWNLOADS\CERTIFICATES"

# Common credit counseling agencies
agencies = [
    "Money Management International",
    "InCharge",
    "GreenPath",
    "NFCC",
    "ClearPoint",
    "Take Charge America",
    "CredAbility",
    "MMI",
    "Credit.org"
]

search_terms = [
    "pre-bankruptcy",
    "pre bankruptcy",
    "briefing completion",
    "counseling completion",
    "certificate of completion",
    "counseling session",
    "bankruptcy briefing"
]

def search_all():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL, APP_PASSWORD)
    
    # Search all folders
    status, folders = mail.list()
    
    results = []
    
    for folder in folders:
        folder_name = folder.decode().split(' "/" ')[-1].strip('"')
        
        try:
            mail.select(folder_name)
            
            # Search each term
            for term in search_terms:
                status, messages = mail.search(None, f'(TEXT "{term}")')
                email_ids = messages[0].split() if status == "OK" else []
                
                if email_ids:
                    print(f"\n{'='*70}")
                    print(f"📂 {folder_name} - Found {len(email_ids)} for '{term}'")
                    print('='*70)
                    
                    for email_id in email_ids[-5:]:
                        status, msg_data = mail.fetch(email_id, "(RFC822)")
                        
                        for response_part in msg_data:
                            if isinstance(response_part, tuple):
                                msg = email.message_from_bytes(response_part[1])
                                subject = msg["subject"]
                                if subject:
                                    try:
                                        subject, encoding = decode_header(subject)[0]
                                        if isinstance(subject, bytes):
                                            subject = subject.decode(encoding or "utf-8")
                                    except:
                                        pass
                                
                                from_email = msg.get('from')
                                
                                # Check if from counseling agency
                                is_agency = any(agency.lower() in from_email.lower() for agency in agencies)
                                
                                print(f"\n📧 From: {from_email}")
                                print(f"   Subject: {subject}")
                                print(f"   Date: {msg.get('date')}")
                                
                                if is_agency:
                                    print("   ⭐ COUNSELING AGENCY!")
                                
                                # Download PDFs
                                if msg.get_content_maintype() == "multipart":
                                    for part in msg.walk():
                                        if part.get_content_disposition() == "attachment":
                                            filename = part.get_filename()
                                            if filename and ('pdf' in filename.lower() or 'cert' in filename.lower()):
                                                os.makedirs(SAVE_DIR, exist_ok=True)
                                                filepath = os.path.join(SAVE_DIR, filename)
                                                with open(filepath, 'wb') as f:
                                                    f.write(part.get_payload(decode=True))
                                                print(f"   ✅ Downloaded: {filename}")
            
            # Also search for agency names directly
            for agency in agencies:
                status, messages = mail.search(None, f'(FROM "{agency}")')
                email_ids = messages[0].split() if status == "OK" else []
                
                if email_ids:
                    print(f"\n{'='*70}")
                    print(f"📂 {folder_name} - Found {len(email_ids)} from {agency}")
                    print('='*70)
                    
                    for email_id in email_ids[-3:]:
                        status, msg_data = mail.fetch(email_id, "(RFC822)")
                        
                        for response_part in msg_data:
                            if isinstance(response_part, tuple):
                                msg = email.message_from_bytes(response_part[1])
                                subject = msg["subject"]
                                if subject:
                                    try:
                                        subject, encoding = decode_header(subject)[0]
                                        if isinstance(subject, bytes):
                                            subject = subject.decode(encoding or "utf-8")
                                    except:
                                        pass
                                
                                print(f"\n📧 {agency}")
                                print(f"   Subject: {subject}")
                                print(f"   Date: {msg.get('date')}")
                                
                                # Download attachments
                                if msg.get_content_maintype() == "multipart":
                                    for part in msg.walk():
                                        if part.get_content_disposition() == "attachment":
                                            filename = part.get_filename()
                                            if filename:
                                                os.makedirs(SAVE_DIR, exist_ok=True)
                                                filepath = os.path.join(SAVE_DIR, filename)
                                                with open(filepath, 'wb') as f:
                                                    f.write(part.get_payload(decode=True))
                                                print(f"   ✅ Downloaded: {filename}")
        except:
            pass
    
    mail.close()
    mail.logout()

if __name__ == "__main__":
    search_all()
    print(f"\n📂 All certificates saved to: {SAVE_DIR}")
