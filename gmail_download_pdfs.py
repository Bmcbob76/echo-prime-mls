#!/usr/bin/env python3
"""Download PDFs from specific email"""
import imaplib
import email
import os

EMAIL = "bmcii1976@gmail.com"
APP_PASSWORD = "mzvw mwok llgm czkv"
SAVE_DIR = r"P:\ECHO_PRIME\DOWNLOADS\CERTIFICATES"

def download_oct15_pdfs():
    os.makedirs(SAVE_DIR, exist_ok=True)
    
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL, APP_PASSWORD)
    mail.select("INBOX")
    
    # Search for that specific email
    status, messages = mail.search(None, '(FROM "bobmcwilliams4@outlook.com" SINCE "15-Oct-2025")')
    email_ids = messages[0].split()
    
    print(f"✅ Found {len(email_ids)} emails from Oct 15")
    
    for email_id in email_ids:
        status, msg_data = mail.fetch(email_id, "(RFC822)")
        
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                
                print(f"\n📧 From: {msg.get('from')}")
                print(f"   Date: {msg.get('date')}")
                print(f"   Subject: {msg.get('subject')}")
                
                # Download all attachments
                for part in msg.walk():
                    if part.get_content_disposition() == "attachment":
                        filename = part.get_filename()
                        if filename:
                            filepath = os.path.join(SAVE_DIR, filename)
                            
                            with open(filepath, 'wb') as f:
                                f.write(part.get_payload(decode=True))
                            
                            print(f"   ✅ Downloaded: {filepath}")
    
    mail.close()
    mail.logout()
    
    print(f"\n📂 All files saved to: {SAVE_DIR}")

if __name__ == "__main__":
    download_oct15_pdfs()
