{
    "name": "Purchase Approval Rule",
    "version": "1.0",
    "author": "Alwy",
    'license': 'LGPL-3',
    "category": "Purchase",
    "depends": ['purchase'],
    "data": [
        # security
        'security/ir.model.access.csv',

        # views
        'views/purchase_approval_rule.xml',
        'views/purchase_reject_status.xml',
        'views/purchase_order.xml',

        # wizards
        'wizards/purchase_reject_reason.xml',
    ],
    "installable": True,
    "application": True,
}
