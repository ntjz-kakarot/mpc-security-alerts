# Azure AD Setup Guide

## Overview

This tool requires temporary Azure AD configuration changes that you should apply **before each use** and remove **after you're done** for security.

## What You Need

From your Azure AD app registration, you need:
- **Client ID** (Application ID)
- **Client Secret** (Create one in "Certificates & secrets")
- **Tenant ID** (Directory ID)

## Step-by-Step Setup

### 1. Configure Environment Variables

Create a `.env` file in the project root:

```env
PARTNER_CENTER_CLIENT_ID=6ee107de-90b8-4e00-87a6-d6f9477be5d4
PARTNER_CENTER_CLIENT_SECRET=your-secret-here
PARTNER_CENTER_TENANT_ID=efdefed5-708b-45fa-9f9a-fb3dd540bff3
```

**⚠️ Never commit this file to Git!** It's already in `.gitignore`.

### 2. Enable Public Client Flows

This is required for device code authentication with MFA.

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** → **App registrations**
3. Find your app (search by Client ID)
4. Click on **Authentication** in the left menu
5. Scroll down to **Advanced settings**
6. Find **"Allow public client flows"**
7. Toggle to **Yes**
8. Click **Save** at the top

### 3. Add Delegated Permissions

The tool needs delegated permissions (user context, not app-only).

1. Still in your app registration, click **API permissions**
2. Click **+ Add a permission**
3. Select **Microsoft Graph**
4. Choose **Delegated permissions** (⚠️ NOT "Application permissions")
5. In the search box, type "PartnerSecurity"
6. Check these two permissions:
   - ☑ **PartnerSecurity.Read.All**
     - Description: "Read security alerts of customer with CSP relationship"
   - ☑ **PartnerSecurity.ReadWrite.All**
     - Description: "Read security alerts and update status of security alerts of customer with CSP"
7. Click **Add permissions**

### 4. Grant Admin Consent

1. Back on the **API permissions** page
2. Click **"Grant admin consent for [Your Organization]"**
3. Click **Yes** to confirm
4. Wait a few seconds
5. Verify you see **green checkmarks** under the "Status" column

**✅ You're ready to use the tool!**

## After You're Done

For security best practices, **remove the temporary configuration**:

### 1. Remove API Permissions

1. Go to **API permissions**
2. Click the **"..."** menu next to each PartnerSecurity permission
3. Select **Remove permission**
4. Click **Yes** to confirm

### 2. Disable Public Client Flows

1. Go to **Authentication**
2. Scroll to **Advanced settings**
3. Set **"Allow public client flows"** = **No**
4. Click **Save**

## Why These Steps Are Needed

### Why Delegated Permissions?

Microsoft Partner Center security alerts API **requires MFA**. This means:
- ❌ App-only authentication (client credentials) won't work
- ✅ User authentication with MFA is required
- ✅ Delegated permissions let the app act on behalf of the signed-in user

### Why Public Client Flows?

The device code authentication flow is considered a "public client" flow because:
- Users authenticate interactively via a browser
- No client secret is exposed to the end-user device
- Your app needs "Allow public client flows" = Yes to use this method

Even though your app has a client secret (making it a "confidential client"), you still need this setting enabled for device code flow.

## Troubleshooting

### "AADSTS7000218: client_assertion or client_secret required"

**Problem**: Public client flows are disabled

**Solution**: Follow Step 2 above to enable public client flows

### "AADSTS65001: User has not consented"

**Problem**: Permissions not granted or admin consent not given

**Solution**:
1. Make sure you added **delegated** permissions (not application)
2. Click "Grant admin consent"
3. Wait 5-10 minutes for changes to propagate

### "Unauthorized_MissingMFA"

**Problem**: Your user account doesn't have MFA enabled

**Solution**: Enable MFA on your Microsoft account through Azure AD

### Still Getting 403 Errors?

1. Verify permissions are **delegated**, not application
2. Check that admin consent shows green checkmarks
3. Wait 5-10 minutes after making changes
4. Try regenerating your client secret

## Security Notes

### Client Secret Storage

- ✅ Store in `.env` file (never commit to git)
- ✅ Use Azure Key Vault in production
- ✅ Rotate regularly (every 90 days)
- ❌ Never hardcode in scripts
- ❌ Never share in chat/email

### Least Privilege

Only enable these permissions when actively using the tool:
- Add permissions before use
- Remove permissions after use
- This minimizes security exposure

### MFA Requirement

- Cannot be bypassed for Partner Center security alerts
- Each script execution requires interactive MFA login
- Access tokens expire (no permanent automation without refresh token caching)

## Quick Reference

**Before using the tool:**
```
1. Enable "Allow public client flows" = Yes
2. Add PartnerSecurity.Read.All (Delegated)
3. Add PartnerSecurity.ReadWrite.All (Delegated)
4. Grant admin consent
```

**After using the tool:**
```
1. Remove PartnerSecurity permissions
2. Disable "Allow public client flows" = No
```

**Environment variables needed:**
```env
PARTNER_CENTER_CLIENT_ID=<your-client-id>
PARTNER_CENTER_CLIENT_SECRET=<your-client-secret>
PARTNER_CENTER_TENANT_ID=<your-tenant-id>
```
