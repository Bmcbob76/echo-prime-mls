#!/usr/bin/env python3
"""Generate deduplicated creditor list for bankruptcy clerk from credit reports"""
import json
from datetime import datetime

# Parse credit reports and deduplicate
creditors = {}

# SECURED DEBTS
creditors['MORTGAGE_001'] = {
    'creditor_name': 'NEWREZ LLC/SHELLPOINT MORTGAGE SERVICING',
    'address': '601 OFFICE CENTER DR SUITE 1000, FORT WASHINGTON, PA 19034',
    'phone': '800-365-7107',
    'account_number': '69028****',
    'debt_type': 'SECURED - Real Estate Mortgage',
    'original_balance': 365750.00,
    'current_balance': 453086.00,
    'monthly_payment': 2882.00,
    'status': 'FORECLOSURE INITIATED - 120 days late',
    'opened': '06/26/2014',
    'last_payment': '09/25/2024',
    'priority': 'SECURED',
    'notes': 'Foreclosure proceedings started. Past due $30,793'
}

# CREDIT CARDS - CHARGED OFF
creditors['CC_001'] = {
    'creditor_name': 'CAPITAL ONE',
    'address': 'PO BOX 31293, SALT LAKE CITY, UT 84131',
    'phone': '800-955-7070',
    'account_number': '51780589****',
    'debt_type': 'UNSECURED - Credit Card',
    'original_balance': 4935.00,
    'current_balance': 4935.00,
    'credit_limit': 4000.00,
    'status': 'CHARGED OFF',
    'opened': '08/06/2023',
    'last_payment': '08/19/2024',
    'priority': 'UNSECURED',
    'notes': 'Account charged off as bad debt. Canceled by credit grantor'
}

creditors['CC_002'] = {
    'creditor_name': 'WELLS FARGO BANK NA - CARD SERVICES',
    'address': 'PO BOX 393, MINNEAPOLIS, MN 55480',
    'phone': '855-854-3502',
    'account_number': '44654204****',
    'debt_type': 'UNSECURED - Credit Card',
    'original_balance': 9087.00,
    'current_balance': 6967.00,
    'credit_limit': 7500.00,
    'status': 'CHARGED OFF',
    'opened': '05/31/2007',
    'last_payment': '09/10/2023',
    'priority': 'UNSECURED',
    'notes': 'Joint account. Charged off as bad debt. $9,087 written off'
}

# INSTALLMENT LOANS - CHARGED OFF
creditors['LOAN_001'] = {
    'creditor_name': 'SUN LOAN COMPANY',
    'address': '3323 N MIDLAND DR STE 114, MIDLAND, TX 79707',
    'phone': '915-688-3941',
    'account_number': '43**',
    'debt_type': 'UNSECURED - Note Loan',
    'original_balance': 1302.00,
    'current_balance': 2413.00,
    'status': 'CHARGED OFF',
    'opened': '07/29/2023',
    'last_payment': '09/02/2023',
    'priority': 'UNSECURED',
    'notes': 'Profit and loss write-off. $1,813 written off'
}

creditors['LOAN_002'] = {
    'creditor_name': 'POSSIBLE FINANCIAL INC',
    'address': 'PO BOX 98686, LAS VEGAS, NV 89193',
    'phone': '206-202-5115',
    'account_number': 'KVVW6KJ33JEP7W****',
    'debt_type': 'UNSECURED - Unsecured Loan',
    'original_balance': 50.00,
    'current_balance': 62.00,
    'status': 'CHARGED OFF',
    'opened': '09/21/2024',
    'priority': 'UNSECURED',
    'notes': 'Charged off as bad debt'
}

creditors['LOAN_003'] = {
    'creditor_name': 'MIDWEST FINANCE',
    'address': '612 S GREGG ST, BIG SPRING, TX 79720',
    'phone': '915-263-1400',
    'account_number': '44**',
    'debt_type': 'UNSECURED - Note Loan',
    'original_balance': 223.00,
    'current_balance': 333.00,
    'status': 'CHARGED OFF',
    'opened': '09/13/2023',
    'last_payment': '03/28/2024',
    'priority': 'UNSECURED',
    'notes': 'Profit and loss write-off'
}

creditors['LOAN_004'] = {
    'creditor_name': 'MONEYLION INC',
    'address': 'PO BOX 1547, SANDY, UT 84091',
    'phone': '844-224-0087',
    'account_number': 'LLI4976****',
    'debt_type': 'UNSECURED - Partially Secured Loan',
    'original_balance': 1000.00,
    'current_balance': 217.00,
    'status': 'CHARGED OFF',
    'opened': '12/29/2024',
    'last_payment': '05/28/2025',
    'priority': 'UNSECURED',
    'notes': 'Charged off. $941 written off'
}

