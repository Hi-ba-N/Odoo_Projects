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
import json
from datetime import date
from odoo.exceptions import UserError
from odoo import _, fields
from odoo.http import Controller, request, route


class DentalClinic(Controller):
    """Controller for a dental clinic website that allows users to view clinic
    details and schedule appointments online."""

    @route('/dental_doctor', type='http', auth='public', website=True)
    def dental_clinic(self):
        """Renders the dental clinic page with patient, specialist, and doctor
        information.
        Retrieves the current user's partner record as the patient, fetches all
        dental.specialist records, and all hr.employee records to pass to the
        appointment form template.
        """
        is_public_user = request.env.user._is_public()
        patient_id = request.env.user.partner_id.sudo()
        specialised_id = request.env['dental.specialist'].sudo().search([])
        specialised_json = json.dumps([{'id': r.id, 'name': r.name} for r in specialised_id])
        doctor_id = request.env['hr.employee'].sudo().search([('is_dental_doctor', '=', True)])
        return request.render(
            'dental_clinical_management.website_dental_template',
            {
                'patient_id': patient_id,
                'is_public_user': is_public_user,
                'specialised_json': specialised_json,
                'doctor_id': doctor_id,
            }
        )

    @route('/create/appointment', type='http', auth='public', methods=['POST'], website=True)
    def create_appointment(self, **kw):
        """Create a new appointment submitted from the website form.
        Raises UserError if no time shift is selected, otherwise creates the
        dental.appointment record and redirects to the success page.
        """
        if not kw.get('time_shift') or not str(kw.get('time_shift')).isdigit():
            raise UserError(_('Doctor does not have an available appointment slot.'))
        if not kw.get('doctor') or not str(kw.get('doctor')).isdigit():
            raise UserError(_('Please select a valid doctor.'))
        if not kw.get('date'):
            raise UserError(_('Please select an appointment date.'))

        doctor = request.env['hr.employee'].sudo().browse(int(kw.get('doctor')))
        if not doctor.exists() or not doctor.is_dental_doctor:
            raise UserError(_('Selected doctor does not exist.'))
        shift = request.env['dental.time.shift'].sudo().browse(int(kw.get('time_shift')))
        if not shift.exists():
            raise UserError(_('Selected time shift does not exist.'))
        specialist_id = False
        if kw.get('specialization') and str(kw.get('specialization')).isdigit():
            specialist = request.env['dental.specialist'].sudo().browse(int(kw.get('specialization')))
            if not specialist.exists():
                raise UserError(_('Selected specialisation does not exist.'))
            specialist_id = specialist.id

        patient_id = kw.get('patient')
        if patient_id:
            if not str(patient_id).isdigit() or not request.env['res.partner'].sudo().browse(int(patient_id)).exists():
                raise UserError(_('Selected patient does not exist.'))
        if not patient_id:
            patient_name = kw.get('patient_name')
            if not patient_name:
                raise UserError(_('Please enter patient name.'))
            partner_vals = {
                'name': patient_name,
                'phone': kw.get('phone'),
                'is_patient': True,
                'company_type': 'person',
            }
            age = kw.get('age')
            if age and str(age).isdigit() and int(age) > 0:
                today = fields.Date.today()
                try:
                    partner_vals['dob'] = date(today.year - int(age), today.month, today.day)
                except ValueError:
                    partner_vals['dob'] = date(today.year - int(age), today.month, 28)
            partner = request.env['res.partner'].sudo().create(partner_vals)
            patient_id = partner.id

        patient_appointment = request.env['dental.appointment'].sudo().create({
            'patient_id': int(patient_id),
            'patient_phone': kw.get('phone'),
            'patient_age': kw.get('age') or 0,
            'specialist_id': specialist_id,
            'doctor_id': doctor.id,
            'shift_id': shift.id,
            'date': kw.get('date'),
            'reason': kw.get('reason'),
        })
        return request.redirect(
            f'/success_appointment?token={patient_appointment.token_no}&appointment_id={patient_appointment.id}'
        )

    @route('/success_appointment', type='http', auth='public', website=True)
    def success_appointment(self, **kwargs):
        """Render the success page after a new appointment is created."""
        return request.render(
            'dental_clinical_management.website_rental_success_template',
            {'appt_data': kwargs}
        )

    @route('/dental_clinic/appointment_card/<int:appointment_id>',
           type='http', auth='public', website=True)
    def appointment_card(self, appointment_id, token=None):
        """Generate and return the appointment card PDF for a patient.
        The ``appointment_id`` URL segment is the record ID.
        """
        appointment = request.env['dental.appointment'].sudo().browse(appointment_id)
        if not appointment.exists():
            return request.not_found()
        user = request.env.user
        is_staff = user.has_group('dental_clinical_management.group_dental_doctor')
        is_owner = not user._is_public() and appointment.patient_id == user.partner_id
        has_valid_token = token is not None and str(token) == str(appointment.token_no)
        if not (is_staff or is_owner or has_valid_token):
            return request.not_found()
        report_service = request.env['ir.actions.report']
        pdf_content, _ = report_service.sudo()._render_qweb_pdf(
            'dental_clinical_management.action_appointment_card',
            res_ids=[appointment.id],
        )
        pdf_http_headers = [
            ('Content-Type', 'application/pdf'),
            ('Content-Length', len(pdf_content)),
            ('Content-Disposition',
             f'inline; filename="appointment_{appointment.token_no}.pdf"'),
        ]
        return request.make_response(pdf_content, headers=pdf_http_headers)


    @route('/patient_details', type='jsonrpc', auth='public', website=True)
    def get_patient_details(self, patient_id):
        """Return phone and age for the given partner ID.
        Args:
            patient_id (int): res.partner record ID.
        Returns:
            list[dict]: One-element list with ``phone`` and ``patient_age``.
        """
        patient = request.env['res.partner'].sudo().browse(int(patient_id))
        if not patient.exists():
            return []
        return patient.read(fields=['phone', 'patient_age'])

    @route('/specialised_doctors', type='jsonrpc', auth='public', website=True)
    def get_specialised_doctors(self, specialised_id):
        """Return the list of doctors filtered by specialisation ID.
        Args:
            specialised_id (int | str): dental.specialist record ID, or empty
                string to return all doctors.
        Returns:
            list[dict]: Each dict contains ``id`` and ``name``.
        """
        domain = [('is_dental_doctor', '=', True)]
        if specialised_id and str(specialised_id).isdigit():
            domain.append(('specialised_in_id', '=', int(specialised_id)))
        doctors = request.env['hr.employee'].sudo().search_read(
            domain, ['name']
        )
        return doctors

    @route('/doctors_shifts', type='jsonrpc', auth='public', website=True)
    def get_doctors_shifts(self, doctor_id):
        """Return available time shifts for the given doctor.
        Args:
            doctor_id (int | str): hr.employee record ID.
        Returns:
            list[dict]: Each dict contains ``id`` and ``name`` of the shift.
        """
        if not doctor_id or not str(doctor_id).isdigit():
            return []
        doctor = request.env['hr.employee'].sudo().browse(int(doctor_id))
        if not doctor.exists():
            return []
        return [{'id': rec.id, 'name': rec.name} for rec in doctor.time_shift_ids]

    @route('/all_doctors', type='http', auth='public', website=True)
    def get_all_doctors(self):
        """Render a page that lists all available doctors."""
        doctor_id = request.env['hr.employee'].sudo().search([('is_dental_doctor', '=', True)])
        return request.render(
            'dental_clinical_management.website_all_doctors',
            {'doctor_ids': doctor_id}
        )
