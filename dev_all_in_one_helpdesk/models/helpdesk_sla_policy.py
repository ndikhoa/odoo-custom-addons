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

class dev_helpdesk_sla(models.Model):
    _name = 'dev.helpdesk.sla'
    _description = 'Helpdesk SLA Policy'
    
    name = fields.Char('Name', required="1")
    team_id = fields.Many2one('dev.helpdesk.team', string='Team', required="1")
    company_id = fields.Many2one('res.company', string='Company', default=lambda self:self.env.company)
    priority = fields.Selection([('0','Low'),('1','Medium'),('2','High'),('3','Very High')], default='0', string='Priority')
    ticket_type_id = fields.Many2one('dev.helpdesk.ticket.type', string='Ticket Type')
    target_type = fields.Selection([('stage','Reaching Stage'),('assigning','Assigning Ticket')], default='stage', string='Target Type')
    stage_id = fields.Many2one('dev.helpdesk.stages', string='Reaching Stage')
    time_days = fields.Integer('Days')
    time_hours = fields.Integer('Hours')
    time_minutes = fields.Integer('Minutes')
    desc = fields.Text('Description')
    active = fields.Boolean('Active', default=True)
    tag_ids = fields.Many2many('dev.helpdesk.tags', string='Tags')
    exclude_stage_ids = fields.Many2many('dev.helpdesk.stages')
    ticket_count = fields.Integer('Tickets', compute='get_tickets_count')
    
    def get_tickets_count(self):
        for sla in self:
            ticket_ids = self.env['dev.helpdesk.ticket'].sudo().search([('sla_ids','in',[sla.id])])
            sla.ticket_count = len(ticket_ids)
    
    def action_view_ticket(self):
        ticket_ids = self.env['dev.helpdesk.ticket'].sudo().search([('sla_ids','in',[self.id])])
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

        action['context'] = {}
        return action
    
    

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
