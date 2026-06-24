# Nexus Access Governance

**Version:** 18.0.1.0.0
**License:** LGPL-3
**Author:** Nexus ERP Solutions
**Category:** Administration
**Depends:** base, mail

---

## Purpose

Odoo's native security system is powerful but technical. Understanding which groups a user has, why they have them, and whether they carry risk requires digging through Settings → Users & Companies — one user at a time.

Nexus Access Governance adds a business-friendly layer **on top of** Odoo's existing security system. It does not replace or bypass native groups, access rights, or record rules. It gives administrators the tools to organise, assign, compare, and audit user access in plain language.

---

## Features

### Role Templates
Group one or more Odoo security groups into a named, reusable template that reflects a business role (e.g. *Accounts Payable Clerk*, *Warehouse Supervisor*, *Read-Only Finance Auditor*). Templates include a description, a per-group notes column, and a full chatter history of every assignment.

### Bulk Template Assignment
A wizard lets governance managers assign one or more templates to one or more users in a single operation. An optional **Replace Existing Template Groups** flag removes stale template-managed groups when a user's role changes — without touching any groups that were assigned outside of governance templates.

### User Access Comparison
A read-only wizard shows, side by side, which groups two users share, which groups only User A holds, and which groups only User B holds. Results are grouped by Odoo application category. No data is modified.

### Risk Rules
Administrators define rules that flag specific Odoo security groups as carrying a business risk (Low / Medium / High / Critical). Each user's profile automatically displays their current risk level and a plain-text summary listing every matched rule and its recommendation. Risk levels recompute whenever a user's group membership changes.

---

## Installation

1. Copy the `nexus_access_governance` folder into your Odoo addons path.
2. Restart the Odoo server.
3. In Settings → Activate Developer Mode.
4. Go to Apps → Update Apps List.
5. Search for **Nexus Access Governance** and click Install.

**Requires:** Odoo 18.0 with the `base` and `mail` modules. No Accounting, HR, Inventory, or other optional modules are required.

---

## Basic Usage

### 1. Assign the governance group to your admin users
Go to **Settings → Users**, open an administrator's profile, and assign either:
- **Nexus Access Governance / User** — read-only access to templates, risk rules, and the comparison wizard.
- **Nexus Access Governance / Manager** — full access including template creation and user assignment.

Manager implies User, so you only need to assign one.

### 2. Create a Role Template
Open **Nexus Access Governance → Role Templates → New**. Give the template a name, add a description, then add one or more Odoo security groups in the Groups tab. Save.

### 3. Assign the template to users
From the template form, click **Assign to Users** (or go to **Assign Role Templates** in the menu). Select the templates and users, then click **Apply**. The groups are added to each selected user immediately.

### 4. Review risk levels
Open any user's form. The **Access Governance** tab (visible to governance users) shows their assigned templates, current risk level, and a plain-text risk summary.

### 5. Compare two users
Go to **Nexus Access Governance → Compare Users**, select two users, and review the shared and diverging group memberships.

### 6. Manage Risk Rules
Go to **Nexus Access Governance → Access Risk Rules**. Two rules are pre-loaded covering the base Odoo administration groups. Add rules for groups from any installed module (Accounting, HR, Inventory, etc.) as needed.

---

## Security Model

Two groups control access to governance features:

| Group | Can do |
|-------|--------|
| **Nexus Access Governance / User** | View templates, view risk rules, use the comparison wizard |
| **Nexus Access Governance / Manager** | All of the above, plus create/edit/delete templates and risk rules, assign templates to users |

The module writes to `res.users.groups_id` using elevated privileges (`sudo()`) only inside the assignment wizard. This is necessary because modifying another user's group membership requires system-level access in Odoo. The governance manager's permission to perform this action is enforced by restricting the assignment wizard itself to the Manager group.

**This module does not:**
- Override or bypass Odoo's native group, access right, or record rule system.
- Grant or restrict access to any Odoo feature directly.
- Create `ir.rule` records or modify field-level security.
- Automatically remove manually assigned groups.

---

## MVP Limitations

This is a v1 release focused on correctness and safe installation. The following are known limitations:

- **Risk rules are manually maintained.** There is no automatic detection of risky group combinations or conflicting permissions.
- **No automated deprovisioning.** Removing a template from a user does not automatically remove its groups unless you use the *Replace Existing Template Groups* option in the assignment wizard.
- **No approval workflow.** Template assignments take effect immediately; there is no request/approve flow.
- **Risk rules for optional modules must be created manually.** The two pre-loaded rules cover base Odoo administration groups only. Rules for Accounting, HR, Inventory, Project, etc. must be added by the administrator after those modules are installed.
- **No field-level or menu-level security.** The module operates at the group level only.
- **No conflict detection.** The module does not warn if a user holds two templates that grant conflicting or redundant groups.

---

## Future Roadmap

The following features are planned for future releases. They are not part of this MVP.

- **Conflict / overlap detection** between templates on the same user.
- **Automated deprovisioning** when a template is removed from a user.
- **Approval workflow** for template assignment requests.
- **Bridge data modules** shipping pre-built risk rules for Accounting, HR, Inventory, and other standard Odoo apps.
- **Access comparison report** exportable to PDF or spreadsheet.
- **Periodic review reminders** via scheduled activities on users with critical risk levels.
- **Template versioning** to track what groups a template contained at the time of assignment.

---

## Support

For issues, questions, or feature requests, please contact [aaron@nexuserpsolutions.com](mailto:aaron@nexuserpsolutions.com).
