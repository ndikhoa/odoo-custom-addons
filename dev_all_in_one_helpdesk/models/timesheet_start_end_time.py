# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import models, fields, api,_
from odoo.exceptions import ValidationError


class TimesheetHoursCount(models.Model):
    _inherit = 'account.analytic.line'

    start_date = fields.Datetime(string="Start Date", copy=False) 
    end_date = fields.Datetime(string="End Date", copy=False)
    ticket_id = fields.Many2one('dev.helpdesk.ticket',string="Helpdesk Ticket")
    
    
        
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
