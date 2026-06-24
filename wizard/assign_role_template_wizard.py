from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class AssignRoleTemplateWizard(models.TransientModel):
    """Wizard that assigns one or more role templates to one or more users.

    For each selected user the wizard:
      1. Adds the groups from the selected templates to the user.
      2. Links the templates to the user via nexus_access_template_ids.
      3. If replace_existing_template_groups is True, also removes groups that
         belonged to the user's previously assigned templates but are NOT present
         in the newly selected templates.  Manually assigned groups (i.e. groups
         not coming from any governance template) are never touched.
    """

    _name = 'nexus.access.assign.role.template.wizard'
    _description = 'Assign Role Template Wizard'

    template_ids = fields.Many2many(
        'nexus.access.role.template',
        'nexus_assign_wizard_template_rel',
        'wizard_id',
        'template_id',
        string='Role Templates',
        required=True,
    )
    user_ids = fields.Many2many(
        'res.users',
        'nexus_assign_wizard_user_rel',
        'wizard_id',
        'user_id',
        string='Users',
        required=True,
        domain=[('share', '=', False)],
    )
    replace_existing_template_groups = fields.Boolean(
        string='Replace Existing Template Groups',
        default=False,
    )
    note = fields.Text(
        string='Behaviour Note',
        default=(
            'Groups from the selected templates will be added to each user.\n'
            'If "Replace Existing Template Groups" is enabled, any groups that '
            'belong to the user\'s current templates (but are absent from the '
            'newly selected templates) will be removed.  Groups assigned outside '
            'of governance templates are never modified.'
        ),
        readonly=True,
    )

    # -------------------------------------------------------------------------
    # Validation
    # -------------------------------------------------------------------------

    @api.constrains('template_ids')
    def _check_templates_have_groups(self):
        for wizard in self:
            empty = wizard.template_ids.filtered(lambda t: not t.line_ids)
            if empty:
                names = ', '.join(empty.mapped('name'))
                raise ValidationError(
                    _('The following templates have no groups configured: %s', names)
                )

    # -------------------------------------------------------------------------
    # Main action
    # -------------------------------------------------------------------------

    def action_apply(self):
        self.ensure_one()
        if not self.template_ids:
            raise UserError(_('Please select at least one role template.'))
        if not self.user_ids:
            raise UserError(_('Please select at least one user.'))

        new_group_ids = set(self.template_ids.mapped('line_ids.group_id').ids)
        new_template_ids = self.template_ids.ids

        for user in self.user_ids:
            if self.replace_existing_template_groups:
                self._remove_stale_template_groups(user, new_group_ids)

            self._add_template_groups_to_user(user, new_group_ids)
            self._link_templates_to_user(user, new_template_ids)

        # Log on each template so the chatter shows assignment history.
        user_names = ', '.join(self.user_ids.mapped('name'))
        for template in self.template_ids:
            template.message_post(
                body=_('Template assigned to: %s', user_names)
            )

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Templates Assigned'),
                'message': _(
                    'Role templates successfully assigned to %d user(s).',
                    len(self.user_ids),
                ),
                'type': 'success',
                'sticky': False,
                # 'next' closes the dialog after the notification is shown.
                # Without this, target='new' wizard dialogs stay open in Odoo 17/18.
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }

    # -------------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------------

    def _remove_stale_template_groups(self, user, new_group_ids):
        """Remove groups managed by old templates that are not in new_group_ids.

        sudo() is required because writing groups_id on res.users demands
        system-level privileges; the governance manager's right to do so is
        enforced by restricting access to this wizard to that group only.
        """
        old_template_group_ids = set(
            user.nexus_access_template_ids.mapped('line_ids.group_id').ids
        )
        groups_to_remove = old_template_group_ids - new_group_ids
        if groups_to_remove:
            user.sudo().write({
                'groups_id': [fields.Command.unlink(gid) for gid in groups_to_remove],
            })

    def _add_template_groups_to_user(self, user, new_group_ids):
        """Add any groups not already present on the user.

        sudo() — same justification as _remove_stale_template_groups.
        """
        existing_ids = set(user.groups_id.ids)
        to_add = new_group_ids - existing_ids
        if to_add:
            user.sudo().write({
                'groups_id': [fields.Command.link(gid) for gid in to_add],
            })

    def _link_templates_to_user(self, user, new_template_ids):
        """Associate the selected templates with the user record.

        sudo() — same justification as _remove_stale_template_groups.
        Writing nexus_access_template_ids on res.users requires elevated
        access because regular users cannot write to the users table.
        """
        existing_tpl_ids = set(user.nexus_access_template_ids.ids)
        to_link = set(new_template_ids) - existing_tpl_ids
        if to_link:
            user.sudo().write({
                'nexus_access_template_ids': [
                    fields.Command.link(tid) for tid in to_link
                ],
            })