creditors['LOAN_005'] = {
    'creditor_name': 'EARNIN',
    'address': '200 PORTAGE AVENUE, PALO ALTO, CA 94306',
    'phone': '888-537-9883',
    'account_number': '900000072006****',
    'debt_type': 'UNSECURED - Secured Credit Card',
    'original_balance': 1015.00,
    'current_balance': 697.00,
    'status': 'CHARGED OFF',
    'opened': '03/19/2024',
    'last_payment': '09/04/2024',
    'priority': 'UNSECURED',
    'notes': 'Charged off as bad debt'
}

# CURRENT OPEN ACCOUNTS
creditors['OPEN_001'] = {
    'creditor_name': 'TAB BANK/NETCREDIT',
    'address': '175 W JACKSON BLVD SUITE 1000, CHICAGO, IL 60604',
    'phone': '877-392-2014',
    'account_number': '2023TX29602****',
    'debt_type': 'UNSECURED - Line of Credit',
    'original_balance': 3600.00,
    'current_balance': 0.00,
    'credit_limit': 3600.00,
    'monthly_payment': 0.00,
    'status': 'OPEN - Current',
    'opened': '09/27/2023',
    'last_payment': '10/02/2025',
    'priority': 'UNSECURED',
    'notes': 'Account current. 2 late payments (60 days) in history'
}

creditors['OPEN_002'] = {
    'creditor_name': 'TRANSFORM CREDIT INC',
    'address': '1440 W TAYLOR ST #431, CHICAGO, IL 60607',
    'phone': '916-999-5799',
    'account_number': '2895**',
    'debt_type': 'UNSECURED - Unsecured Loan',
    'original_balance': 3000.00,
    'current_balance': 1854.00,
    'monthly_payment': 167.00,
    'status': 'OPEN - Current',
    'opened': '11/04/2024',
    'last_payment': '10/04/2025',
    'priority': 'UNSECURED',
    'notes': 'Account current. 24 month term'
}

creditors['OPEN_003'] = {
    'creditor_name': 'CURRENT (CRB)',
    'address': '217 CENTRE ST, NEW YORK, NY 10013',
    'phone': '888-851-1172',
    'account_number': '2MJ1D9985C31J7****',
    'debt_type': 'UNSECURED - Secured Credit Card',
    'current_balance': 0.00,
    'status': 'OPEN - Current',
    'opened': '05/22/2024',
    'priority': 'UNSECURED',
    'notes': 'Account current. No balance'
}

# UTILITIES - PAST DUE
creditors['UTIL_001'] = {
    'creditor_name': 'CITY OF MIDLAND - WATER DEPARTMENT',
    'address': '300 N LORAINE ST, MIDLAND, TX 79701',
    'phone': '432-685-7357',
    'account_number': 'TBD',
    'debt_type': 'UNSECURED - Utility',
    'current_balance': 4400.00,
    'status': 'PAST DUE',
    'priority': 'UNSECURED',
    'notes': 'Municipal water service. Past due balance must be listed.'
}

creditors['UTIL_002'] = {
    'creditor_name': 'ATMOS ENERGY',
    'address': 'PO BOX 650205, DALLAS, TX 75265',
    'phone': '888-286-6700',
    'account_number': 'TBD',
    'debt_type': 'UNSECURED - Utility',
    'current_balance': 800.00,
    'status': 'PAST DUE',
    'priority': 'UNSECURED',
    'notes': 'Natural gas service past due'
}

creditors['UTIL_003'] = {
    'creditor_name': 'VERIZON WIRELESS',
    'address': 'PO BOX 660108, DALLAS, TX 75266',
    'phone': '800-922-0204',
    'account_number': 'TBD',
    'debt_type': 'UNSECURED - Utility/Telecommunications',
    'current_balance': 2800.00,
    'status': 'PAST DUE',
    'priority': 'UNSECURED',
    'notes': 'Wireless phone service past due'
}

creditors['UTIL_004'] = {
    'creditor_name': 'INTERNET SERVICE PROVIDER',
    'address': 'TBD',
    'phone': 'TBD',
    'account_number': 'TBD',
    'debt_type': 'UNSECURED - Utility/Telecommunications',
    'current_balance': 280.00,
    'status': 'CURRENT - 1 payment behind',
    'priority': 'UNSECURED',
    'notes': 'One payment behind, currently paid up. ISP name and address needed.'
}

