# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#s
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import fields, models,api,_
from odoo.exceptions import ValidationError

class account_move(models.Model):
    _inherit = 'account.move'
    
    invoice_ticket_count = fields.Integer(string='Invoice Ticket Count', compute='_compute_inv_ticket_count')
    invoice_ticket_id = fields.Many2one('dev.helpdesk.ticket', string='Invoice Ticket')
    
    
    def _compute_inv_ticket_count(self):
        for order in self:
            inv_ticket_ids = self.env['dev.helpdesk.ticket'].search([('invoice_id','=',self.id)])
            order.invoice_ticket_count = len(inv_ticket_ids)

    @api.model
    def create(self,vals):
        inv_id = super(account_move,self).create(vals)
        if inv_id.invoice_ticket_id:
            attachment_ids = self.env['ir.attachment'].search([('res_id','=',inv_id.invoice_ticket_id.id),
                                                               ('res_model','=','dev.helpdesk.ticket')])
            if attachment_ids:
                for att in attachment_ids:
                    att.copy({'res_model': 'account.move','res_id':inv_id.id})
        return inv_id          
    
    
    def get_product_lines(self,order_line):
        product_lines = []
        for line in order_line:
            vals={
                'product_id':line.product_id and line.product_id.id or False,
                'name':line.name or '',
                'uom_id':line.product_uom_id and line.product_uom_id.id or False,
                'quantity':line.quantity or 1,
            }
            product_lines.append((0,0, vals))
        return product_lines
        
    def create_invoice_ticket(self):
        for data in self:
            return {
                'name': _('Ticket'),
                'view_mode': 'form',
                'res_model': 'dev.helpdesk.ticket',
                'view_id': self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id,
                'type': 'ir.actions.act_window',
                'context': {
                            'default_partner_id': self.partner_id and self.partner_id.id or False,
                            'default_invoice_ticket_flag': True,
                            'default_invoice_id': self.id,
                            'default_product_lines' : self.get_product_lines(self.invoice_line_ids),
                            },
                'target': 'new'
            }
#            
    def action_view_inv_ticket(self):
        action = self.env.ref('dev_all_in_one_helpdesk.action_tickets_view').read()[0]
        invoice_ids = self.env['dev.helpdesk.ticket'].search([('invoice_id','=',self.id)])
        if len(invoice_ids) > 1:
            action['domain'] = [('id', 'in', invoice_ids.ids)]
        elif invoice_ids:
            action['views'] = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            action['res_id'] = invoice_ids.id
        return action
            
#    
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
