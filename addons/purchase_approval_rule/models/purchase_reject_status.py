from odoo import models, fields


class PurchaseRejectStatus(models.Model):
    _name = 'purchase.reject.status'
    _description = 'Purchase Reject Status'

    name = fields.Text(string='Reason', required=True)