# COLLECTION ACCOUNTS
creditors['COLL_001'] = {
    'creditor_name': 'SPRING OAKS CAPITAL LLC',
    'original_creditor': 'WFC LIMITED PARTNERSHIP',
    'address': 'P.O. BOX 1216, CHESAPEAKE, VA 23327',
    'phone': '833-418-3085',
    'account_number': '11281****',
    'debt_type': 'COLLECTION - Debt Buyer',
    'current_balance': 1441.00,
    'status': 'COLLECTION',
    'opened': '03/08/2024',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection. Originally from World Finance'
}

creditors['COLL_002'] = {
    'creditor_name': 'SPRING OAKS CAPITAL LLC',
    'original_creditor': 'SECURITY FINANCE OF TEXAS LP',
    'address': 'P.O. BOX 1216, CHESAPEAKE, VA 23327',
    'phone': '833-418-3085',
    'account_number': '11306****',
    'debt_type': 'COLLECTION - Debt Buyer',
    'current_balance': 1560.00,
    'status': 'COLLECTION',
    'opened': '05/15/2024',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection'
}

creditors['COLL_003'] = {
    'creditor_name': 'PORTFOLIO RECOVERY ASSOCIATES LLC',
    'original_creditor': 'CREDIT ONE BANK N.A.',
    'address': '120 CORPORATE BOULEVARD SUITE 100, NORFOLK, VA 23502',
    'phone': '844-675-3407',
    'account_number': '444796266731****',
    'debt_type': 'COLLECTION - Debt Buyer',
    'current_balance': 667.00,
    'status': 'COLLECTION',
    'opened': '02/18/2025',
    'last_payment': '08/30/2025',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection'
}

creditors['COLL_004'] = {
    'creditor_name': 'NATIONAL CREDIT ADJUSTERS (NCA)',
    'original_creditor': 'CASH STORE',
    'address': 'P.O. BOX 550, 327 WEST FOURTH STREET, HUTCHINSON, KS 67504',
    'phone': '866-964-5259',
    'account_number': '77993318435****',
    'debt_type': 'COLLECTION - Debt Buyer',
    'current_balance': 1713.00,
    'status': 'COLLECTION',
    'opened': '11/04/2024',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection'
}

creditors['COLL_005'] = {
    'creditor_name': 'NATIONAL CREDIT ADJUSTERS (NCA)',
    'original_creditor': 'ADVANCE AMERICA',
    'address': 'P.O. BOX 550, 327 WEST FOURTH STREET, HUTCHINSON, KS 67504',
    'phone': '866-964-5259',
    'account_number': '2265****',
    'debt_type': 'COLLECTION - Debt Buyer',
    'current_balance': 1255.00,
    'status': 'COLLECTION',
    'opened': '01/23/2024',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection'
}

creditors['COLL_006'] = {
    'creditor_name': 'NATIONWIDE CAPITAL SERVICES',
    'original_creditor': 'CHECK N GO',
    'address': '4300 E SUNSET RD SUITE D1, HENDERSON, NV 89014',
    'phone': '702-213-4518',
    'account_number': '1088****',
    'debt_type': 'COLLECTION',
    'original_balance': 500.00,
    'current_balance': 688.00,
    'status': 'COLLECTION',
    'opened': '03/14/2024',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection'
}

creditors['COLL_007'] = {
    'creditor_name': 'JOSEPH MANN & CREED',
    'original_creditor': 'ASTOUND',
    'address': '8948 CANYON FALLS BLVD S, TWINSBURG, OH 44087',
    'phone': '216-831-5626',
    'account_number': '188478XX',
    'debt_type': 'COLLECTION',
    'current_balance': 1179.00,
    'status': 'COLLECTION',
    'opened': '07/10/2025',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection'
}

creditors['COLL_008'] = {
    'creditor_name': 'SOUTHWEST RECOVERY SERVICES',
    'original_creditor': 'GREEN TREE COUNTRY CLUB',
    'address': '16200 ADDISON RD STE 260, ADDISON, TX 75001',
    'phone': '214-387-8068',
    'account_number': 'SWRS13XXXX',
    'debt_type': 'COLLECTION',
    'current_balance': 2976.00,
    'status': 'COLLECTION',
    'opened': '06/20/2022',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection'
}

creditors['COLL_009'] = {
    'creditor_name': 'OXYGEN XL',
    'original_creditor': 'PRIORITY PAYMENT SYSTEMS LLC',
    'address': '1 HILLCREST CTR STE 314, SPRING VALLEY, NY 10977',
    'phone': '845-244-1924',
    'account_number': '110475XXX',
    'debt_type': 'COLLECTION',
    'current_balance': 171.00,
    'status': 'COLLECTION',
    'opened': '09/23/2019',
    'priority': 'UNSECURED',
    'notes': 'Placed for collection. Old debt (2019)'
}

