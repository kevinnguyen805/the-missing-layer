"""
Mock data for Nimbus — a fictional cloud storage SaaS.
Customers, subscriptions, billing, and knowledge base articles.
"""

CUSTOMERS = {
    "cust_001": {
        "customer_id": "cust_001",
        "name": "Sarah Chen",
        "email": "sarah.chen@techcorp.io",
        "plan": "Pro",
        "account_created": "2024-03-15",
        "status": "active",
        "storage_used_gb": 42.7,
        "storage_limit_gb": 100,
        "seats": 1,
        "payment_method": "Visa ending 4242",
    },
    "cust_002": {
        "customer_id": "cust_002",
        "name": "Marcus Johnson",
        "email": "marcus@freelancedesign.com",
        "plan": "Free",
        "account_created": "2025-01-10",
        "status": "active",
        "storage_used_gb": 4.8,
        "storage_limit_gb": 5,
        "seats": 1,
        "payment_method": None,
    },
    "cust_003": {
        "customer_id": "cust_003",
        "name": "Priya Patel",
        "email": "priya.patel@globalfinance.com",
        "plan": "Enterprise",
        "account_created": "2023-06-01",
        "status": "active",
        "storage_used_gb": 834.2,
        "storage_limit_gb": 5000,
        "seats": 47,
        "seat_breakdown": {
            "admin": 3,
            "editor": 28,
            "viewer": 16,
        },
        "sso_enabled": True,
        "custom_domain": "files.globalfinance.com",
        "payment_method": "Invoice — NET 30",
        "account_manager": "David Kim",
    },
    "cust_004": {
        "customer_id": "cust_004",
        "name": "Jake Rivera",
        "email": "jake.r@startupventures.co",
        "plan": "Pro",
        "account_created": "2025-08-22",
        "status": "active",
        "storage_used_gb": 18.3,
        "storage_limit_gb": 100,
        "seats": 1,
        "payment_method": "Mastercard ending 8910",
    },
    "cust_005": {
        "customer_id": "cust_005",
        "name": "Emily Nakamura",
        "email": "emily.n@creativeagency.design",
        "plan": "Pro",
        "account_created": "2024-11-05",
        "status": "past_due",
        "storage_used_gb": 67.1,
        "storage_limit_gb": 100,
        "seats": 1,
        "payment_method": "Visa ending 1357 (expired)",
        "past_due_since": "2026-01-15",
    },
    "cust_006": {
        "customer_id": "cust_006",
        "name": "Tom Bradley",
        "email": "tom.bradley@smallbiz.net",
        "plan": "Pro",
        "account_created": "2025-05-10",
        "status": "active",
        "storage_used_gb": 31.5,
        "storage_limit_gb": 100,
        "seats": 1,
        "payment_method": "Visa ending 5678",
    },
}

# Email → customer_id lookup
EMAIL_TO_ID = {c["email"]: cid for cid, c in CUSTOMERS.items()}

SUBSCRIPTIONS = {
    "cust_001": {
        "customer_id": "cust_001",
        "plan": "Pro",
        "monthly_price": 12.99,
        "billing_cycle": "monthly",
        "next_billing_date": "2026-04-15",
        "usage": {"api_calls_this_month": 1_247, "api_limit": 10_000},
        "billing_history": [
            {"date": "2026-02-15", "amount": 12.99, "status": "paid", "invoice": "INV-2026-0215-001"},
            {"date": "2026-01-15", "amount": 12.99, "status": "paid", "invoice": "INV-2026-0115-001"},
            {"date": "2025-12-15", "amount": 12.99, "status": "paid", "invoice": "INV-2025-1215-001"},
        ],
    },
    "cust_002": {
        "customer_id": "cust_002",
        "plan": "Free",
        "monthly_price": 0,
        "billing_cycle": None,
        "next_billing_date": None,
        "usage": {"api_calls_this_month": 89, "api_limit": 100},
        "billing_history": [],
    },
    "cust_003": {
        "customer_id": "cust_003",
        "plan": "Enterprise",
        "monthly_price": 2_350.00,
        "billing_cycle": "annual",
        "next_billing_date": "2026-06-01",
        "annual_contract_value": 28_200.00,
        "usage": {"api_calls_this_month": 48_392, "api_limit": 500_000},
        "billing_history": [
            {"date": "2025-06-01", "amount": 28_200.00, "status": "paid", "invoice": "INV-2025-0601-003"},
            {"date": "2024-06-01", "amount": 24_000.00, "status": "paid", "invoice": "INV-2024-0601-003"},
        ],
    },
    "cust_004": {
        "customer_id": "cust_004",
        "plan": "Pro",
        "monthly_price": 12.99,
        "billing_cycle": "monthly",
        "next_billing_date": "2026-03-22",
        "usage": {"api_calls_this_month": 312, "api_limit": 10_000},
        "billing_history": [
            # Duplicate charge scenario
            {"date": "2026-02-22", "amount": 12.99, "status": "paid", "invoice": "INV-2026-0222-004"},
            {"date": "2026-02-22", "amount": 12.99, "status": "paid", "invoice": "INV-2026-0222-004-DUP"},
            {"date": "2026-01-22", "amount": 12.99, "status": "paid", "invoice": "INV-2026-0122-004"},
        ],
    },
    "cust_005": {
        "customer_id": "cust_005",
        "plan": "Pro",
        "monthly_price": 12.99,
        "billing_cycle": "monthly",
        "next_billing_date": None,
        "usage": {"api_calls_this_month": 0, "api_limit": 10_000},
        "billing_history": [
            {"date": "2026-01-15", "amount": 12.99, "status": "failed", "invoice": "INV-2026-0115-005"},
            {"date": "2025-12-15", "amount": 12.99, "status": "paid", "invoice": "INV-2025-1215-005"},
        ],
    },
    "cust_006": {
        "customer_id": "cust_006",
        "plan": "Pro",
        "monthly_price": 12.99,
        "billing_cycle": "monthly",
        "next_billing_date": "2026-04-10",
        "usage": {"api_calls_this_month": 523, "api_limit": 10_000},
        "billing_history": [
            {"date": "2026-03-10", "amount": 12.99, "status": "paid", "invoice": "INV-2026-0310-006"},
            {"date": "2026-02-10", "amount": 12.99, "status": "paid", "invoice": "INV-2026-0210-006"},
        ],
    },
}

