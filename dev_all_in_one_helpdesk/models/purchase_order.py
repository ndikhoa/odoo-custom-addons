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

class purchase_order(models.Model):
    _inherit = 'purchase.order'
    
    purchase_ticket_count = fields.Integer(string='Purchase Ticket Count', compute='_compute_purchase_ticket_count')
    purchase_ticket_id = fields.Many2one('dev.helpdesk.ticket', string='Purchase Ticket')
    
    
    def _compute_purchase_ticket_count(self):
        for order in self:
            purchase_ticket_ids = self.env['dev.helpdesk.ticket'].search([('purchase_id','=',self.id)])
            order.purchase_ticket_count = len(purchase_ticket_ids)

    @api.model
    def create(self,vals):
        purchase_id = super(purchase_order,self).create(vals)
        if purchase_id.purchase_ticket_id:
            attachment_ids = self.env['ir.attachment'].search([('res_id','=',purchase_id.purchase_ticket_id.id),
                                                               ('res_model','=','dev.helpdesk.ticket')])
            if attachment_ids:
                for att in attachment_ids:
                    att.copy({'res_model': 'purchase.order','res_id':purchase_id.id})
        return purchase_id       
    
    def get_product_lines(self,order_line):
        product_lines = []
        for line in order_line:
            vals={
                'product_id':line.product_id and line.product_id.id or False,
                'name':line.name or '',
                'quantity':line.product_qty,
                'uom_id':line.product_uom and line.product_uom.id or False,
            }
            product_lines.append((0,0, vals))
        return product_lines
        
    def create_purchase_ticket(self):
        for data in self:
            return {
                'name': _('Ticket'),
                'view_mode': 'form',
                'res_model': 'dev.helpdesk.ticket',
                'view_id': self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id,
                'type': 'ir.actions.act_window',
                'context': {
                            'default_partner_id': self.partner_id and self.partner_id.id or False,
                            'default_purchase_ticket_flag': True,
                            'default_purchase_id': self.id,
                            'default_product_lines' : self.get_product_lines(self.order_line),
                            },
                'target': 'new'
            }
#            
    def action_view_purchase_ticket(self):
        action = self.env.ref('dev_all_in_one_helpdesk.action_tickets_view').read()[0]
        purchase_ids = self.env['dev.helpdesk.ticket'].search([('purchase_id','=',self.id)])
        if len(purchase_ids) > 1:
            action['domain'] = [('id', 'in', purchase_ids.ids)]
        elif purchase_ids:
            action['views'] = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            action['res_id'] = purchase_ids.id
        return action
            
#    
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
