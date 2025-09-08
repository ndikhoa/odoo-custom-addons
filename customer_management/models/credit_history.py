# -*- coding: utf-8 -*-

from odoo import models, fields, api


class CreditHistory(models.Model):
    _name = 'credit.history'
    _description = 'Lịch sử công nợ khách hàng'
    _order = 'date desc'
    _rec_name = 'description'

    partner_id = fields.Many2one(
        'res.partner',
        string='Khách hàng',
        required=True,
        ondelete='cascade'
    )
    
    description = fields.Text(
        string='Mô tả',
        required=True
    )
    
    amount = fields.Monetary(
        string='Số tiền',
        currency_field='currency_id',
        help="Số tiền thay đổi công nợ (dương: tăng nợ, âm: giảm nợ)"
    )
    
    date = fields.Datetime(
        string='Ngày',
        default=fields.Datetime.now,
        required=True
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Người tạo',
        default=lambda self: self.env.user,
        required=True
    )
    
    # Tham chiếu đến document gây ra thay đổi công nợ
    reference_model = fields.Char(string='Model tham chiếu')
    reference_id = fields.Integer(string='ID tham chiếu')
    reference_name = fields.Char(
        string='Tài liệu tham chiếu',
        compute='_compute_reference_name'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Tiền tệ',
        related='partner_id.currency_id',
        store=True
    )

    @api.depends('reference_model', 'reference_id')
    def _compute_reference_name(self):
        """Tính tên của document tham chiếu"""
        for record in self:
            if record.reference_model and record.reference_id:
                try:
                    ref_doc = self.env[record.reference_model].browse(record.reference_id)
                    if ref_doc.exists():
                        # Thử lấy name hoặc display_name
                        record.reference_name = ref_doc.display_name or ref_doc.name or f'{record.reference_model}({record.reference_id})'
                    else:
                        record.reference_name = f'{record.reference_model}({record.reference_id}) [Đã xóa]'
                except Exception:
                    record.reference_name = f'{record.reference_model}({record.reference_id})'
            else:
                record.reference_name = ''

    def name_get(self):
        """Tùy chỉnh hiển thị tên record"""
        result = []
        for record in self:
            name = f'[{record.date.strftime("%d/%m/%Y")}] {record.description}'
            result.append((record.id, name))
        return result