# PRIORITY DEBT - CHILD SUPPORT
creditors['PRIORITY_001'] = {
    'creditor_name': 'OFFICE OF THE ATTORNEY GENERAL - CHILD SUPPORT ENFORCEMENT',
    'address': 'PO BOX 12017, AUSTIN, TX 78711',
    'phone': '512-460-6682',
    'account_number': '1358****',
    'debt_type': 'PRIORITY - Child Support',
    'current_balance': 25338.00,  # Using higher amount from Experian report
    'monthly_payment': 0.00,
    'status': '120 days late per report',
    'opened': '04/19/2020',
    'last_payment': '10/01/2025',
    'priority': 'PRIORITY',
    'notes': 'DEBTOR STATES: Child support paid directly, not through state system. Past due per state records: $25,234. Debtor disputes this amount.'
}

# CLOSED/PAID ACCOUNTS (for reference only - not listing in bankruptcy)
# ELDORADO RESORTS - $9,280 charged off (2023)
# EVERBRIGHT LLC/LAUNCH - $267,604 charged off solar lease (2024)

# Calculate totals
total_secured = 453086.00
total_unsecured = sum([
    4935.00,  # Capital One
    6967.00,  # Wells Fargo Card
    2413.00,  # Sun Loan
    62.00,    # Possible Financial
    333.00,   # Midwest Finance
    217.00,   # MoneyLion
    697.00,   # Earnin
    0.00,     # NetCredit (current)
    1854.00,  # Transform Credit
    0.00,     # Current
    4400.00,  # City of Midland Water
    800.00,   # Atmos Energy
    2800.00,  # Verizon
    280.00,   # Internet ISP
    1441.00,  # Spring Oaks 1
    1560.00,  # Spring Oaks 2
    667.00,   # Portfolio Recovery
    1713.00,  # NCA 1
    1255.00,  # NCA 2
    688.00,   # Nationwide
    1179.00,  # Joseph Mann
    2976.00,  # Southwest Recovery
    171.00,   # Oxygen XL
])
total_priority = 25338.00

print("="*80)
print("CHAPTER 13 BANKRUPTCY - CREDITOR LIST")
print("DEBTOR: BOBBY DON MCWILLIAMS II")
print("DATE PREPARED:", datetime.now().strftime("%B %d, %Y"))
print("="*80)

print("\n" + "="*80)
print("SUMMARY OF DEBTS")
print("="*80)
print(f"SECURED DEBT (Mortgage):           ${total_secured:,.2f}")
print(f"PRIORITY DEBT (Child Support):     ${total_priority:,.2f}")
print(f"UNSECURED DEBT:                    ${total_unsecured:,.2f}")
print(f"TOTAL DEBT:                        ${total_secured + total_priority + total_unsecured:,.2f}")
print(f"\nNUMBER OF CREDITORS: {len(creditors)}")

print("\n" + "="*80)
print("SECURED CREDITORS (1)")
print("="*80)
for cred_id, cred in creditors.items():
    if cred['priority'] == 'SECURED':
        print(f"\n{cred['creditor_name']}")
        print(f"  Account: {cred['account_number']}")
        print(f"  Type: {cred['debt_type']}")
        print(f"  Balance: ${cred['current_balance']:,.2f}")
        print(f"  Monthly Payment: ${cred['monthly_payment']:,.2f}")
        print(f"  Status: {cred['status']}")
        print(f"  Address: {cred['address']}")
        print(f"  Phone: {cred['phone']}")
        print(f"  Notes: {cred['notes']}")

print("\n" + "="*80)
print("PRIORITY CREDITORS (1)")
print("="*80)
for cred_id, cred in creditors.items():
    if cred['priority'] == 'PRIORITY':
        print(f"\n{cred['creditor_name']}")
        print(f"  Account: {cred['account_number']}")
        print(f"  Type: {cred['debt_type']}")
        print(f"  Balance: ${cred['current_balance']:,.2f}")
        print(f"  Status: {cred['status']}")
        print(f"  Address: {cred['address']}")
        print(f"  Phone: {cred['phone']}")
        print(f"  ⚠️  IMPORTANT: {cred['notes']}")

print("\n" + "="*80)
print("UNSECURED CREDITORS - CHARGED OFF (7)")
print("="*80)
charged_off = [cred for cred in creditors.values() 
               if cred['priority'] == 'UNSECURED' and 'CHARGED OFF' in cred['status']]
