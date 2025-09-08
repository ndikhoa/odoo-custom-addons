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

class Team(models.Model):
    _name = 'dev.helpdesk.team'
    _description = 'Helpdesk Team'
    
    

    name = fields.Char('Name')
    user_id = fields.Many2one('res.users','Team Leader')
    team_id = fields.Many2one('dev.helpdesk.team')
    member_ids = fields.One2many('res.users','team_id')
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.user.company_id)
    color = fields.Integer('Color')
    resource_calendar_id = fields.Many2one('resource.calendar', string='Working Hour')
    total_assing_ticket = fields.Integer('Assined Ticket', compute='_get_assign_ticket')
    total_unassing_ticket = fields.Integer('Unassined Ticket', compute='_get_assign_ticket')
    open_ticket = fields.Integer('Open Ticket', compute='_get_open_ticket')
    

    def _get_open_ticket(self):
        for team in self:
            done_stage_id = self.company_id.done_stage_id and self.company_id.done_stage_id.id or False
            close_stage_id = self.company_id.close_stage_id and self.company_id.close_stage_id.id or False
            cancel_stage_id = self.company_id.cancel_stage_id and self.company_id.cancel_stage_id.id or False
            all_stages = []
            if self.company_id.done_stage_id:
                all_stages.append(self.company_id.done_stage_id.id)
            if self.company_id.close_stage_id:
                all_stages.append(self.company_id.close_stage_id.id)
            if self.company_id.cancel_stage_id:
                all_stages.append(self.company_id.cancel_stage_id.id)
            open_ticket_ids = self.env['dev.helpdesk.ticket'].search([('stage_id','not in',all_stages),('team_id','=',team.id)])
            team.open_ticket = len(open_ticket_ids)
    
    def _get_assign_ticket(self):
        for team in self:
            assign_ticket_ids = self.env['dev.helpdesk.ticket'].search([('team_id','=',team.id),('assing_user_id','!=',False)])
            unassign_ticket_ids = self.env['dev.helpdesk.ticket'].search([('team_id','=',team.id),('assing_user_id','=',False)])
            team.total_assing_ticket = len(assign_ticket_ids)
            team.total_unassing_ticket = len(unassign_ticket_ids)
            
            
    
    def _get_related_action(self, action_xmlid):
        action = self.env.ref(action_xmlid).read()[0]
        return action

    def get_view_all_team_ticket(self):
        ticket_ids = self.env['dev.helpdesk.ticket'].search([('team_id','=',self.id)])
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
            'default_team_id': self.id,
            'default_user_id':self.user_id and self.user_id.id or False
        }
        action['context'] = context
        return action
    
    def action_view_assing_tickets(self):
        ticket_ids = self.env['dev.helpdesk.ticket'].search([('team_id','=',self.id),('assing_user_id','!=',False)])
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
            'default_team_id': self.id,
            'default_user_id':self.user_id and self.user_id.id or False
        }
        action['context'] = context
        return action
        
    def action_view_unassing_tickets(self):
        ticket_ids = self.env['dev.helpdesk.ticket'].search([('team_id','=',self.id),('assing_user_id','=',False)])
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
            'default_team_id': self.id,
            'default_user_id':self.user_id and self.user_id.id or False
        }
        action['context'] = context
        return action
        
    def action_view_open_tickets(self):
        done_stage_id = self.company_id.done_stage_id and self.company_id.done_stage_id.id or False
        close_stage_id = self.company_id.close_stage_id and self.company_id.close_stage_id.id or False
        cancel_stage_id = self.company_id.cancel_stage_id and self.company_id.cancel_stage_id.id or False
        all_stages = []
        if self.company_id.done_stage_id:
            all_stages.append(self.company_id.done_stage_id.id)
        if self.company_id.close_stage_id:
            all_stages.append(self.company_id.close_stage_id.id)
        if self.company_id.cancel_stage_id:
            all_stages.append(self.company_id.cancel_stage_id.id)
        open_ticket_ids = self.env['dev.helpdesk.ticket'].search([('stage_id','not in',all_stages),('team_id','=',self.id)])
        action = self.env["ir.actions.actions"]._for_xml_id("dev_all_in_one_helpdesk.action_tickets_view")
        if len(open_ticket_ids) > 1:
            action['domain'] = [('id', 'in', open_ticket_ids.ids)]
        elif len(open_ticket_ids) == 1:
            form_view = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = open_ticket_ids.id
        else:
            action = {'type': 'ir.actions.act_window_close'}
        context = {
            'default_team_id': self.id,
            'default_user_id':self.user_id and self.user_id.id or False
        }
        action['context'] = context
        return action
             
    
    
    def create_new_ticket(self):
        ctx = self._context.copy()
        ctx.update({'default_team_id_id': self.id,'default_user_id':self.user_id and self.user_id.id or False})
        view_id = self.env.ref("dev_all_in_one_helpdesk.form_ticket_view").id
        return {
            'name': _('Create Ticket'),
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'dev.helpdesk.ticket',
            'view_id': view_id,
            'context': ctx,
        }
    
    def open_related_invoices(self):
        invoice_ids = []
        sale_orders = self.env['sale.order'].search(
            [('user_id', '=', self.id)])
        if sale_orders:
            for order in sale_orders:
                if order.invoice_ids:
                    for invoice in order.invoice_ids:
                        invoice_ids.append(invoice.id)
        form_id = self.env.ref("account.view_move_form").id
        tree_id = self.env.ref("account.view_invoice_tree").id
        return {
            'name': 'Customer Invoices',
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'list, form',
            'res_model': 'account.move',
            'views': [(tree_id, 'list'),
                      (form_id, 'form')],
            'target': 'current',
            'domain': [('id', 'in', invoice_ids)]
        }

    def open_related_pickings(self):
        picking_ids = []
        sale_orders = self.env['sale.order'].search([('user_id', '=', self.id)])
        if sale_orders:
            for order in sale_orders:
                if order.picking_ids:
                    for picking in order.picking_ids:
                        picking_ids.append(picking.id)
        form_id = self.env.ref("stock.view_picking_form").id
        tree_id = self.env.ref("stock.vpicktree").id
        return {
            'name': 'Delivery Orders',
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'list, form',
            'res_model': 'stock.picking',
            'views': [(tree_id, 'list'),
                      (form_id, 'form')],
            'target': 'current',
            'domain': [('id', 'in', picking_ids)]
        }
    
    
class Members(models.Model):
    _inherit = 'res.users'
    _description = 'Members'
    
    
    team_id = fields.Many2one('dev.helpdesk.team')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
