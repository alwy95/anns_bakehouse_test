{
    "name": "Purchase Approval Rule",
    "version": "1.0",
    "author": "Alwy",
    'license': 'LGPL-3',
    "category": "Purchase",
    "depends": ['purchase'],
    "data": [
        # security
        'security/security.xml',
        'security/ir.model.access.csv',

        # data
        'data/ir_cron_data.xml',
        'data/mail_template_data.xml',

        # views
        'views/purchase_approval_rule.xml',
        'views/purchase_reject_status.xml',
        'views/purchase_order.xml',

        # wizards
        'wizards/purchase_reject_reason.xml',

        # reports
        'reports/purchase_order_templates.xml',
    ],
    "installable": True,
    "application": True,
}
