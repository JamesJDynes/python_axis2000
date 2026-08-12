# Troubleshooting Standalone Execution Blocks in Windows

When running or building the standalone `aXis2000.exe` executable, you might encounter the following Windows error:

> **"Windows cannot access the specified device, path, or file. You may not have the appropriate permissions to access the item."**
> 
> *Or on command-line:*
> `Program 'aXis2000.exe' failed to run: Access is denied`

This document details why this occurs and how to resolve it.

---

## Why This Happens

1. **Antivirus Heuristics (False Positives):** 
   Single-file executables created by tools like **PyInstaller** are compressed wrappers. At runtime, they unpack themselves to a temporary directory (e.g., `_MEIPASS` inside your `%TEMP%` folder) before executing the actual Python application. Antivirus programs (including **Windows Defender**) commonly flag this runtime unpacking behavior as suspicious, blocking access to the executable.
2. **Access Control:** 
   When Windows Defender flags the program, it immediately locks the file's handle and blocks execute permissions for all users (including Administrator). This is why the error displays as an *Access Denied* permission error, even if your user account has Full Control in the file's Security properties.

---

## Resolution Steps

### Step 1: Restore or Allow the File in Windows Defender
If you are using Windows Security (Windows Defender):
1. Open the Start Menu, search for **Windows Security**, and open it.
2. Select **Virus & threat protection** from the menu.
3. Click on **Protection history**.
4. Find the blocked action corresponding to `aXis2000.exe` (it will be listed as a "Blocked app" or "Severe threat").
5. Click the entry to expand it (granting administrator approval if prompted).
6. Click the **Actions** button and select **Allow on device** or **Restore**.

*If you are using third-party antivirus software (e.g., McAfee, Avast, Norton), you will need to open that program's Quarantine or Protection Logs and restore/allow the file.*

---

### Step 2: Add a Folder Exclusion
To prevent Windows Defender from blocking future updates or rebuilds of your executable:
1. Open **Windows Security** and navigate to **Virus & threat protection**.
2. Under *Virus & threat protection settings*, click **Manage settings**.
3. Scroll down to the *Exclusions* header and click **Add or remove exclusions**.
4. Click **Add an exclusion** -> **Folder**.
5. Browse to and select your project directory:  
   `C:\Users\dynesj\PycharmProjects\PythonProject\aXis2000`

Adding the project folder to the exclusion list ensures that PyInstaller can overwrite the executable and run it locally during builds without triggering false positives.

---

### Step 3: Check Windows SmartScreen Blocks (Optional)
If Windows SmartScreen is blocking the file from running:
1. Right-click on the `dist\aXis2000.exe` file and select **Properties**.
2. On the **General** tab, look at the bottom section under **Security**.
3. If you see a warning that says: *"This file came from another computer and might be blocked..."*, check the **Unblock** box.
4. Click **Apply** and then **OK**.
