{
    "name": "Purchase Approval Rule",
    "version": "1.0",
    "category": "Purchase",
    "summary": "Multi-level Purchase Order approval rules based on minimum amount",
    "description": """
        Manage dynamic approval rules for Purchase Orders based on minimum amount,
        currency, company, and designated approvers.
    """,
    "author": "Alwy",
    'license': 'LGPL-3',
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
    "application": False,
    "auto_install": True,
    'demo': [
        'demo/data_demo.xml',
    ],
}
