# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import fields, models,api,_
from odoo.exceptions import ValidationError

class Users(models.Model):
    _inherit = 'res.users'
    

    team_id = fields.Many2one('dev.helpdesk.team')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
