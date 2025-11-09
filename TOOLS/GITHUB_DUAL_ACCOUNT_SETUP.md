# 🔐 DUAL GITHUB ACCOUNT SETUP - ECHO_XV4
**Authority Level:** 11.0  
**Commander:** Bobby Don McWilliams II

---

## ✅ SETUP COMPLETE

### 🔑 SSH Keys Generated

**Account 1 - Bmcbob76:**
```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFEWjYKTpnj0UlgnuFPTMylWt+5mD/uVLLMbTo3ZFzwz bmcii1976@gmail.com
```

**Account 2 - GS343:**
```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFeCdTr/gBnG2jtQYqD1mrPcZowPD566gXviS8jHuonA bobmcwilliams4@outlook.com
```

---

## 📋 NEXT STEPS - ADD KEYS TO GITHUB

### For Bmcbob76 Account:
1. Go to: https://github.com/settings/keys
2. Click "New SSH key"
3. Title: `ECHO_XV4_Commander_Bmcbob76`
4. Paste the **Account 1** key above
5. Click "Add SSH key"

### For GS343 Account:
1. **Sign out** of Bmcbob76
2. **Sign in** to GS343 account
3. Go to: https://github.com/settings/keys
4. Click "New SSH key"
5. Title: `ECHO_XV4_Commander_GS343`
6. Paste the **Account 2** key above
7. Click "Add SSH key"

---

## 🚀 USAGE

### Test SSH Connection:
```bash
# Test Bmcbob76
ssh -T git@github.com-bmcbob76

# Test GS343
ssh -T git@github.com-gs343
```

### Clone Repos with Specific Account:

**Using Bmcbob76:**
```bash
git clone git@github.com-bmcbob76:username/repo.git
```

**Using GS343:**
```bash
git clone git@github.com-gs343:username/repo.git
```

### Switch Account in Existing Repo:

**Quick Switch:**
```bash
# Run from repo directory
P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\TOOLS\git-account-switcher.bat bmcbob76
# or
P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\TOOLS\git-account-switcher.bat gs343
```

**Manual Switch:**
```bash
# For Bmcbob76
git config user.name "Bmcbob76"
git config user.email "bmcii1976@gmail.com"

# For GS343
git config user.name "GS343"
git config user.email "bobmcwilliams4@outlook.com"
```

---

## 🎯 VS CODE INTEGRATION

VS Code will automatically use the correct SSH key based on your SSH config.

### Per-Workspace Settings:
Create `.vscode/settings.json` in each project:

**For Bmcbob76 projects:**
```json
{
  "git.userEmail": "bmcii1976@gmail.com",
  "git.userName": "Bmcbob76"
}
```

**For GS343 projects:**
```json
{
  "git.userEmail": "bobmcwilliams4@outlook.com",
  "git.userName": "GS343"
}
```

---

## 📂 FILE LOCATIONS

- **SSH Config:** `C:\Users\bobmc\.ssh\config`
- **Bmcbob76 Key:** `C:\Users\bobmc\.ssh\id_ed25519_bmcbob76`
- **GS343 Key:** `C:\Users\bobmc\.ssh\id_ed25519_gs343`
- **Switcher Script:** `P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\TOOLS\git-account-switcher.bat`

---

## 🎖️ ACCOUNT SUMMARY

| Account | Username | Email | SSH Host |
|---------|----------|-------|----------|
| **Account 1** | Bmcbob76 | bmcii1976@gmail.com | github.com-bmcbob76 |
| **Account 2** | GS343 | bobmcwilliams4@outlook.com | github.com-gs343 |

---

## 🔥 QUICK REFERENCE

**Check current config:**
```bash
git config user.name
git config user.email
```

**Check global config:**
```bash
git config --global user.name
git config --global user.email
```

**View SSH config:**
```bash
cat ~/.ssh/config
```

---

**Setup completed by ECHO_XV4 System**  
**Phoenix Healing: Enabled**  
**GS343 Integration: Active**
