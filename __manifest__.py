{
    'name': 'Nexus Access Governance',
    'version': '18.0.1.0.0',
    'summary': 'Business-friendly access governance: role templates, user comparison, and risk auditing.',
    'description': """
        Nexus Access Governance provides a business-friendly layer on top of Odoo's
        native security system.

        Features:
        - Role Templates: map business roles to Odoo security groups.
        - Template Assignment: assign groups to users through templates via wizard.
        - User Comparison: compare two users' group memberships side-by-side.
        - Risk Rules: flag users whose group membership triggers configurable risk rules.

        This module does NOT replace or override Odoo's native security system.
    """,
    'category': 'Administration',
    'sequence': 20,
    'author': 'Nexus ERP Solutions',
    'website': 'https://nexuserpsolutions.com',
    'license': 'LGPL-3',
    'application': True,
    'installable': True,
    'auto_install': False,
    'depends': ['base', 'mail'],
    'data': [
        # 1. Security groups must load before access rules and views.
        'security/security.xml',
        'security/ir.model.access.csv',
        # 2. Seed data uses groups defined above.
        'data/access_risk_rule_data.xml',
        # 3. Model views.
        'views/access_role_template_views.xml',
        'views/access_risk_rule_views.xml',
        'views/res_users_views.xml',
        # 4. Wizard views (actions referenced by menu.xml must exist first).
        'views/assign_role_template_wizard_views.xml',
        'views/compare_users_wizard_views.xml',
        # 5. Menu last — it references actions defined in view files above.
        'views/menu.xml',
    ],
}
