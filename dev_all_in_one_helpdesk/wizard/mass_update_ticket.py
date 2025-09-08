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

class mass_update_ticket(models.TransientModel):
    _name = 'dev.mass.update.ticket'
    _description = "Mass Update Tickets"
    
    update_user = fields.Boolean('Update Team/User')
    team_id = fields.Many2one('dev.helpdesk.team', string='Team')
    assing_user_id = fields.Many2one('res.users', string='Assigned To')
    
    update_category = fields.Boolean('Update Category')
    category_id = fields.Many2one('dev.helpdesk.categories', string='Category')
    sub_category_id = fields.Many2one('dev.helpdesk.categories', string='Sub Category')
    
    update_type = fields.Boolean('Update Type')
    type_id = fields.Many2one('dev.helpdesk.ticket.type', string='Ticket Type')
    
    update_source = fields.Boolean('Update Source')
    source_id = fields.Many2one('dev.helpdesk.source', string='Source')
    
    update_priority = fields.Boolean('Update Priority')
    priority = fields.Selection([('0','Low'),
                                 ('1','Medium'), 
                                 ('2','High'), 
                                 ('3','Very High')], string='Priority', default='0')
    
    def mass_update(self):
        active_ids = self._context.get('active_ids')
        ticket_ids = self.env['dev.helpdesk.ticket'].browse(active_ids)
        vals={}
        if self.update_user:
            vals.update({
                'team_id':self.team_id and self.team_id.id or False,
                'assing_user_id':self.assing_user_id and self.assing_user_id.id or False,
                'user_id':self.team_id and self.team_id.user_id and self.team_id.user_id.id or False,
            })
        if self.update_category:
            vals.update({
                'category_id':self.category_id and self.category_id.id or False,
                'sub_category_id':self.sub_category_id and self.sub_category_id.id or False,
            })
        if self.update_type:
            vals.update({
                'type_id':self.type_id and self.type_id.id or False,
            })
        if self.update_source:
            vals.update({
                'source_id':self.source_id and self.source_id.id or False,
            })
        if self.update_priority:
            vals.update({
                'priority':self.priority,
            })
        for ticket in ticket_ids:
            ticket.write(vals)
         
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
