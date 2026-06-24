from markupsafe import Markup, escape

from odoo import api, fields, models, _


class CompareUsersWizard(models.TransientModel):
    """Read-only wizard that compares two users' Odoo group memberships.

    No data is modified.  Results are presented as three categorised lists:
    - Groups shared by both users.
    - Groups held only by User A.
    - Groups held only by User B.
    """

    _name = 'nexus.access.compare.users.wizard'
    _description = 'Compare Users Wizard'

    user_a_id = fields.Many2one('res.users', string='User A', required=True)
    user_b_id = fields.Many2one('res.users', string='User B', required=True)

    # Computed Many2many fields (store=False) — unique relation-table names are
    # provided to prevent Odoo from auto-generating the same name for all three
    # fields pointing at res.groups.  No actual DB tables are created because
    # store defaults to False on computed fields.
    shared_group_ids = fields.Many2many(
        'res.groups',
        'nexus_compare_shared_groups_rel',
        'wizard_id',
        'group_id',
        string='Shared Groups',
        compute='_compute_comparison',
    )
    only_user_a_group_ids = fields.Many2many(
        'res.groups',
        'nexus_compare_only_a_groups_rel',
        'wizard_id',
        'group_id',
        string='Only User A',
        compute='_compute_comparison',
    )
    only_user_b_group_ids = fields.Many2many(
        'res.groups',
        'nexus_compare_only_b_groups_rel',
        'wizard_id',
        'group_id',
        string='Only User B',
        compute='_compute_comparison',
    )
    result_html = fields.Html(
        string='Comparison Result',
        compute='_compute_comparison',
        sanitize=False,
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------

    @api.depends('user_a_id', 'user_b_id')
    def _compute_comparison(self):
        for wizard in self:
            if not wizard.user_a_id or not wizard.user_b_id:
                wizard.shared_group_ids = False
                wizard.only_user_a_group_ids = False
                wizard.only_user_b_group_ids = False
                wizard.result_html = Markup('')
                continue

            groups_a = wizard.user_a_id.groups_id
            groups_b = wizard.user_b_id.groups_id

            shared = groups_a & groups_b
            only_a = groups_a - groups_b
            only_b = groups_b - groups_a

            wizard.shared_group_ids = shared
            wizard.only_user_a_group_ids = only_a
            wizard.only_user_b_group_ids = only_b
            wizard.result_html = wizard._build_result_html(
                shared, only_a, only_b,
                wizard.user_a_id.name, wizard.user_b_id.name,
            )

    # -------------------------------------------------------------------------
    # HTML builder
    # -------------------------------------------------------------------------

    @staticmethod
    def _build_result_html(shared, only_a, only_b, name_a, name_b):
        """Return a safe Markup string summarising the group comparison."""

        def group_list(groups):
            if not groups:
                return Markup('<p class="text-muted"><em>None</em></p>')
            sorted_groups = groups.sorted(
                lambda g: (g.category_id.name or '', g.name)
            )
            items = Markup('').join(
                Markup('<li><span class="text-muted">{cat}</span> / {name}</li>').format(
                    cat=escape(g.category_id.name or _('Ungrouped')),
                    name=escape(g.name),
                )
                for g in sorted_groups
            )
            return Markup('<ul class="list-unstyled mb-0">{}</ul>').format(items)

        html = Markup(
            '''
            <div class="nexus-compare-result">
              <div class="row mb-3">
                <div class="col-12">
                  <h5 class="text-muted">Shared Groups ({shared_count})</h5>
                  {shared_list}
                </div>
              </div>
              <div class="row">
                <div class="col-6">
                  <h5 class="text-primary">Only {name_a} ({only_a_count})</h5>
                  {only_a_list}
                </div>
                <div class="col-6">
                  <h5 class="text-warning">Only {name_b} ({only_b_count})</h5>
                  {only_b_list}
                </div>
              </div>
            </div>
            '''
        ).format(
            shared_count=len(shared),
            shared_list=group_list(shared),
            name_a=escape(name_a),
            only_a_count=len(only_a),
            only_a_list=group_list(only_a),
            name_b=escape(name_b),
            only_b_count=len(only_b),
            only_b_list=group_list(only_b),
        )
        return html
