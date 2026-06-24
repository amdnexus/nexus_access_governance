from odoo import api, fields, models

# Maps severity selection values to integers for comparison.
_SEVERITY_ORDER = {'none': 0, 'low': 1, 'medium': 2, 'high': 3, 'critical': 4}
_ORDER_SEVERITY = {v: k for k, v in _SEVERITY_ORDER.items()}


class ResUsers(models.Model):
    """Extends res.users with governance template assignments and risk assessment.

    This extension does NOT modify any native user access behaviour.  It only
    adds informational/computed fields used by the governance module.
    """

    _inherit = 'res.users'

    # Inverse side declared on nexus.access.role.template.user_ids.
    nexus_access_template_ids = fields.Many2many(
        'nexus.access.role.template',
        'nexus_access_template_user_rel',
        'user_id',
        'template_id',
        string='Access Role Templates',
    )

    nexus_access_risk_level = fields.Selection(
        [
            ('none', 'None'),
            ('low', 'Low'),
            ('medium', 'Medium'),
            ('high', 'High'),
            ('critical', 'Critical'),
        ],
        string='Risk Level',
        compute='_compute_nexus_access_risk',
        store=False,
    )

    nexus_access_risk_summary = fields.Text(
        string='Risk Summary',
        compute='_compute_nexus_access_risk',
        store=False,
    )

    @api.depends('groups_id')
    def _compute_nexus_access_risk(self):
        """Evaluate each user's groups against active risk rules.

        sudo() is used here because nexus.access.risk.rule records are
        non-sensitive configuration data that must be readable during user
        record access, regardless of whether the current session user has
        the governance module installed or its groups assigned.
        """
        risk_rules = self.env['nexus.access.risk.rule'].sudo().search(
            [('active', '=', True)]
        )

        # Build a lookup: group_id -> list of rules, to avoid O(n*m) looping.
        rules_by_group = {}
        for rule in risk_rules:
            rules_by_group.setdefault(rule.group_id.id, []).append(rule)

        for user in self:
            matched_rules = []
            for gid in user.groups_id.ids:
                matched_rules.extend(rules_by_group.get(gid, []))

            if not matched_rules:
                user.nexus_access_risk_level = 'none'
                user.nexus_access_risk_summary = ''
                continue

            max_severity_int = max(_SEVERITY_ORDER.get(r.severity, 0) for r in matched_rules)
            user.nexus_access_risk_level = _ORDER_SEVERITY[max_severity_int]

            lines = []
            for rule in sorted(
                matched_rules,
                key=lambda r: _SEVERITY_ORDER.get(r.severity, 0),
                reverse=True,
            ):
                line = '[%s] %s' % (rule.severity.upper(), rule.name)
                if rule.recommendation:
                    line += ' → %s' % rule.recommendation
                lines.append(line)
            user.nexus_access_risk_summary = '\n'.join(lines)