KNOWLEDGE_BASE = [
    {
        "id": "kb_001",
        "title": "How to Reset Your Password",
        "keywords": ["password", "reset", "forgot", "login", "sign in", "locked out", "can't access"],
        "content": (
            "To reset your Nimbus password:\n"
            "1. Go to nimbus.cloud/reset\n"
            "2. Enter the email address associated with your account\n"
            "3. Check your inbox for a reset link (valid for 24 hours)\n"
            "4. Click the link and set a new password\n\n"
            "Requirements: minimum 12 characters, at least one uppercase letter, "
            "one number, and one special character.\n\n"
            "If you don't receive the email within 5 minutes, check your spam folder. "
            "If you still can't access your account, contact support for manual verification."
        ),
    },
    {
        "id": "kb_002",
        "title": "Sharing Files and Folders",
        "keywords": ["share", "sharing", "collaborate", "permission", "access", "link", "invite"],
        "content": (
            "Nimbus supports three sharing methods:\n\n"
            "1. **Direct Share**: Right-click a file → Share → Enter email addresses. "
            "Recipients need a Nimbus account.\n"
            "2. **Share Link**: Generate a public or password-protected link. "
            "Set expiration dates and download limits.\n"
            "3. **Team Folders**: Enterprise plans can create shared workspaces "
            "with role-based access (Admin, Editor, Viewer).\n\n"
            "Permission levels:\n"
            "- Viewer: Can view and download\n"
            "- Editor: Can view, download, edit, and upload\n"
            "- Admin: Full control including managing members\n\n"
            "Free plan: Share with up to 3 people. Pro: unlimited. Enterprise: unlimited + audit logs."
        ),
    },
    {
        "id": "kb_003",
        "title": "Storage Limits and Upgrades",
        "keywords": ["storage", "space", "full", "limit", "upgrade", "plan", "quota", "capacity"],
        "content": (
            "Storage limits by plan:\n"
            "- Free: 5 GB\n"
            "- Pro: 100 GB ($12.99/month)\n"
            "- Enterprise: 5 TB+ (custom pricing)\n\n"
            "When you reach your storage limit:\n"
            "- You can still access and download existing files\n"
            "- New uploads are blocked until you free up space or upgrade\n"
            "- Shared files count toward the owner's storage quota\n\n"
            "To upgrade: Settings → Billing → Change Plan. "
            "Upgrades take effect immediately. Downgrades take effect at the next billing cycle."
        ),
    },
    {
        "id": "kb_004",
        "title": "Billing and Payment FAQ",
        "keywords": ["billing", "payment", "charge", "invoice", "refund", "cancel", "subscription", "price"],
        "content": (
            "Common billing questions:\n\n"
            "**When am I charged?** Monthly plans bill on your signup anniversary date. "
            "Annual plans bill once per year.\n\n"
            "**Can I get a refund?** Refunds are available within 30 days of a charge "
            "for amounts up to $100. Larger refunds require manager approval.\n\n"
            "**How do I update my payment method?** Settings → Billing → Payment Method.\n\n"
            "**What happens if payment fails?** We retry 3 times over 7 days. "
            "After that, your account enters past-due status. "
            "You retain read-only access for 30 days before data archival.\n\n"
            "**How do I cancel?** Settings → Billing → Cancel Subscription. "
            "You keep access until the end of your current billing period."
        ),
    },
    {
        "id": "kb_005",
        "title": "Nimbus API Documentation",
        "keywords": ["api", "developer", "integration", "endpoint", "key", "token", "rest", "webhook"],
        "content": (
            "Nimbus REST API v2:\n\n"
            "**Authentication**: Bearer token via API key (Settings → Developer → API Keys).\n\n"
            "**Rate limits**:\n"
            "- Free: 100 calls/month\n"
            "- Pro: 10,000 calls/month\n"
            "- Enterprise: 500,000 calls/month\n\n"
            "**Key endpoints**:\n"
            "- GET /v2/files — list files\n"
            "- POST /v2/files/upload — upload a file\n"
            "- GET /v2/files/{id}/download — download a file\n"
            "- POST /v2/share — create a share link\n\n"
            "**Webhooks**: Configure at Settings → Developer → Webhooks. "
            "Events: file.uploaded, file.shared, file.deleted.\n\n"
            "Full docs: developers.nimbus.cloud"
        ),
    },
    {
        "id": "kb_006",
        "title": "SSO Setup (Enterprise)",
        "keywords": ["sso", "single sign-on", "saml", "okta", "azure", "identity", "enterprise", "authentication"],
        "content": (
            "Enterprise SSO setup (SAML 2.0):\n\n"
            "1. Go to Admin Console → Security → SSO Configuration\n"
            "2. Choose your identity provider (Okta, Azure AD, Google Workspace, OneLogin)\n"
            "3. Enter your IdP metadata URL or upload the metadata XML\n"
            "4. Configure attribute mapping (email, name, department)\n"
            "5. Set SSO enforcement (optional vs required for all users)\n"
            "6. Test with a pilot group before full rollout\n\n"
            "SSO is available on Enterprise plans only. "
            "Contact your account manager for setup assistance."
        ),
    },
    {
        "id": "kb_007",
        "title": "Data Migration Guide",
        "keywords": ["migrate", "migration", "import", "transfer", "move", "switch", "dropbox", "google drive", "onedrive"],
        "content": (
            "Migrating to Nimbus from another service:\n\n"
            "**Supported sources**: Dropbox, Google Drive, OneDrive, Box, S3.\n\n"
            "**Steps**:\n"
            "1. Settings → Data → Import\n"
            "2. Authorize your source account\n"
            "3. Select folders to migrate\n"
            "4. Choose: copy (keep originals) or move\n"
            "5. Migration runs in the background — you'll get an email when complete\n\n"
            "**Limits**: Free plan — up to 5 GB per migration. Pro — 100 GB. "
            "Enterprise — unlimited with dedicated migration support.\n\n"
            "Average speed: ~10 GB/hour depending on file sizes and source service."
        ),
    },
    {
        "id": "kb_008",
        "title": "Security and Compliance",
        "keywords": ["security", "encryption", "compliance", "gdpr", "hipaa", "soc2", "audit", "2fa", "two-factor"],
        "content": (
            "Nimbus security overview:\n\n"
            "**Encryption**: AES-256 at rest, TLS 1.3 in transit.\n\n"
            "**Two-Factor Authentication (2FA)**: Available for all plans. "
            "Supports authenticator apps and hardware keys (FIDO2).\n\n"
            "**Compliance**:\n"
            "- SOC 2 Type II (all plans)\n"
            "- GDPR compliant (all plans)\n"
            "- HIPAA BAA available (Enterprise only)\n"
            "- FedRAMP Moderate (Enterprise only, US regions)\n\n"
            "**Audit logs**: Enterprise plans include full audit logging "
            "with 1-year retention. Export via API or Admin Console.\n\n"
            "To report a security concern: security@nimbus.cloud"
        ),
    },
    {
        "id": "kb_009",
        "title": "Troubleshooting Sync Issues",
        "keywords": ["sync", "syncing", "not syncing", "stuck", "conflict", "desktop", "app", "offline"],
        "content": (
            "Common sync issues and fixes:\n\n"
            "**Files not syncing**:\n"
            "1. Check internet connection\n"
            "2. Verify you haven't exceeded storage quota\n"
            "3. Restart the Nimbus desktop app\n"
            "4. Check for file name conflicts (special characters, long paths)\n\n"
            "**Sync conflicts**: When the same file is edited on multiple devices, "
            "Nimbus creates a conflict copy. Review both versions and keep the one you want.\n\n"
            "**Offline mode**: Pro and Enterprise plans support offline access. "
            "Mark files/folders as 'Available Offline' — changes sync when you reconnect.\n\n"
            "If issues persist, collect logs: Help → Diagnostics → Export Logs, "
            "then contact support."
        ),
    },
    {
        "id": "kb_010",
        "title": "Account Deletion and Data Export",
        "keywords": ["delete", "account", "close", "export", "download", "data", "gdpr", "right to be forgotten"],
        "content": (
            "To export your data:\n"
            "Settings → Data → Export All. You'll receive a download link via email "
            "(may take up to 24 hours for large accounts).\n\n"
            "To delete your account:\n"
            "Settings → Account → Delete Account. This action:\n"
            "- Permanently deletes all files within 30 days\n"
            "- Cannot be undone\n"
            "- Cancels your subscription immediately (no prorated refund)\n"
            "- Removes you from all shared folders\n\n"
            "Enterprise accounts must contact their account manager for deletion. "
            "GDPR data subject requests: privacy@nimbus.cloud"
        ),
    },
]
