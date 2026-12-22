from odoo import models, fields, api
from odoo.exceptions import ValidationError


class PurchaseApprovalRule(models.Model):
    """Define approval rules and thresholds for purchase orders."""
    _name = 'purchase.approval.rule'
    _description = 'Purchase Approval Rule'

    name = fields.Char(string='Name', required=True)
    company_id = fields.Many2one('res.company', string='Company', required=True, default=lambda self: self.env.company)
    active = fields.Boolean(string='Active', default=True)

    currency_id = fields.Many2one(
        'res.currency', 
        string='Currency', 
        default=lambda self: self.env.company.currency_id,
        required=True,
    )

    minimum_nominal = fields.Monetary(string='Nominal', currency_field='currency_id', required=True)

    approver_ids = fields.Many2many('res.users', string='Approvers', required=True)

    @api.constrains('minimum_nominal')
    def _check_minimum_nominal(self):
        """Ensure minimum_nominal is greater than zero."""
        for rec in self:
            if rec.minimum_nominal <= 0:
                raise ValidationError("Minimum nominal must be greater than 0!")
