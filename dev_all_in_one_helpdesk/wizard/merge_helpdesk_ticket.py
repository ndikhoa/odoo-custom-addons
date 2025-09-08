# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class merge_helpdesk_ticket(models.TransientModel):
    _name = 'dev.merge.helpdesk.ticket'
    _description="Merge Helpdesk Ticket"

    @api.model
    def default_get(self,fields):
        res = super(merge_helpdesk_ticket, self).default_get(fields)
        tickets = self.env[self._context.get('active_model')].browse(self._context.get('active_ids'))
        partner_ids = []
        company_ids = []
        for ticket in tickets:
            if ticket.partner_id and ticket.partner_id.id not in partner_ids:
                partner_ids.append(ticket.partner_id.id)
            if ticket.company_id.id not in company_ids:
                company_ids.append(ticket.company_id.id)
        
        if len(company_ids) > 1:
            raise ValidationError(_('Company must be same in selected tickets.'))
            
        if len(partner_ids) > 1:
            raise ValidationError(_('Customer must be same in selected tickets.'))
        if partner_ids:
            res.update({
                'partner_id':partner_ids[0],
            })
        if company_ids:
            res.update({
                'company_id':company_ids[0],
            })
        res.update({
            'ticket_ids':[(6,0, tickets.ids)]
        })
        return res
    
    ticket_name = fields.Char('Name')
    subject_id = fields.Many2one('dev.helpdesk.subject', string='Subject')
    partner_id = fields.Many2one('res.partner', string='Customer')
    team_id = fields.Many2one('dev.helpdesk.team', string='Team')
    team_leader_id = fields.Many2one('res.users', string='Team Leader')
    assing_user_id = fields.Many2one('res.users', string='Assign To')
    team_id = fields.Many2one('dev.helpdesk.team', string='Team')
    assing_user_id = fields.Many2one('res.users', string='Assigned To')
    priority = fields.Selection([('0','Low'),
                                 ('1','Medium'),
                                 ('2','High'),
                                 ('3','Very High')], string='Priority', tracking=1, default='0')
    ticket_ids = fields.Many2many('dev.helpdesk.ticket', string='Helpdesk Tickets')
    type_id = fields.Many2one('dev.helpdesk.ticket.type', string='Ticket Type')
    category_id = fields.Many2one('dev.helpdesk.categories', string='Category')
    sub_category_id = fields.Many2one('dev.helpdesk.categories', string='Sub Category')
    source_id = fields.Many2one('dev.helpdesk.source', string='Source')
    helpdesk_tag_ids = fields.Many2many('dev.helpdesk.tags', string='Tags')
    company_id = fields.Many2one('res.company', string='Company')
    ticket_action = fields.Selection([('do_nothing','Do Nothing'),
                                      ('close_ticket','Close Ticket'),
                                      ('done_ticket','Done Ticket'),
                                      ('cancel_ticket','Cancel Ticket')], string='Merge Action', default='cancel_ticket')

    @api.onchange('team_id')
    def onchange_team_id(self):
        if self.team_id:
            self.team_leader_id = self.team_id.user_id and self.team_id.user_id.id or False
            
    def action_merge_ticket(self):
        desc = ''''''
        for ticket in self.ticket_ids:
            if ticket.notes:
                desc = desc + ticket.notes + '\n\n\n'
        vals = {
            'name':self.ticket_name,
            'subject_id':self.subject_id and self.subject_id.id or False,
            'partner_id':self.partner_id and self.partner_id.id or False,
            'email':self.partner_id.email or '',
            'phone':self.partner_id.phone or '',
            'type_id':self.type_id and self.type_id.id or False,
            'category_id':self.category_id and self.category_id.id or False,
            'sub_category_id':self.sub_category_id and self.sub_category_id.id or False,
            'source_id':self.source_id and self.source_id.id or False,
            'helpdesk_tag_ids':[(6,0, self.helpdesk_tag_ids.ids or [])],
            'team_id':self.team_id and self.team_id.id or False,
            'user_id':self.team_leader_id and self.team_leader_id.id or False,
            'assing_user_id':self.assing_user_id and self.assing_user_id.id or False,
            'priority':self.priority,
            'notes':desc or '',
        }
        ticket_id =self.env['dev.helpdesk.ticket'].create(vals)
        stage_id = False
        if self.ticket_action == 'do_nothing':
            stage_id = False
        elif self.ticket_action == 'close_ticket':
            stage_id = self.company_id.close_stage_id
        elif self.ticket_action == 'done_ticket':
            stage_id = self.company_id.done_stage_id
        elif self.ticket_action == 'cancel_ticket':
            stage_id = self.company_id.cancel_stage_id

        if ticket_id:
            for ticket in self.ticket_ids:
                ticket.ticket_id= ticket_id and ticket_id.id
                if stage_id:
                    ticket.stage_id = stage_id.id
                    ticket.onchange_stage()
                    
            action = self.env["ir.actions.actions"]._for_xml_id("dev_all_in_one_helpdesk.action_tickets_view")
            form_view = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = ticket_id.id
            return action
         
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
