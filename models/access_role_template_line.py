from odoo import fields, models


class AccessRoleTemplateLine(models.Model):
    """One line = one Odoo security group inside a role template.

    The SQL constraint prevents admins from accidentally adding the same group
    twice to the same template.
    """

    _name = 'nexus.access.role.template.line'
    _description = 'Access Role Template Line'
    _order = 'module_category_id, group_id'

    template_id = fields.Many2one(
        'nexus.access.role.template',
        string='Template',
        required=True,
        ondelete='cascade',
        index=True,
    )
    group_id = fields.Many2one(
        'res.groups',
        string='Security Group',
        required=True,
    )
    note = fields.Char(string='Note', help='Optional note explaining why this group is included.')

    # Stored related field so we can group/filter lines by app category in views.
    module_category_id = fields.Many2one(
        related='group_id.category_id',
        string='App Category',
        store=True,
        readonly=True,
    )

    _sql_constraints = [
        (
            'unique_group_per_template',
            'UNIQUE(template_id, group_id)',
            'A security group can only appear once per role template.',
        ),
    ]
