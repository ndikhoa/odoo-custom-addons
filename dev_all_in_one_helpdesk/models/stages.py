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

class Stages(models.Model):
    _name = 'dev.helpdesk.stages'
    _description = 'Stages'
    _order = "sequence, name, id"
    
    

    name = fields.Char('Name')
    sequence = fields.Integer('Sequence', default=10, help="Used to order stages. Lower is better.")
    next_stage_id = fields.Many2one('dev.helpdesk.stages', 'Next Stage')
    mail_template_id = fields.Many2one('mail.template', 'Mail Template')
    group_ids = fields.Many2many('res.groups', 'groups')
    is_button_cancel = fields.Boolean('IS Cancel Button Visible?', default= False)
    is_button_resolve = fields.Boolean('IS Resolve Button Visible?', default=False)
    rating_template_id = fields.Many2one('mail.template', string='Rating Template')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
