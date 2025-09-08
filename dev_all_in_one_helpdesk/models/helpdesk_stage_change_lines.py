# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
from datetime import datetime


class helpdesk_stage_change_lines(models.Model):
    _name = 'dev.stage.change.lines'
    _description = 'Stage Change Lines'
    _order = 'ticket_id desc'
    
    ticket_id = fields.Many2one('dev.helpdesk.ticket', string='Ticket')
    stage_id = fields.Many2one('dev.helpdesk.stages', string='Stage')
    date_in = fields.Datetime('Date In')
    date_in_by = fields.Many2one('res.users', string='In By')
    date_out = fields.Datetime('Date Out')
    date_out_by = fields.Many2one('res.users', string='Out By')
    day_diff = fields.Float('Day Diff', compute='get_diff_time', store=True)
    time_diff = fields.Float('Time Diff', compute='get_diff_time', store=True)
    total_time_diff = fields.Float('Total Time Diff', compute='get_diff_time', store=True)
    
    @api.depends('date_in','date_out')
    def get_diff_time(self):
        for line in self:
            line.day_diff = 0
            line.time_diff = 0
            line.total_time_diff = 0
            day = 0
            hour_min = 0
            if line.date_in and line.date_out:
                print('--==========-call------')
                dd = line.date_out - line.date_in
                minutes = dd.total_seconds() / 60
                hours =minutes / 60
                line.total_time_diff = hours
                day = int(hours / 24)
                day_hour = day * 24
                hours = hours - day_hour
                line.day_diff = day
                print('--==========-day_diff------',line.day_diff)
                line.time_diff = hours
    
    
    
    
            
            
    
    

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
