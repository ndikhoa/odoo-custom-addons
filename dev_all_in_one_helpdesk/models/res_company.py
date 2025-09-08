# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import models, fields
from datetime import datetime

class Company(models.Model):
    _inherit = 'res.company'

    team_id = fields.Many2one('dev.helpdesk.team')
    user_id = fields.Many2one('res.users')
    source_id = fields.Many2one('dev.helpdesk.source')
    draft_stage_id = fields.Many2one('dev.helpdesk.stages', string='Draft Stage')
    done_stage_id = fields.Many2one('dev.helpdesk.stages', string='Done Stage')
    close_stage_id = fields.Many2one('dev.helpdesk.stages', string='Close Stage')
    cancel_stage_id = fields.Many2one('dev.helpdesk.stages', string='Cancel Stage')
    
    
    
#  __________helpdesk due reminder________

    helpdesk_due_reminder = fields.Boolean('Helpdesk Due Reminder')
    reminder_stage_ids = fields.Many2many('dev.helpdesk.stages',string='Reminder Stage')
    
    def send_helpdesk_due_reminder(self):
        company_ids = self.env['res.company'].sudo().search([('helpdesk_due_reminder', '=', True)])
        for company in company_ids:
            today_date = datetime.now().date()
            ticket_ids = self.env['dev.helpdesk.ticket'].search([('due_date','=',today_date),
                                                                 ('company_id','=',company.id),
                                                                 ('stage_id','in',company.reminder_stage_ids.ids)])
            for ticket in ticket_ids:
                if ticket.assing_user_id:
                    template_id = self.env.ref('dev_all_in_one_helpdesk.dev_helpdesk_tickit_reminder_template')
                    template_id.send_mail(ticket.id, force_send=True)
                
        return True



#   _____________helpdesk multi user ___________
    allow_multi_user = fields.Boolean('Assign multi users')
    
    
#     ________________helpdesk   notification______________    

    notification_user_id = fields.Many2one('res.users',string='Notification User')
    
    
    
#  __________________________helpdesk start & end time___________________    
    project_id = fields.Many2one('project.project')
    
    
    
#   ___________________helpdesk sub ticket_____________________    
    helpdesk_subticket = fields.Boolean('Sub Tickets')
    
    
#   ___________________________dev_helpdesk_product______________________________ 
    manage_product = fields.Boolean('Manage Product')
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
