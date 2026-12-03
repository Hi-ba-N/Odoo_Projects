# -*- coding: utf-8 -*-
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    You can modify it under the terms of the GNU LESSER
#    GENERAL PUBLIC LICENSE (LGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU LESSER GENERAL PUBLIC LICENSE (LGPL v3) for more details.
#
#    You should have received a copy of the GNU LESSER GENERAL PUBLIC LICENSE
#    (LGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestDentalPrescriptionLines(TransactionCase):
    """Test cases for dental.prescription_lines model"""

    @classmethod
    def setUpClass(cls):
        super(TestDentalPrescriptionLines, cls).setUpClass()
        # medicine.frequency uses 'medicament_frequency' as _rec_name, not 'name'
        cls.frequency = cls.env['medicine.frequency'].create({
            'medicament_frequency': 'Once a day',
        })
        cls.medicine_product = cls.env['product.template'].create({
            'name': 'Amoxicillin',
            'is_medicine': True,
            'generic_name': 'Amoxicillin',
            'dosage_strength': 500,
            'list_price': 10.0,
        })
        cls.prescription_line = cls.env['dental.prescription_lines'].new({
            'medicament_id': cls.medicine_product.id,
            'medicament_form': 'tablet',
            'quantity': 3,
            'frequency_id': cls.frequency.id,
        })

    def test_onchange_quantity(self):
        """Test _onchange_quantity updates total = price * quantity."""
        self.prescription_line._onchange_quantity()
        expected_total = self.prescription_line.price * self.prescription_line.quantity
        self.assertAlmostEqual(
            self.prescription_line.total,
            expected_total,
            msg="Total should be price × quantity after onchange."
        )
