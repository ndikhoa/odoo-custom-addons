# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import base64
import io
from datetime import datetime, timedelta


class CreditReportWizard(models.TransientModel):
    _name = 'credit.report.wizard'
    _description = 'Wizard Báo cáo Công nợ'

    # Tiêu chí lọc
    report_type = fields.Selection([
        ('summary', 'Báo cáo chi tiết khách hàng'),
        ('overview', 'Tổng quan công nợ'),
        ('aging', 'Phân tích theo thời gian'),
    ], string='Loại báo cáo', default='summary', required=True)

    partner_ids = fields.Many2many(
        'res.partner',
        string='Khách hàng',
        domain=[('customer_rank', '>', 0)],
        help="Để trống để chọn tất cả khách hàng"
    )

    credit_status = fields.Selection([
        ('all', 'Tất cả'),
        ('good', 'Tốt'),
        ('warning', 'Cảnh báo'),
        ('blocked', 'Bị chặn'),
    ], string='Trạng thái công nợ', default='all')

    debt_filter = fields.Selection([
        ('all', 'Tất cả'),
        ('with_debt', 'Có công nợ'),
        ('no_debt', 'Không có công nợ'),
        ('over_limit', 'Vượt hạn mức'),
    ], string='Lọc theo công nợ', default='all')

    date_from = fields.Date(
        string='Từ ngày',
        default=lambda self: fields.Date.today().replace(day=1)
    )
    
    date_to = fields.Date(
        string='Đến ngày',
        default=fields.Date.today
    )

    include_history = fields.Boolean(
        string='Bao gồm lịch sử công nợ',
        default=True,
        help="Hiển thị lịch sử thay đổi công nợ trong khoảng thời gian"
    )

    include_invoices = fields.Boolean(
        string='Bao gồm hóa đơn chưa thanh toán',
        default=True
    )

    # Options xuất file
    export_format = fields.Selection([
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
    ], string='Định dạng xuất', default='pdf', required=True)

    # Kết quả
    report_data = fields.Text('Dữ liệu báo cáo', readonly=True)
    report_file = fields.Binary('File báo cáo', readonly=True)
    report_filename = fields.Char('Tên file', readonly=True)

    @api.onchange('report_type')
    def _onchange_report_type(self):
        """Điều chỉnh options khi thay đổi loại báo cáo"""
        if self.report_type == 'overview':
            self.partner_ids = [(5, 0, 0)]  # Clear selected partners

    def _get_filtered_partners(self):
        """Lấy danh sách khách hàng theo tiêu chí lọc"""
        domain = [('customer_rank', '>', 0)]
        
        # Lọc theo khách hàng đã chọn
        if self.partner_ids:
            domain.append(('id', 'in', self.partner_ids.ids))
        
        # Lọc theo trạng thái công nợ
        if self.credit_status != 'all':
            domain.append(('credit_status', '=', self.credit_status))
            
        # Lọc theo công nợ
        if self.debt_filter == 'with_debt':
            domain.append(('current_debt', '>', 0))
        elif self.debt_filter == 'no_debt':
            domain.append(('current_debt', '<=', 0))
        elif self.debt_filter == 'over_limit':
            domain.extend([
                ('credit_limit', '>', 0),
                ('current_debt', '>', 0)
            ])
            
        partners = self.env['res.partner'].search(domain)
        
        # Lọc thêm cho over_limit (không thể làm trong domain)
        if self.debt_filter == 'over_limit':
            partners = partners.filtered(lambda p: p.current_debt > p.credit_limit)
            
        return partners

    def _prepare_report_data(self, partners):
        """Chuẩn bị dữ liệu cho báo cáo"""
        data = {
            'wizard': self,
            'partners': partners,
            'date_from': self.date_from,
            'date_to': self.date_to,
            'total_partners': len(partners),
            'total_debt': sum(partners.mapped('current_debt')),
            'total_credit_limit': sum(partners.mapped('credit_limit')),
        }
        
        # Thống kê theo trạng thái
        data.update({
            'good_count': len(partners.filtered(lambda p: p.credit_status == 'good')),
            'warning_count': len(partners.filtered(lambda p: p.credit_status == 'warning')),
            'blocked_count': len(partners.filtered(lambda p: p.credit_status == 'blocked')),
        })
        
        # Lịch sử công nợ trong khoảng thời gian
        if self.include_history:
            history_domain = [
                ('partner_id', 'in', partners.ids),
                ('date', '>=', self.date_from),
                ('date', '<=', self.date_to),
            ]
            data['credit_history'] = self.env['credit.history'].search(
                history_domain, order='date desc'
            )
        
        # Hóa đơn chưa thanh toán
        if self.include_invoices:
            invoice_domain = [
                ('partner_id', 'in', partners.ids),
                ('move_type', 'in', ['out_invoice', 'out_refund']),
                ('state', '=', 'posted'),
                ('payment_state', 'in', ['not_paid', 'partial'])
            ]
            data['unpaid_invoices'] = self.env['account.move'].search(
                invoice_domain, order='invoice_date desc'
            )
            
        return data

    def action_generate_report(self):
        """Tạo báo cáo"""
        self.ensure_one()
        
        # Validate
        if self.date_from > self.date_to:
            raise ValidationError(_('Ngày bắt đầu không được lớn hơn ngày kết thúc!'))
        
        # Lấy dữ liệu
        partners = self._get_filtered_partners()
        if not partners:
            raise ValidationError(_('Không tìm thấy khách hàng nào phù hợp với tiêu chí lọc!'))
        
        data = self._prepare_report_data(partners)
        
        if self.export_format == 'pdf':
            return self._generate_pdf_report(data)
        else:
            return self._generate_excel_report(data)

    def _generate_pdf_report(self, data):
        """Tạo báo cáo PDF"""
        partners = data['partners']
        
        # Chọn template phù hợp
        if self.report_type == 'summary':
            report_name = 'customer_management.report_credit_summary'
        else:
            report_name = 'customer_management.report_credit_overview'
        
        # Tạo PDF
        report = self.env.ref(f'customer_management.action_report_credit_{"summary" if self.report_type == "summary" else "overview"}')
        pdf_content, _ = report._render_qweb_pdf(res_ids=partners.ids, data=data)
        
        # Lưu file
        filename = f'bao_cao_cong_no_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        self.write({
            'report_file': base64.b64encode(pdf_content),
            'report_filename': filename,
            'report_data': f'Đã tạo báo cáo cho {len(partners)} khách hàng'
        })
        
        # Trả về action download
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content?model=credit.report.wizard&id={self.id}&field=report_file&filename_field=report_filename&download=true',
            'target': 'self',
        }

    def _generate_excel_report(self, data):
        """Tạo báo cáo Excel"""
        try:
            import xlsxwriter
        except ImportError:
            raise ValidationError(_('Cần cài đặt thư viện xlsxwriter để xuất Excel!'))
        
        partners = data['partners']
        
        # Tạo file Excel trong memory
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        
        # Định dạng
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#D3D3D3',
            'border': 1,
            'align': 'center'
        })
        money_format = workbook.add_format({'num_format': '#,##0', 'border': 1})
        text_format = workbook.add_format({'border': 1})
        
        # Sheet chính - Danh sách khách hàng
        worksheet = workbook.add_worksheet('Danh sách Công nợ')
        
        # Headers
        headers = [
            'Khách hàng', 'Mã khách hàng', 'Email', 'Điện thoại',
            'Hạn mức công nợ', 'Công nợ hiện tại', 'Hạn mức còn lại',
            'Trạng thái', '% Sử dụng'
        ]
        
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)
        
        # Dữ liệu
        row = 1
        for partner in partners:
            usage_percent = (partner.current_debt / partner.credit_limit * 100) if partner.credit_limit > 0 else 0
            
            worksheet.write(row, 0, partner.name, text_format)
            worksheet.write(row, 1, partner.ref or '', text_format)
            worksheet.write(row, 2, partner.email or '', text_format)
            worksheet.write(row, 3, partner.phone or '', text_format)
            worksheet.write(row, 4, partner.credit_limit, money_format)
            worksheet.write(row, 5, partner.current_debt, money_format)
            worksheet.write(row, 6, partner.available_credit, money_format)
            worksheet.write(row, 7, dict(partner._fields['credit_status'].selection)[partner.credit_status], text_format)
            worksheet.write(row, 8, f'{usage_percent:.1f}%', text_format)
            
            row += 1
        
        # Tổng cộng
        if partners:
            worksheet.write(row, 0, 'TỔNG CỘNG', header_format)
            worksheet.write(row, 4, sum(partners.mapped('credit_limit')), money_format)
            worksheet.write(row, 5, sum(partners.mapped('current_debt')), money_format)
            worksheet.write(row, 6, sum(partners.mapped('available_credit')), money_format)
        
        # Điều chỉnh độ rộng cột
        worksheet.set_column('A:A', 20)  # Tên khách hàng
        worksheet.set_column('B:B', 15)  # Mã
        worksheet.set_column('C:C', 25)  # Email
        worksheet.set_column('D:D', 15)  # Phone
        worksheet.set_column('E:I', 12)  # Số tiền
        
        # Sheet lịch sử (nếu có)
        if self.include_history and 'credit_history' in data:
            history_sheet = workbook.add_worksheet('Lịch sử Công nợ')
            
            # Headers lịch sử
            history_headers = ['Ngày', 'Khách hàng', 'Mô tả', 'Số tiền', 'Tài liệu tham chiếu', 'Người tạo']
            for col, header in enumerate(history_headers):
                history_sheet.write(0, col, header, header_format)
            
            # Dữ liệu lịch sử
            for row, history in enumerate(data['credit_history'], 1):
                history_sheet.write(row, 0, history.date.strftime('%d/%m/%Y'), text_format)
                history_sheet.write(row, 1, history.partner_id.name, text_format)
                history_sheet.write(row, 2, history.description, text_format)
                history_sheet.write(row, 3, history.amount, money_format)
                history_sheet.write(row, 4, history.reference_name or '', text_format)
                history_sheet.write(row, 5, history.user_id.name, text_format)
            
            # Điều chỉnh độ rộng
            history_sheet.set_column('A:A', 12)
            history_sheet.set_column('B:B', 20)
            history_sheet.set_column('C:C', 30)
            history_sheet.set_column('D:D', 12)
            history_sheet.set_column('E:E', 20)
            history_sheet.set_column('F:F', 15)
        
        workbook.close()
        excel_content = output.getvalue()
        output.close()
        
        # Lưu file
        filename = f'bao_cao_cong_no_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        self.write({
            'report_file': base64.b64encode(excel_content),
            'report_filename': filename,
            'report_data': f'Đã tạo báo cáo Excel cho {len(partners)} khách hàng'
        })
        
        # Trả về action download
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content?model=credit.report.wizard&id={self.id}&field=report_file&filename_field=report_filename&download=true',
            'target': 'self',
        }

    def action_preview_report(self):
        """Xem trước báo cáo"""
        partners = self._get_filtered_partners()
        if not partners:
            raise ValidationError(_('Không tìm thấy khách hàng nào phù hợp với tiêu chí lọc!'))
        
        # Chọn action phù hợp
        if self.report_type == 'summary':
            action = self.env.ref('customer_management.action_report_credit_summary')
        else:
            action = self.env.ref('customer_management.action_report_credit_overview')
        
        return action.report_action(partners)

    def action_reset(self):
        """Reset về mặc định"""
        self.write({
            'partner_ids': [(5, 0, 0)],
            'credit_status': 'all',
            'debt_filter': 'all',
            'date_from': fields.Date.today().replace(day=1),
            'date_to': fields.Date.today(),
            'include_history': True,
            'include_invoices': True,
            'export_format': 'pdf',
            'report_data': '',
            'report_file': False,
            'report_filename': '',
        })
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'credit.report.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
