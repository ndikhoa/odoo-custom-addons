# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # Thêm các trường để hiển thị thông tin công nợ
    partner_credit_limit = fields.Monetary(
        string='Hạn mức công nợ',
        related='partner_id.credit_limit',
        readonly=True
    )
    
    partner_current_debt = fields.Monetary(
        string='Công nợ hiện tại',
        related='partner_id.current_debt',
        readonly=True
    )
    
    partner_available_credit = fields.Monetary(
        string='Hạn mức còn lại',
        related='partner_id.available_credit',
        readonly=True
    )
    
    partner_credit_status = fields.Selection(
        related='partner_id.credit_status',
        readonly=True
    )
    
    credit_check_warning = fields.Text(
        string='Cảnh báo công nợ',
        compute='_compute_credit_check_warning'
    )

    @api.depends('partner_id', 'amount_total', 'partner_id.current_debt', 'partner_id.credit_limit')
    def _compute_credit_check_warning(self):
        """Tính toán cảnh báo công nợ cho đơn hàng"""
        for order in self:
            if not order.partner_id or order.state in ['done', 'cancel']:
                order.credit_check_warning = ''
                continue
                
            check_result = order.partner_id.check_credit_limit(order.amount_total)
            if not check_result['allowed']:
                order.credit_check_warning = check_result['message']
            else:
                # Kiểm tra cảnh báo khi gần đến hạn mức
                total_after = order.partner_id.current_debt + order.amount_total
                if (order.partner_id.credit_limit > 0 and 
                    total_after >= order.partner_id.credit_limit * 0.8):
                    order.credit_check_warning = _(
                        'Cảnh báo: Đơn hàng này sẽ đưa khách hàng lên %s%% hạn mức công nợ'
                    ) % round((total_after / order.partner_id.credit_limit) * 100, 1)
                else:
                    order.credit_check_warning = ''

    def action_confirm(self):
        """Override để check công nợ trước khi confirm"""
        for order in self:
            # Bỏ qua check nếu là internal user hoặc admin
            if self.env.user.has_group('base.group_system'):
                continue
                
            # Check công nợ
            check_result = order.partner_id.check_credit_limit(order.amount_total)
            if not check_result['allowed']:
                raise UserError(check_result['message'])
        
        # Gọi method gốc
        result = super().action_confirm()
        
        # Tạo lịch sử công nợ sau khi confirm thành công
        for order in self:
            if order.state == 'sale':
                order.partner_id.create_credit_history(
                    description=f'Đơn hàng {order.name} được xác nhận',
                    amount=order.amount_total,
                    reference_doc=order
                )
        
        return result

    @api.onchange('partner_id')
    def _onchange_partner_credit_info(self):
        """Hiển thị thông tin công nợ khi chọn khách hàng"""
        if self.partner_id and self.partner_id.credit_status == 'blocked':
            return {
                'warning': {
                    'title': _('Cảnh báo công nợ'),
                    'message': _(
                        'Khách hàng này đã vượt quá hạn mức công nợ!\n'
                        'Công nợ hiện tại: %s\n'
                        'Hạn mức: %s'
                    ) % (
                        '{:,.0f}'.format(self.partner_id.current_debt),
                        '{:,.0f}'.format(self.partner_id.credit_limit)
                    )
                }
            }

    def _prepare_invoice(self):
        """Override để thêm thông tin khi tạo invoice"""
        invoice_vals = super()._prepare_invoice()
        
        # Có thể thêm các thông tin bổ sung cho invoice nếu cần
        # Ví dụ: thêm note về công nợ
        if self.partner_id.credit_status in ['warning', 'blocked']:
            note = invoice_vals.get('narration', '') or ''
            credit_note = f'\nGhi chú: Khách hàng có công nợ {self.partner_id.current_debt:,.0f} / {self.partner_id.credit_limit:,.0f}'
            invoice_vals['narration'] = note + credit_note
            
        return invoice_vals

    def write(self, vals):
        """Override write để track thay đổi quan trọng"""
        result = super().write(vals)
        
        # Nếu có thay đổi amount_total, tính lại cảnh báo
        if 'order_line' in vals:
            self._compute_credit_check_warning()
            
        return result
