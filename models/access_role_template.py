from odoo import api, fields, models, _
from odoo.exceptions import UserError


class AccessRoleTemplate(models.Model):
    """Business-friendly role template that maps to one or more Odoo security groups.

    Admins create templates (e.g. "Accounts Payable Clerk"), add groups to them
    via lines, and then assign templates to users through the wizard.  The
    template does NOT override Odoo's native security — it is purely a helper
    that calls standard ORM write() on res.users.groups_id.
    """

    _name = 'nexus.access.role.template'
    _description = 'Access Role Template'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(string='Name', required=True, tracking=True)
    active = fields.Boolean(default=True, tracking=True)
    description = fields.Text(string='Description')

    line_ids = fields.One2many(
        'nexus.access.role.template.line',
        'template_id',
        string='Group Lines',
    )

    # Convenience computed field — store=False so no relation table is created;
    # the value is derived from line_ids on every access.
    group_ids = fields.Many2many(
        'res.groups',
        string='Security Groups',
        compute='_compute_group_ids',
        store=False,
    )

    # Inverse side of the relation declared on res.users.
    user_ids = fields.Many2many(
        'res.users',
        'nexus_access_template_user_rel',
        'template_id',
        'user_id',
        string='Assigned Users',
    )

    user_count = fields.Integer(string='Users', compute='_compute_counts')
    group_count = fields.Integer(string='Groups', compute='_compute_counts')

    # Placeholder for future risk-scoring logic on the template itself.
    risk_note = fields.Text(string='Risk Notes', compute='_compute_risk_note')

    # -------------------------------------------------------------------------
    # Compute methods
    # -------------------------------------------------------------------------

    @api.depends('line_ids.group_id')
    def _compute_group_ids(self):
        for template in self:
            template.group_ids = template.line_ids.mapped('group_id')

    @api.depends('user_ids', 'line_ids')
    def _compute_counts(self):
        for template in self:
            template.user_count = len(template.user_ids)
            template.group_count = len(template.line_ids)

    @api.depends('line_ids.group_id')
    def _compute_risk_note(self):
        """Placeholder — future expansion can compute aggregate risk from lines."""
        for template in self:
            template.risk_note = ''

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------

    def action_open_assign_wizard(self):
        """Open the assignment wizard pre-populated with this template."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Assign Role Template to Users'),
            'res_model': 'nexus.access.assign.role.template.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_template_ids': [fields.Command.link(self.id)],
            },
        }

    def action_view_users(self):
        """Smart-button action: open the list of users assigned to this template."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Users Assigned to %s', self.name),
            'res_model': 'res.users',
            'view_mode': 'list,form',
            'domain': [('nexus_access_template_ids', 'in', [self.id])],
            'context': {'create': False},
        }
