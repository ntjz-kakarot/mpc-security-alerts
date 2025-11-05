#!/usr/bin/env python3
"""
Microsoft Partner Center - Security Alerts Management Tool
Unified script for listing and resolving security alerts with MFA authentication.
"""

import os
import sys
import requests
import time
import argparse
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

CLIENT_ID = os.getenv('PARTNER_CENTER_CLIENT_ID')
CLIENT_SECRET = os.getenv('PARTNER_CENTER_CLIENT_SECRET')
TENANT_ID = os.getenv('PARTNER_CENTER_TENANT_ID')
GRAPH_URL = "https://graph.microsoft.com"

# Validate environment variables
if not all([CLIENT_ID, CLIENT_SECRET, TENANT_ID]):
    print("❌ Error: Missing required environment variables in .env file")
    print("Required: PARTNER_CENTER_CLIENT_ID, PARTNER_CENTER_CLIENT_SECRET, PARTNER_CENTER_TENANT_ID")
    sys.exit(1)


def get_access_token_with_mfa() -> str:
    """Authenticate using device code flow to get a user token with MFA."""
    device_code_url = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/devicecode"

    data = {
        'client_id': CLIENT_ID,
        'scope': 'https://graph.microsoft.com/PartnerSecurity.Read.All https://graph.microsoft.com/PartnerSecurity.ReadWrite.All offline_access'
    }

    try:
        response = requests.post(device_code_url, data=data)
        response.raise_for_status()
        device_code_data = response.json()

        print("\n" + "=" * 80)
        print("INTERACTIVE LOGIN REQUIRED (MFA)")
        print("=" * 80)
        print(f"\n{device_code_data['message']}\n")
        print(f"Code: {device_code_data['user_code']}")
        print(f"URL: {device_code_data['verification_uri']}")
        print("\n" + "=" * 80)
        print("Waiting for you to complete sign-in with MFA...")
        print("=" * 80 + "\n")

        # Poll for token
        token_url = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
        token_data = {
            'grant_type': 'urn:ietf:params:oauth:grant-type:device_code',
            'client_id': CLIENT_ID,
            'client_secret': CLIENT_SECRET,
            'device_code': device_code_data['device_code']
        }

        interval = device_code_data.get('interval', 5)
        expires_in = device_code_data.get('expires_in', 900)
        start_time = time.time()

        while True:
            if time.time() - start_time > expires_in:
                print("❌ Error: Authentication timeout. Please try again.")
                sys.exit(1)

            time.sleep(interval)

            token_response = requests.post(token_url, data=token_data)
            token_result = token_response.json()

            if 'access_token' in token_result:
                print("✓ Successfully authenticated with MFA\n")
                return token_result['access_token']

            error = token_result.get('error')
            if error == 'authorization_pending':
                continue
            elif error == 'slow_down':
                interval += 5
                continue
            else:
                print(f"❌ Error during authentication: {error}")
                print(f"Description: {token_result.get('error_description', 'Unknown error')}")
                sys.exit(1)

    except requests.exceptions.RequestException as e:
        print(f"❌ Error obtaining access token: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        sys.exit(1)


def get_security_alerts(access_token: str, status_filter: str = "active") -> List[Dict[str, Any]]:
    """Fetch partner security alerts from Microsoft Graph API."""
    url = f"{GRAPH_URL}/beta/security/partner/securityAlerts"
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        data = response.json()
        all_alerts = data.get('value', [])

        # Filter based on status (client-side filtering)
        if status_filter and status_filter.lower() != "all":
            if status_filter.lower() == "active":
                # Show only unresolved alerts (anything that's not "resolved")
                return [alert for alert in all_alerts if alert.get('status', '').lower() != 'resolved']
            else:
                # Filter for specific status
                return [alert for alert in all_alerts if alert.get('status', '').lower() == status_filter.lower()]

        return all_alerts
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching security alerts: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return []


def resolve_security_alert(access_token: str, alert_id: str, resolution: str = "ignore") -> bool:
    """Resolve a single security alert."""
    url = f"{GRAPH_URL}/beta/security/partner/securityAlerts/{alert_id}"
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    payload = {
        'status': 'resolved',
        'resolution': resolution
    }

    try:
        response = requests.patch(url, headers=headers, json=payload)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        print(f"  ✗ Error: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"    Response: {e.response.text}")
        return False


def format_alert_summary(alert: Dict[str, Any]) -> str:
    """Format a single alert for summary display."""
    alert_id = alert.get('id', 'N/A')
    display_name = alert.get('displayName', 'N/A')
    status = alert.get('status', 'N/A')
    severity = alert.get('severity', 'N/A')
    created = alert.get('createdDateTime', 'N/A')

    return f"  • [{severity.upper()}] {display_name}\n    ID: {alert_id} | Status: {status} | Created: {created}"


def cmd_list(args, access_token: str):
    """List security alerts."""
    print(f"\n{'='*80}")
    print(f"Fetching {args.status} security alerts...")
    print(f"{'='*80}\n")

    alerts = get_security_alerts(access_token, status_filter=args.status)

    if not alerts:
        print(f"✓ No {args.status} security alerts found.\n")
        return

    print(f"✓ Found {len(alerts)} {args.status} alert(s)\n")

    # Group by subscription
    alerts_by_subscription = {}
    for alert in alerts:
        sub_id = alert.get('subscriptionId', 'Unknown')
        if sub_id not in alerts_by_subscription:
            alerts_by_subscription[sub_id] = []
        alerts_by_subscription[sub_id].append(alert)

    # Display summary
    print("=" * 80)
    print(f"SUMMARY: {len(alerts)} alert(s) across {len(alerts_by_subscription)} subscription(s)")
    print("=" * 80)

    for sub_id, sub_alerts in alerts_by_subscription.items():
        print(f"\n📋 Subscription: {sub_id}")
        print(f"   Alert count: {len(sub_alerts)}")

        if not args.summary:
            for alert in sub_alerts[:args.limit if args.limit else len(sub_alerts)]:
                print(format_alert_summary(alert))

            if args.limit and len(sub_alerts) > args.limit:
                print(f"\n   ... and {len(sub_alerts) - args.limit} more alert(s) (use --limit to show more)")

    print(f"\n{'='*80}")
    print(f"Total: {len(alerts)} alert(s)")
    print(f"{'='*80}\n")


def cmd_resolve(args, access_token: str):
    """Resolve security alerts."""
    print(f"\n{'='*80}")
    print("Bulk Security Alert Resolution")
    print(f"{'='*80}\n")

    # Fetch active alerts
    print("Fetching unresolved security alerts...")
    alerts = get_security_alerts(access_token, status_filter="active")

    if not alerts:
        print("✓ No unresolved security alerts found. Nothing to resolve.\n")
        return

    print(f"✓ Found {len(alerts)} unresolved alert(s)\n")

    # Group by subscription for display
    alerts_by_subscription = {}
    for alert in alerts:
        sub_id = alert.get('subscriptionId', 'Unknown')
        if sub_id not in alerts_by_subscription:
            alerts_by_subscription[sub_id] = []
        alerts_by_subscription[sub_id].append(alert)

    print(f"Alerts grouped by {len(alerts_by_subscription)} subscription(s):\n")
    for sub_id, sub_alerts in alerts_by_subscription.items():
        print(f"  📋 {sub_id}: {len(sub_alerts)} alert(s)")

    # Resolve or preview
    if args.dry_run:
        print("\n" + "=" * 80)
        print("DRY RUN MODE - No changes will be made")
        print("=" * 80)
        print(f"\nWould resolve {len(alerts)} alert(s)")
        print(f"Resolution type: {args.resolution}")
        print("\nTo actually resolve these alerts, run:")
        print("  python partner_alerts.py resolve --execute")
        print("=" * 80 + "\n")
    else:
        print("\n" + "=" * 80)
        print(f"Resolving {len(alerts)} alert(s)...")
        print("=" * 80 + "\n")

        success_count = 0
        fail_count = 0

        for i, alert in enumerate(alerts, 1):
            alert_id = alert.get('id')
            display_name = alert.get('displayName', 'Unknown')
            severity = alert.get('severity', 'N/A')

            print(f"[{i}/{len(alerts)}] {display_name} [{severity.upper()}]")

            if resolve_security_alert(access_token, alert_id, resolution=args.resolution):
                print(f"  ✓ Resolved\n")
                success_count += 1
            else:
                print(f"  ✗ Failed\n")
                fail_count += 1

        print("=" * 80)
        print(f"COMPLETED: {success_count} resolved, {fail_count} failed")
        print("=" * 80 + "\n")


def cmd_stats(args, access_token: str):
    """Show statistics about security alerts."""
    print(f"\n{'='*80}")
    print("Security Alerts Statistics")
    print(f"{'='*80}\n")

    print("Fetching all alerts...")
    all_alerts = get_security_alerts(access_token, status_filter="all")

    if not all_alerts:
        print("✓ No alerts found.\n")
        return

    # Count by status
    status_counts = {}
    severity_counts = {}
    subscription_counts = {}

    for alert in all_alerts:
        status = alert.get('status', 'unknown').lower()
        severity = alert.get('severity', 'unknown').lower()
        sub_id = alert.get('subscriptionId', 'Unknown')

        status_counts[status] = status_counts.get(status, 0) + 1
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
        subscription_counts[sub_id] = subscription_counts.get(sub_id, 0) + 1

    print(f"📊 Total Alerts: {len(all_alerts)}\n")

    print("Status Breakdown:")
    for status, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {status.capitalize()}: {count}")

    print(f"\nSeverity Breakdown:")
    severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3, 'informational': 4}
    for severity, count in sorted(severity_counts.items(), key=lambda x: severity_order.get(x[0], 99)):
        print(f"  • {severity.capitalize()}: {count}")

    print(f"\n📋 Subscriptions: {len(subscription_counts)}")
    print(f"\n{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Microsoft Partner Center Security Alerts Management Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List unresolved alerts
  python partner_alerts.py list

  # List all alerts (including resolved)
  python partner_alerts.py list --status all

  # Show summary only
  python partner_alerts.py list --summary

  # Preview what would be resolved (dry-run)
  python partner_alerts.py resolve

  # Actually resolve alerts
  python partner_alerts.py resolve --execute

  # Show statistics
  python partner_alerts.py stats
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # List command
    list_parser = subparsers.add_parser('list', help='List security alerts')
    list_parser.add_argument('--status', choices=['active', 'resolved', 'all'], default='active',
                            help='Filter by status (default: active)')
    list_parser.add_argument('--summary', action='store_true',
                            help='Show summary only without alert details')
    list_parser.add_argument('--limit', type=int, default=None,
                            help='Limit number of alerts shown per subscription')

    # Resolve command
    resolve_parser = subparsers.add_parser('resolve', help='Resolve security alerts')
    resolve_parser.add_argument('--execute', dest='dry_run', action='store_false',
                               help='Actually resolve alerts (default is dry-run)')
    resolve_parser.add_argument('--resolution', choices=['ignore', 'confirmed'], default='ignore',
                               help='Resolution type (default: ignore)')

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show alert statistics')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Authenticate
    print("=" * 80)
    print("Microsoft Partner Center - Security Alerts Tool")
    print("=" * 80)
    access_token = get_access_token_with_mfa()

    # Execute command
    if args.command == 'list':
        cmd_list(args, access_token)
    elif args.command == 'resolve':
        cmd_resolve(args, access_token)
    elif args.command == 'stats':
        cmd_stats(args, access_token)


if __name__ == "__main__":
    main()
