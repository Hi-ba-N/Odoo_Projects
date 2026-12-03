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


class MedicalQuestionnaire(models.Model):
    """Medical questions to be asked to the patients while their appointment"""
    _name = 'medical.questionnaire'
    _description = 'Medical Questionnaire'

    question_id = fields.Many2one('medical.questions',
                                  string='Questions',
                                  help="Medical question from the questionnaire")
    yes_no = fields.Selection([('yes', 'Yes'), ('no', 'No')],
                              string='Yes or No',
                              help="Patient response (Yes or No)")
    reason = fields.Text(help="Reason for the question answer")
    patient_id = fields.Many2one('res.partner',
                                 help="Patient associated with this questionnaire")