for cred in sorted(charged_off, key=lambda x: x['current_balance'], reverse=True):
    print(f"\n{cred['creditor_name']}")
    print(f"  Account: {cred['account_number']}")
    print(f"  Balance: ${cred['current_balance']:,.2f}")
    print(f"  Status: {cred['status']}")
    print(f"  Address: {cred['address']}")
    print(f"  Phone: {cred['phone']}")

print("\n" + "="*80)
print("UNSECURED CREDITORS - CURRENT/OPEN (3)")
print("="*80)
open_accts = [cred for cred in creditors.values() 
              if cred['priority'] == 'UNSECURED' and 'OPEN' in cred['status']]
for cred in sorted(open_accts, key=lambda x: x['current_balance'], reverse=True):
    print(f"\n{cred['creditor_name']}")
    print(f"  Account: {cred['account_number']}")
    print(f"  Balance: ${cred['current_balance']:,.2f}")
    if cred['current_balance'] > 0:
        print(f"  Monthly Payment: ${cred['monthly_payment']:,.2f}")
    print(f"  Status: {cred['status']}")
    print(f"  Address: {cred['address']}")
    print(f"  Phone: {cred['phone']}")

print("\n" + "="*80)
print("UNSECURED CREDITORS - UTILITIES (4)")
print("="*80)
utilities = [cred for cred in creditors.values() 
             if cred['priority'] == 'UNSECURED' and 'Utility' in cred['debt_type']]
for cred in sorted(utilities, key=lambda x: x['current_balance'], reverse=True):
    print(f"\n{cred['creditor_name']}")
    print(f"  Account: {cred['account_number']}")
    print(f"  Balance: ${cred['current_balance']:,.2f}")
    print(f"  Status: {cred['status']}")
    print(f"  Address: {cred['address']}")
    print(f"  Phone: {cred['phone']}")
    if cred['notes']:
        print(f"  Notes: {cred['notes']}")

print("\n" + "="*80)
print("UNSECURED CREDITORS - COLLECTION ACCOUNTS (9)")
print("="*80)
collections = [cred for cred in creditors.values() 
               if cred['priority'] == 'UNSECURED' and cred['status'] == 'COLLECTION']
for cred in sorted(collections, key=lambda x: x['current_balance'], reverse=True):
    print(f"\n{cred['creditor_name']}")
    if 'original_creditor' in cred:
        print(f"  Original Creditor: {cred['original_creditor']}")
    print(f"  Account: {cred['account_number']}")
    print(f"  Balance: ${cred['current_balance']:,.2f}")
    print(f"  Address: {cred['address']}")
    print(f"  Phone: {cred['phone']}")

print("\n" + "="*80)
print("IMPORTANT NOTES FOR CLERK")
print("="*80)
print("1. CHILD SUPPORT: Debtor states child support has been paid directly,")
print("   not through state system. State records show $25,234 past due.")
print("   Debtor disputes this amount. Documentation of direct payments needed.")
print("")
print("2. FORECLOSURE: Primary residence at foreclosure with Newrez/Shellpoint.")
print("   $30,793 past due. Last payment September 25, 2024.")
print("")  
print("3. CREDIT COUNSELING: Pre-bankruptcy credit counseling certificate")
print("   required. Debtor searching for certificate or will complete course.")
print("")
print("4. UTILITIES: City water ($4,400), Atmos gas ($800), Verizon ($2,800),")
print("   Internet ($280) all past due. Get exact account numbers before filing.")
print("")
print("5. TOTAL CREDITORS: 25 active creditors (1 secured, 1 priority, 23 unsecured)")
print("")
print("6. REPORT DATE: Credit reports dated November 4, 2025")

# Save to JSON for further processing
output = {
    'debtor': {
        'name': 'BOBBY DON MCWILLIAMS II',
        'aka': 'BOB MCWILLIAMS',
        'dob': '05/14/1976',
        'address': '2511 STUTZ PL, MIDLAND, TX 79705',
        'report_date': '11/04/2025'
    },
    'summary': {
        'secured_debt': total_secured,
        'priority_debt': total_priority,
        'unsecured_debt': total_unsecured,
        'total_debt': total_secured + total_priority + total_unsecured,
        'creditor_count': len(creditors)
    },
    'creditors': creditors
}

with open('P:/ECHO_PRIME/DOWNLOADS/CERTIFICATES/creditor_list.json', 'w') as f:
    json.dump(output, f, indent=2)

print("\n✅ Creditor list saved to: P:/ECHO_PRIME/DOWNLOADS/CERTIFICATES/creditor_list.json")
