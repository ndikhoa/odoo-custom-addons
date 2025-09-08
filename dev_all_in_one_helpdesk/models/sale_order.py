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

class sale_order(models.Model):
    _inherit = 'sale.order'
    
    sale_ticket_count = fields.Integer(string='Sale Ticket Count', compute='_compute_sale_ticket_count')
    sale_ticket_id = fields.Many2one('dev.helpdesk.ticket', string='Sale Ticket')
    
    
    def _compute_sale_ticket_count(self):
        for order in self:
            sale_ticket_ids = self.env['dev.helpdesk.ticket'].search([('sale_id','=',self.id)])
            order.sale_ticket_count = len(sale_ticket_ids)

    @api.model
    def create(self,vals):
        sale_id = super(sale_order,self).create(vals)
        if sale_id.sale_ticket_id:
            attachment_ids = self.env['ir.attachment'].search([('res_id','=',sale_id.sale_ticket_id.id),
                                                               ('res_model','=','dev.helpdesk.ticket')])
            if attachment_ids:
                for att in attachment_ids:
                    att.copy({'res_model': 'sale.order','res_id':sale_id.id})
        return sale_id   
    
    
    @api.onchange('sale_order_template_id')
    def _onchange_sale_order_template_id(self):
        res = super(sale_order, self)._onchange_sale_order_template_id()
        if self._context.get('default_order_line'):
            self.order_line = self._context.get('default_order_line')
        return res
        
        
    def get_product_lines(self,order_line):
        pro_lines = []
        for line in order_line:
            print("line========",line)
            vals={
                'product_id':line.product_id and line.product_id.id or False,
                'name':line.name or '',
                'uom_id':line.product_uom and line.product_uom.id or False,
                'quantity':line.product_uom_qty or 1,
            }
            print("vals=========",vals)
            pro_lines.append((0,0, vals))
        return pro_lines
        
    def create_sale_ticket(self):
        for data in self:
            return {
                'name': _('Ticket'),
                'view_mode': 'form',
                'res_model': 'dev.helpdesk.ticket',
                'view_id': self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id,
                'type': 'ir.actions.act_window',
                'context': {
                            'default_partner_id': self.partner_id and self.partner_id.id or False,
                            'default_sale_ticket_flag': True,
                            'default_sale_id': self.id,
                            'default_product_lines' : self.get_product_lines(self.order_line)
                            },
                'target': 'new'
            }


    def action_view_sale_ticket(self):
        action = self.env.ref('dev_all_in_one_helpdesk.action_tickets_view').read()[0]
        sale_ids = self.env['dev.helpdesk.ticket'].search([('sale_id','=',self.id)])
        if len(sale_ids) > 1:
            action['domain'] = [('id', 'in', sale_ids.ids)]
        elif sale_ids:
            action['views'] = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            action['res_id'] = sale_ids.id
        return action
            
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
