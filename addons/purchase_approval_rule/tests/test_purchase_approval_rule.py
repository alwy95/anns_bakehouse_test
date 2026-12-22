from odoo.tests.common import TransactionCase, tagged
from odoo.exceptions import UserError


@tagged('post_install', '-at_install', 'purchase_approval_rule')
class TestPurchaseApprovalRule(TransactionCase):
    # Initial Test
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        # Company & Currency
        cls.currency_idr = cls.env.ref('base.IDR')
        cls.company = cls.env['res.company'].create({
            'name': 'PT Maju Jaya Test',
            'currency_id': cls.currency_idr.id,
        })

        # Groups
        group_purchase_user = cls.env.ref('purchase.group_purchase_user')
        group_purchase_manager = cls.env.ref('purchase.group_purchase_manager')
        group_approver = cls.env.ref('purchase_approval_rule.group_purchase_approver')


        # Create Data Users
        user_vals_base = {
            'email': 'alwymourteza1@gmail.com',
            'company_id': cls.company.id,
            'company_ids': [(6, 0, [cls.company.id])],
        }

        cls.user_staff = cls.env['res.users'].create({
            **user_vals_base,
            'name': 'User Staff',
            'login': 'user_staff',
            'groups_id': [(6, 0, [group_purchase_user.id])],
        })
        cls.user_manager = cls.env['res.users'].create({
            **user_vals_base,
            'name': 'User Manager',
            'login': 'user_manager',
            'groups_id': [(6, 0, [group_purchase_manager.id, group_approver.id])],
        })
        cls.user_director = cls.env['res.users'].create({
            **user_vals_base,
            'name': 'User Director',
            'login': 'user_director',
            'groups_id': [(6, 0, [group_purchase_manager.id, group_approver.id])],
        })


        # Create Data Purchase Approval Rule
        cls.rule_manager = cls.env['purchase.approval.rule'].create({
            'name': 'Approval Manager Test',
            'minimum_nominal': 10000000,
            'currency_id': cls.currency_idr.id,
            'company_id': cls.company.id,
            'approver_ids': [(6, 0, [cls.user_manager.id])],
            'active': True,
        })
        cls.rule_director = cls.env['purchase.approval.rule'].create({
            'name': 'Approval Direktur Test',
            'minimum_nominal': 50000000,
            'currency_id': cls.currency_idr.id,
            'company_id': cls.company.id,
            'approver_ids': [(6, 0, [cls.user_director.id])],
            'active': True,
        })


        # Create Data Vendor & Product
        cls.vendor = cls.env['res.partner'].create({'name': 'Vendor Test'})
        cls.product = cls.env['product.product'].create({
            'name': 'Produk Test',
            'type': 'consu',
        })


    # Create PO
    def _create_po(self, amount, user=None):
        env = self.env(user=user) if user else self.env
        return env['purchase.order'].create({
            'partner_id': self.vendor.id,
            'company_id': self.company.id,
            'currency_id': self.currency_idr.id,
            'order_line': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Item Test',
                'product_qty': 1,
                'price_unit': amount,
                'taxes_id': [(5, 0, 0)],
            })],
        })


    def test_01_po_below_limit_auto_confirm(self):
        """SCENARIO 1: PO below the threshold is immediately confirmed"""
        po = self._create_po(amount=8000000, user=self.user_staff)
        
        po.button_confirm()

        self.assertEqual(
            po.state, 
            'purchase', 
            "A PO below 10 million should immediately transition to the 'purchase' state"
        )

        self.assertFalse(
            po.approval_rule_id, 
            "A PO below the minimum threshold must not be linked to any approval rule"
        )


    def test_02_po_above_limit_waiting_approval(self):
        """SCENARIO 2: PO above the threshold moves to Waiting Approval"""
        po = self._create_po(amount=15000000, user=self.user_staff)

        po.button_confirm()

        self.assertEqual(
            po.state, 
            'waiting_approval', 
            "A PO of 15 million should transition to the 'waiting_approval' state"
        )

        self.assertEqual(
            po.approval_rule_id, 
            self.rule_manager, 
            "The selected approval rule should be Approval Manager"
        )


    def test_03_select_highest_nominal_rule(self):
        """SCENARIO 3: Selection of the highest nominal rule when multiple rules match"""
        po = self._create_po(amount=60000000, user=self.user_staff)
        
        po.button_confirm()

        self.assertEqual(po.state, 'waiting_approval')

        self.assertEqual(
            po.approval_rule_id,
            self.rule_director,
            "When two rules are met, the system must select the rule with the highest minimum amount"
        )


    def test_04_non_approver_cannot_approve(self):
        """SCENARIO 4: Non-approver fails to approve (and authorized approver succeeds)"""
        po = self._create_po(amount=60000000, user=self.user_staff)

        po.button_confirm()

        with self.assertRaises(UserError):
            po.with_user(self.user_staff).action_approve()

        with self.assertRaises(UserError):
            po.with_user(self.user_manager).action_approve()

        po.with_user(self.user_director).action_approve()

        self.assertEqual(
            po.state, 
            'purchase', "The PO should be confirmed after being approved by the Director"
        )
