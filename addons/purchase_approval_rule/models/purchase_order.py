from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    state = fields.Selection(selection_add=[('waiting_approval', 'Waiting Approval')])

    approval_rule_id = fields.Many2one('purchase.approval.rule', string='Approval Rule', readonly=True, copy=False)
    approved_by = fields.Many2one('res.users', string='Approver By', readonly=True, copy=False)
    approved_date = fields.Datetime(string='Approved Date', readonly=True, copy=False)
    is_approver = fields.Boolean(string='Is Approver?', compute='_compute_is_approver')
    waiting_approval_date = fields.Datetime(string='Waiting Approval Date', copy=False)


    @api.depends('approval_rule_id', 'approval_rule_id.approver_ids')
    def _compute_is_approver(self):
        current_user = self.env.user
        for order in self:
            order.is_approver = bool(
                order.approval_rule_id
                and current_user in order.approval_rule_id.approver_ids
            )


    def action_open_reject(self):
        if self.state != 'waiting_approval' or not self.is_approver:
            raise UserError("Only assigned approvers can reject this Purchase Order.")

        return {
            'name': 'Reject Reason',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.reject.reason',
            'view_mode': 'form',
            'target': 'new',
            'view_id': self.env.ref('purchase_approval_rule.formview_purchase_reject_reason').id,
        }


    def _get_applicable_approval_rule(self):
        approval_rule = self.env['purchase.approval.rule']

        rules = approval_rule.search([
            ('company_id', '=', self.company_id.id),
            ('minimum_nominal', '<=', self.amount_total),
            ('active', '=', True),
        ], order='minimum_nominal desc', limit=1)

        matched_rules = approval_rule

        for rule in rules:
            rule_amount_in_po_currency = rule.currency_id._convert(
                rule.minimum_nominal,
                self.currency_id,
                self.company_id,
                self.date_order or fields.Date.today()
            )

            if rule_amount_in_po_currency <= self.amount_total:
                matched_rules |= rule

        if not matched_rules:
            return False

        return max(
            matched_rules, 
            key=lambda r: r.currency_id._convert(
                r.minimum_nominal, 
                self.company_id.currency_id,
                self.company_id,
                self.date_order or fields.Date.today(),
            )
        )
        

    def button_confirm(self):
        orders_to_confirm = self.env['purchase.order']

        for order in self:
            if order.state in ('draft', 'sent'):
                rule = order._get_applicable_approval_rule()

                if rule:
                    order.write({
                        'state': 'waiting_approval',
                        'approval_rule_id': rule.id,
                        'waiting_approval_date': fields.Datetime.now(),
                    })

                    for approver in rule.approver_ids:
                        order.activity_schedule(
                            'mail.mail_activity_data_todo',
                            user_id=approver.id,
                            summary=f'Approval Needed: {order.name}',
                            note=f'Purchase Order {order.name} requires your approval ({rule.name})'
                        )

                    continue

            orders_to_confirm |= order

        if orders_to_confirm:
            return super(PurchaseOrder, orders_to_confirm).button_confirm()

        return True


    def action_approve(self):
        for order in self:
            if order.state != 'waiting_approval' or not order.is_approver:
                raise UserError("You are not authorized to approve this Purchase Order!")

            order.write({
                'approved_by': self.env.user.id,
                'approved_date': fields.Datetime.now(),
            })

            order.activity_feedback(['mail.mail_activity_data_todo'])

        self.with_context(tracking_disable=True).write({'state': 'draft'})

        return super().button_confirm()


    @api.model
    def _cron_send_po_approval_reminder(self):
        limit_date = fields.Datetime.now() - timedelta(days=3)
        
        overdue_orders = self.search([
            ('state', '=', 'waiting_approval'),
            ('waiting_approval_date', '<=', limit_date),
        ])

        template = self.env.ref(
            'purchase_approval_rule.email_template_purchase_order_approval_reminder',
            raise_if_not_found=False
        )

        if not template:
            return

        for order in overdue_orders:
            pending_activities = order.activity_ids.filtered(
                lambda activity: activity.summary and 'Approval Needed' in activity.summary
            )
            approvers = pending_activities.mapped('user_id')

            partner_ids = approvers.mapped('partner_id').ids

            if partner_ids:
                template.send_mail(
                    order.id,
                    force_send=True,
                    email_values={
                        'recipient_ids': [(6, 0, partner_ids)],
                    }
                )
