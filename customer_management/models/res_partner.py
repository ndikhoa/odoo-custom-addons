# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Thông tin công nợ
    credit_limit = fields.Monetary(
        string='Hạn mức công nợ',
        currency_field='currency_id',
        default=0.0,
        help="Hạn mức công nợ tối đa cho khách hàng này"
    )
    
    current_debt = fields.Monetary(
        string='Công nợ hiện tại',
        currency_field='currency_id',
        compute='_compute_current_debt',
        store=True,
        help="Tổng công nợ hiện tại của khách hàng"
    )
    
    available_credit = fields.Monetary(
        string='Hạn mức còn lại',
        currency_field='currency_id',
        compute='_compute_available_credit',
        help="Hạn mức công nợ còn có thể sử dụng"
    )
    
    credit_status = fields.Selection([
        ('good', 'Tốt'),
        ('warning', 'Cảnh báo'),
        ('blocked', 'Bị chặn'),
    ], string='Trạng thái công nợ', compute='_compute_credit_status', store=True)
    
    credit_history_ids = fields.One2many(
        'credit.history', 
        'partner_id', 
        string='Lịch sử công nợ'
    )
    
    # Override currency_id để đảm bảo có currency
    currency_id = fields.Many2one(
        'res.currency', 
        string='Tiền tệ',
        default=lambda self: self.env.company.currency_id
    )

    @api.depends('credit_limit', 'current_debt')
    def _compute_available_credit(self):
        """Tính hạn mức còn lại"""
        for partner in self:
            partner.available_credit = partner.credit_limit - partner.current_debt

    @api.depends('current_debt', 'credit_limit')
    def _compute_credit_status(self):
        """Tính trạng thái công nợ"""
        for partner in self:
            if partner.current_debt <= 0:
                partner.credit_status = 'good'
            elif partner.current_debt >= partner.credit_limit:
                partner.credit_status = 'blocked'
            elif partner.current_debt >= partner.credit_limit * 0.8:  # 80% hạn mức
                partner.credit_status = 'warning'
            else:
                partner.credit_status = 'good'

    @api.depends('child_ids.current_debt')
    def _compute_current_debt(self):
        """Tính tổng công nợ hiện tại từ các hóa đơn chưa thanh toán"""
        for partner in self:
            # Lấy tất cả invoice chưa thanh toán hết của khách hàng
            domain = [
                ('partner_id', 'child_of', partner.id),
                ('move_type', 'in', ['out_invoice', 'out_refund']),
                ('state', '=', 'posted'),
                ('payment_state', 'in', ['not_paid', 'partial'])
            ]
            
            invoices = self.env['account.move'].search(domain)
            total_debt = 0.0
            
            for invoice in invoices:
                if invoice.move_type == 'out_invoice':
                    total_debt += invoice.amount_residual
                else:  # out_refund
                    total_debt -= invoice.amount_residual
                    
            partner.current_debt = total_debt

    def check_credit_limit(self, additional_amount=0.0):
        """
        Kiểm tra hạn mức công nợ
        Args:
            additional_amount: Số tiền bổ sung sẽ được thêm vào công nợ
        Returns:
            dict: {'allowed': bool, 'message': str}
        """
        self.ensure_one()
        
        if self.credit_limit <= 0:
            return {'allowed': True, 'message': ''}
            
        total_debt = self.current_debt + additional_amount
        
        if total_debt > self.credit_limit:
            return {
                'allowed': False,
                'message': _(
                    'Khách hàng %s vượt quá hạn mức công nợ!\n'
                    'Hạn mức: %s\n'
                    'Công nợ hiện tại: %s\n'
                    'Số tiền đơn hàng: %s\n'
                    'Tổng sau đơn: %s'
                ) % (
                    self.name,
                    '{:,.0f}'.format(self.credit_limit),
                    '{:,.0f}'.format(self.current_debt),
                    '{:,.0f}'.format(additional_amount),
                    '{:,.0f}'.format(total_debt)
                )
            }
            
        return {'allowed': True, 'message': ''}

    def create_credit_history(self, description, amount, reference_doc=None):
        """Tạo lịch sử công nợ"""
        self.ensure_one()
        
        vals = {
            'partner_id': self.id,
            'description': description,
            'amount': amount,
            'date': fields.Datetime.now(),
            'user_id': self.env.user.id,
        }
        
        if reference_doc:
            vals.update({
                'reference_model': reference_doc._name,
                'reference_id': reference_doc.id,
            })
            
        return self.env['credit.history'].create(vals)

    @api.constrains('credit_limit')
    def _check_credit_limit(self):
        """Validate hạn mức công nợ"""
        for partner in self:
            if partner.credit_limit < 0:
                raise ValidationError(_('Hạn mức công nợ không được âm!'))

    def action_view_credit_history(self):
        """Action xem lịch sử công nợ"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Lịch sử Công nợ - {self.name}',
            'res_model': 'credit.history',
            'view_mode': 'tree,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id},
        }

    def action_view_sale_orders(self):
        """Action xem đơn hàng của khách hàng"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Đơn hàng - {self.name}',
            'res_model': 'sale.order',
            'view_mode': 'tree,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id},
        }
