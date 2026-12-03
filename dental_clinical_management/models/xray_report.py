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
from odoo import fields, models


class XRayReport(models.Model):
    """To add the x-ray report of the patients"""
    _name = 'xray.report'
    _description = 'X-Ray Report'

    patient_id = fields.Many2one('res.partner',
                                 required=True,
                                 help="Patient associated with the X-ray report")
    report_date = fields.Date(default=lambda self: fields.Date.context_today(self),
                              required=True,
                              help="Date the X-ray report was added")
    report_file = fields.Binary(required=True,
                                help="X-ray report PDF file")
    file_name = fields.Char(help="Name of the uploaded file")
    description = fields.Text(help="Description of the X-ray report")
