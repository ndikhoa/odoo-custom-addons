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

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    

    team_id = fields.Many2one('dev.helpdesk.team', related='company_id.team_id', readonly=False)
    user_id = fields.Many2one('res.users', related='company_id.user_id', readonly=False)
    source_id = fields.Many2one('dev.helpdesk.source', related='company_id.source_id', readonly=False)
    draft_stage_id = fields.Many2one('dev.helpdesk.stages', 
                                             related='company_id.draft_stage_id', 
                                             string='Draft Stage', 
                                             readonly=False)
    done_stage_id = fields.Many2one('dev.helpdesk.stages', 
                                     related='company_id.done_stage_id', 
                                     string='Done Stage', 
                                     readonly=False)
    
    close_stage_id = fields.Many2one('dev.helpdesk.stages', 
                                     related='company_id.close_stage_id', 
                                     string='Close Stage', 
                                     readonly=False)
    
    cancel_stage_id = fields.Many2one('dev.helpdesk.stages', 
                                     related='company_id.cancel_stage_id', 
                                     string='Cancel Stage', 
                                     readonly=False)
               
#  __________helpdesk due reminder________   
    helpdesk_due_reminder = fields.Boolean(related='company_id.helpdesk_due_reminder', readonly=False)
    reminder_stage_ids = fields.Many2many(related='company_id.reminder_stage_ids', readonly=False, string='Reminder Stage')                             



#    ______________helpdesk multi user_____________    
    allow_multi_user = fields.Boolean(related='company_id.allow_multi_user', readonly=False)
    
    
#     ________________helpdesk   notification______________
    notification_user_id = fields.Many2one('res.users',related='company_id.notification_user_id',readonly=False)
    
    
#  _____________________helpdesk start & end time_______________    

    project_id = fields.Many2one('project.project', related='company_id.project_id', readonly=False)
    
    
#   _________________helpdesk sub ticket___________________   
    helpdesk_subticket = fields.Boolean(related='company_id.helpdesk_subticket', readonly=False)


#   ______________________dev_helpdesk_product_____________________
    manage_product = fields.Boolean(related='company_id.manage_product', readonly=False)


    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
