# Partner Alerts Tool - Quick Reference

## 🚀 One Script, Multiple Commands

The `partner_alerts.py` script is your all-in-one tool for managing Microsoft Partner Center security alerts.

## 📋 Commands

### 1. List Alerts

```bash
# List unresolved alerts (default)
python partner_alerts.py list

# List all alerts (including resolved)
python partner_alerts.py list --status all

# List only resolved alerts
python partner_alerts.py list --status resolved

# Show summary only (faster)
python partner_alerts.py list --summary

# Show first 5 alerts per subscription
python partner_alerts.py list --limit 5
```

**Output:**
- Alert count by subscription
- Alert details (name, severity, status, created date)
- Total count

### 2. Resolve Alerts

```bash
# Preview what would be resolved (DRY-RUN, safe)
python partner_alerts.py resolve

# Actually resolve all unresolved alerts
python partner_alerts.py resolve --execute

# Resolve with "confirmed" resolution type
python partner_alerts.py resolve --execute --resolution confirmed
```

**Output:**
- Count of unresolved alerts
- Progress for each alert
- Success/failure summary

### 3. Show Statistics

```bash
# Show alert statistics
python partner_alerts.py stats
```

**Output:**
- Total alert count
- Breakdown by status (active, resolved, etc.)
- Breakdown by severity (critical, high, medium, low)
- Number of subscriptions affected

## 🎯 Common Workflows

### Quick Check

```bash
# See how many unresolved alerts you have
python partner_alerts.py list --summary
```

### View Details

```bash
# See all unresolved alerts with full details
python partner_alerts.py list
```

### Bulk Resolve

```bash
# Step 1: Preview (safe)
python partner_alerts.py resolve

# Step 2: Execute
python partner_alerts.py resolve --execute
```

### Check Results

```bash
# See statistics after resolving
python partner_alerts.py stats
```

## ⚙️ Command Options

### `list` Command

| Option | Values | Default | Description |
|--------|--------|---------|-------------|
| `--status` | `active`, `resolved`, `all` | `active` | Filter by alert status |
| `--summary` | flag | off | Show summary only, no details |
| `--limit` | number | none | Limit alerts shown per subscription |

### `resolve` Command

| Option | Values | Default | Description |
|--------|--------|---------|-------------|
| `--execute` | flag | off | Actually resolve (without this, it's dry-run) |
| `--resolution` | `ignore`, `confirmed` | `ignore` | Resolution type |

**Resolution Types:**
- `ignore` - Alert acknowledged, already handled
- `confirmed` - Alert was actual fraud/security incident

### `stats` Command

No additional options.

## 📊 Example Output

### List (Summary)
```
================================================================================
SUMMARY: 192 alert(s) across 45 subscription(s)
================================================================================

📋 Subscription: fdf55b11-5e22-4929-a87e-10f14ad82530
   Alert count: 15

📋 Subscription: abc12345-6789-0abc-def0-123456789012
   Alert count: 8
```

### List (Detailed)
```
📋 Subscription: fdf55b11-5e22-4929-a87e-10f14ad82530
   Alert count: 15
  • [HIGH] CVE 2025-59287 affecting Windows Server
    ID: fdf55b11-... | Status: active | Created: 2025-01-15T10:30:00Z
  • [MEDIUM] Suspicious login detected
    ID: abc12345-... | Status: active | Created: 2025-01-14T08:15:00Z
```

### Resolve (Dry-Run)
```
================================================================================
DRY RUN MODE - No changes will be made
================================================================================

Would resolve 192 alert(s)
Resolution type: ignore

To actually resolve these alerts, run:
  python partner_alerts.py resolve --execute
```

### Resolve (Execute)
```
================================================================================
Resolving 192 alert(s)...
================================================================================

[1/192] CVE 2025-59287 affecting Windows Server [HIGH]
  ✓ Resolved

[2/192] Suspicious login detected [MEDIUM]
  ✓ Resolved

...

================================================================================
COMPLETED: 192 resolved, 0 failed
================================================================================
```

### Stats
```
================================================================================
Security Alerts Statistics
================================================================================

📊 Total Alerts: 271

Status Breakdown:
  • Resolved: 192
  • Active: 79

Severity Breakdown:
  • Critical: 5
  • High: 45
  • Medium: 150
  • Low: 71

📋 Subscriptions: 45
```

## 🔐 Authentication

All commands require MFA authentication:

1. Script displays a code (e.g., `ABC123XYZ`)
2. Open https://microsoft.com/devicelogin
3. Enter the code
4. Sign in with your Microsoft account
5. Complete MFA challenge
6. Script continues automatically

## 💡 Tips

**Faster workflow:**
```bash
# Check count first
python partner_alerts.py list --summary

# If there are alerts, preview resolution
python partner_alerts.py resolve

# Then execute
python partner_alerts.py resolve --execute
```

**Check specific status:**
```bash
# See what's already resolved
python partner_alerts.py list --status resolved --summary
```

**Get overview:**
```bash
# Quick stats
python partner_alerts.py stats
```

## ❓ Help

```bash
# Show all available commands
python partner_alerts.py --help

# Show help for specific command
python partner_alerts.py list --help
python partner_alerts.py resolve --help
python partner_alerts.py stats --help
```

## 🎉 Quick Start

```bash
# 1. List your alerts
python partner_alerts.py list

# 2. Resolve them (dry-run first)
python partner_alerts.py resolve

# 3. Execute
python partner_alerts.py resolve --execute

# 4. Verify
python partner_alerts.py stats
```
