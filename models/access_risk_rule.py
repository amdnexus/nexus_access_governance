from odoo import fields, models


class AccessRiskRule(models.Model):
    """A rule that flags a specific Odoo security group as carrying a certain risk level.

    Administrators create rules here; the risk level on res.users is then
    computed automatically whenever a user's group memberships change.

    Only groups from always-installed modules should be referenced in seed data.
    Rules for optional modules (Accounting, HR, Inventory) can be added manually
    after those modules are installed.
    """

    _name = 'nexus.access.risk.rule'
    _description = 'Access Risk Rule'
    _order = 'severity desc, name'

    name = fields.Char(string='Rule Name', required=True)
    active = fields.Boolean(default=True)
    group_id = fields.Many2one(
        'res.groups',
        string='Security Group',
        required=True,
        help='The Odoo security group that triggers this risk rule.',
    )
    severity = fields.Selection(
        [
            ('low', 'Low'),
            ('medium', 'Medium'),
            ('high', 'High'),
            ('critical', 'Critical'),
        ],
        string='Severity',
        required=True,
        default='medium',
    )
    description = fields.Text(
        string='Description',
        help='Explain why this group is considered risky.',
    )
    recommendation = fields.Text(
        string='Recommendation',
        help='What action should be taken when a user has this group?',
    )
