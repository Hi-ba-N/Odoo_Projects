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
from datetime import date
from odoo.tests import tagged
from odoo.tests.common import HttpCase


@tagged('post_install', '-at_install')
class TestDentalClinicController(HttpCase):
    """Test cases for the DentalClinic controller (dental_clinic.py)"""

    @classmethod
    def setUpClass(cls):
        super(TestDentalClinicController, cls).setUpClass()
        cls.specialist = cls.env['dental.specialist'].create({
            'name': 'Orthodontics',
        })
        cls.time_shift = cls.env['dental.time.shift'].create({
            'shift_type': 'morning',
            'start_time': 9.0,
            'end_time': 13.0,
        })
        cls.doctor = cls.env['hr.employee'].create({
            'name': 'Dr. Controller Test',
            'dob': date(1978, 5, 10),
            'specialised_in_id': cls.specialist.id,
            'time_shift_ids': [(4, cls.time_shift.id)],
        })
        cls.patient = cls.env['res.partner'].create({
            'name': 'Portal Patient',
        })
        cls.env.cr.flush()

    def test_dental_clinic_page(self):
        """Test GET /dental_doctor returns 200 OK."""
        response = self.url_open('/dental_doctor')
        self.assertEqual(response.status_code, 200,
                         "The dental clinic page should return 200.")

    def test_success_appointment_page(self):
        """Test GET /success_appointment with required token query param returns 200."""
        # The template uses token['token'] so we must pass token as query param
        response = self.url_open('/success_appointment?token=1&appointment_id=1')
        self.assertEqual(response.status_code, 200,
                         "Success appointment page should return 200 when token is provided.")

    def test_all_doctors_page(self):
        """Test GET /all_doctors returns 200 OK."""
        response = self.url_open('/all_doctors')
        self.assertEqual(response.status_code, 200,
                         "All doctors page should return 200.")

    def test_get_patient_details(self):
        """Test /patient_details JSON-RPC endpoint returns patient data."""
        result = self.make_jsonrpc_request(
            '/patient_details',
            params={'patient_id': self.patient.id},
        )
        self.assertIsInstance(result, list)

    def test_get_specialised_doctors(self):
        """Test /specialised_doctors JSON-RPC endpoint returns doctors by specialist."""
        result = self.make_jsonrpc_request(
            '/specialised_doctors',
            params={'specialised_id': self.specialist.id},
        )
        self.assertIsInstance(result, list)

    def test_get_doctors_shifts(self):
        """Test /doctors_shifts JSON-RPC endpoint returns shifts for a doctor."""
        result = self.make_jsonrpc_request(
            '/doctors_shifts',
            params={'doctor_id': self.doctor.id},
        )
        self.assertIsInstance(result, list)
