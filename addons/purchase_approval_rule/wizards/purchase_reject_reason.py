from markupsafe import Markup

from odoo import models, fields, api


class PurchaseRejectReason(models.TransientModel):
    """Wizard to capture rejection reason and revert Purchase Order to draft."""
    _name = 'purchase.reject.reason'
    _description = 'Purchase Reject Reason'

    reject_status_id = fields.Many2one('purchase.reject.status', string='Reject Status')
    reason = fields.Text(string='Reason', required=True)


    @api.onchange('reject_status_id')
    def onchange_reject_status(self):
        self.reason = self.reject_status_id.name if self.reject_status_id else None


    def action_reject(self):
        """Reset PO state to draft, log rejection reason in chatter, and close wizard."""
        order = self.env['purchase.order'].browse(self.env.context.get('active_id'))

        order.write({
            'state': 'draft',
            'approval_rule_id': False,
            'waiting_approval_date': False, 
            'reject_reason': self.reason, 
        })

        order.message_post(
            body=Markup(
                '<i class="fa fa-times fa-lg text-danger me-1"/>'
                'Purchase Order rejected by <b>%s</b>'
                '<br/><br/>'
                '<b>Reason:</b> <br/>%s'
            ) % (self.env.user.name, self.reason),
        )

        order.activity_feedback(['mail.mail_activity_data_todo'])

        return {'type': 'ir.actions.act_window_close'}
