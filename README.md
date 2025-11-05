# Microsoft Partner Center - Security Alerts Management

Bulk manage security alerts in Microsoft Partner Center using the Microsoft Graph API with MFA authentication.

## Prerequisites

Before running this tool, you need:
- Python 3.7+
- Azure AD application with Client ID and Secret
- CSP (Cloud Solution Provider) partner status
- MFA enabled on your user account

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file with your Azure AD app credentials:

```env
PARTNER_CENTER_CLIENT_ID=your-client-id-here
PARTNER_CENTER_CLIENT_SECRET=your-client-secret-here
PARTNER_CENTER_TENANT_ID=your-tenant-id-here
```

**⚠️ IMPORTANT**: Never commit `.env` to git! It's already in `.gitignore`.

### 3. Azure AD Configuration (Do This Before First Run)

**Every time you want to use this tool, you must configure your Azure AD app:**

In [Azure Portal](https://portal.azure.com):

1. Go to **App registrations** → Find your app (using Client ID from .env)

2. **Authentication** → Advanced settings
   - Set **"Allow public client flows"** = **Yes**
   - Click **Save**

3. **API permissions** → Add a permission
   - Select **Microsoft Graph**
   - Choose **Delegated permissions** (NOT Application permissions)
   - Search for and add:
     - ☑ `PartnerSecurity.Read.All`
     - ☑ `PartnerSecurity.ReadWrite.All`
   - Click **Add permissions**

4. **Grant admin consent**
   - Click **"Grant admin consent for [Your Organization]"**
   - Click **Yes**
   - Wait for green checkmarks to appear

**📝 Note**: After you're done using the tool, you can remove these permissions and disable public client flows for security.

### 3. Usage

```bash
# List unresolved alerts
python partner_alerts.py list

# Show statistics
python partner_alerts.py stats

# Preview bulk resolve (dry-run)
python partner_alerts.py resolve

# Actually resolve alerts
python partner_alerts.py resolve --execute
```

## Commands

| Command | Description |
|---------|-------------|
| `list` | List security alerts (default: unresolved only) |
| `resolve` | Bulk resolve alerts (default: dry-run) |
| `stats` | Show alert statistics |

**See [USAGE.md](USAGE.md) for complete command reference.**

**See [SETUP.md](SETUP.md) for detailed Azure AD configuration steps.**

## Authentication

All commands require MFA authentication:
1. Script displays a code
2. Open https://microsoft.com/devicelogin
3. Enter the code and sign in with MFA
4. Script continues automatically

## Examples

```bash
# Quick workflow
python partner_alerts.py list --summary        # Check count
python partner_alerts.py resolve               # Preview
python partner_alerts.py resolve --execute     # Execute
python partner_alerts.py stats                 # Verify

# View different statuses
python partner_alerts.py list --status all     # All alerts
python partner_alerts.py list --status resolved # Resolved only

# Show summary only
python partner_alerts.py list --summary
```

## Options

### `list` command
- `--status {active|resolved|all}` - Filter by status (default: active)
- `--summary` - Show summary only, no details
- `--limit N` - Limit alerts shown per subscription

### `resolve` command
- `--execute` - Actually resolve (without this, runs in dry-run mode)
- `--resolution {ignore|confirmed}` - Resolution type (default: ignore)

### `stats` command
- No additional options

## Requirements

- Python 3.7+
- Microsoft Partner Center credentials
- Azure AD app with delegated permissions
- CSP (Cloud Solution Provider) partner status
- MFA enabled for user account

## Files

- `partner_alerts.py` - Main script (all commands)
- `README.md` - This file (quick start)
- `SETUP.md` - Detailed Azure AD setup instructions
- `USAGE.md` - Complete command reference
- `requirements.txt` - Python dependencies
- `.env` - Your credentials (⚠️ never commit!)
- `.gitignore` - Protects .env from being committed

## Before You Commit

Make sure `.env` is NOT tracked:
```bash
git status
# Should NOT show .env in the list
```

If `.env` appears, it means .gitignore isn't working. Remove it from git:
```bash
git rm --cached .env
```

## Help

```bash
python partner_alerts.py --help
python partner_alerts.py list --help
python partner_alerts.py resolve --help
```
