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

class res_partner(models.Model):
    _inherit = 'res.partner'
    
    ticket_count = fields.Integer('Ticket Count', compute='get_ticket_count')
    
    def get_ticket_count(self):
        for partner in self:
            ticket_ids = self.env['dev.helpdesk.ticket'].search([('partner_id','=',partner.id)])
            partner.ticket_count = len(ticket_ids)
    
    def action_view_tickets(self):
        ticket_ids = self.env['dev.helpdesk.ticket'].search([('partner_id','=',self.id)])
        action = self.env["ir.actions.actions"]._for_xml_id("dev_all_in_one_helpdesk.action_tickets_view")
        if len(ticket_ids) > 1:
            action['domain'] = [('id', 'in', ticket_ids.ids)]
        elif len(ticket_ids) == 1:
            form_view = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = ticket_ids.id
        else:
            action = {'type': 'ir.actions.act_window_close'}

        context = {
            'default_partner_id': self.id,
        }
        action['context'] = context
        return action

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
