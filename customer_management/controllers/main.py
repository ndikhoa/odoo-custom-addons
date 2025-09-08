# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime

from odoo import http, _
from odoo.http import request
from odoo.exceptions import ValidationError, UserError

_logger = logging.getLogger(__name__)


class CreditManagementAPI(http.Controller):
    """API Controller cho Customer Credit Management"""

    def _authenticate_api(self, api_key=None):
        """
        Xác thực API key
        Trong thực tế, bạn nên tạo một hệ thống API key riêng
        """
        if not api_key:
            return {'error': 'API key required', 'code': 401}
        
        # Demo: API key đơn giản (trong thực tế nên dùng JWT hoặc OAuth)
        valid_api_keys = ['demo_api_key_2024', 'test_key_12345']
        if api_key not in valid_api_keys:
            return {'error': 'Invalid API key', 'code': 401}
        
        return None

    def _handle_exception(self, e):
        """Xử lý exception và trả về response phù hợp"""
        _logger.error(f"API Error: {str(e)}")
        
        if isinstance(e, ValidationError):
            return {'error': str(e), 'code': 400}
        elif isinstance(e, UserError):
            return {'error': str(e), 'code': 400}
        else:
            return {'error': 'Internal server error', 'code': 500}

    def _success_response(self, data=None, message='Success'):
        """Tạo response thành công"""
        return {
            'success': True,
            'message': message,
            'data': data or {},
            'timestamp': datetime.now().isoformat()
        }

    @http.route('/api/credit/customer/<int:partner_id>', 
                type='json', auth='public', methods=['GET'], csrf=False)
    def get_customer_credit_info(self, partner_id, **kwargs):
        """
        API lấy thông tin công nợ khách hàng
        GET /api/credit/customer/{partner_id}
        Headers: {'X-API-Key': 'your_api_key'}
        """
        try:
            # Xác thực
            api_key = request.httprequest.headers.get('X-API-Key')
            auth_error = self._authenticate_api(api_key)
            if auth_error:
                return auth_error

            # Lấy thông tin khách hàng
            partner = request.env['res.partner'].sudo().browse(partner_id)
            if not partner.exists():
                return {'error': 'Customer not found', 'code': 404}

            # Trả về thông tin
            data = {
                'customer_id': partner.id,
                'name': partner.name,
                'email': partner.email,
                'phone': partner.phone,
                'credit_limit': partner.credit_limit,
                'current_debt': partner.current_debt,
                'available_credit': partner.available_credit,
                'credit_status': partner.credit_status,
                'currency': partner.currency_id.name,
            }

            return self._success_response(data, 'Customer credit info retrieved')

        except Exception as e:
            return self._handle_exception(e)

    @http.route('/api/credit/customers', 
                type='json', auth='public', methods=['GET'], csrf=False)
    def get_customers_list(self, **kwargs):
        """
        API lấy danh sách khách hàng có công nợ
        GET /api/credit/customers?status=warning&limit=50&offset=0
        """
        try:
            # Xác thực
            api_key = request.httprequest.headers.get('X-API-Key')
            auth_error = self._authenticate_api(api_key)
            if auth_error:
                return auth_error

            # Parameters
            status = kwargs.get('status', 'all')  # all, good, warning, blocked
            limit = min(int(kwargs.get('limit', 50)), 100)  # Max 100
            offset = int(kwargs.get('offset', 0))

            # Domain
            domain = [('customer_rank', '>', 0)]
            if status != 'all':
                domain.append(('credit_status', '=', status))

            # Search
            partners = request.env['res.partner'].sudo().search(
                domain, limit=limit, offset=offset, order='name'
            )

            # Format data
            customers_data = []
            for partner in partners:
                customers_data.append({
                    'customer_id': partner.id,
                    'name': partner.name,
                    'email': partner.email,
                    'credit_limit': partner.credit_limit,
                    'current_debt': partner.current_debt,
                    'available_credit': partner.available_credit,
                    'credit_status': partner.credit_status,
                })

            data = {
                'customers': customers_data,
                'total_count': request.env['res.partner'].sudo().search_count(domain),
                'limit': limit,
                'offset': offset
            }

            return self._success_response(data, f'Found {len(customers_data)} customers')

        except Exception as e:
            return self._handle_exception(e)

    @http.route('/api/credit/check', 
                type='json', auth='public', methods=['POST'], csrf=False)
    def check_credit_limit(self, **kwargs):
        """
        API kiểm tra hạn mức công nợ
        POST /api/credit/check
        Body: {
            "customer_id": 123,
            "amount": 1000000
        }
        """
        try:
            # Xác thực
            api_key = request.httprequest.headers.get('X-API-Key')
            auth_error = self._authenticate_api(api_key)
            if auth_error:
                return auth_error

            # Validate input
            customer_id = kwargs.get('customer_id')
            amount = kwargs.get('amount', 0)

            if not customer_id:
                return {'error': 'customer_id is required', 'code': 400}

            try:
                amount = float(amount)
            except (ValueError, TypeError):
                return {'error': 'Invalid amount format', 'code': 400}

            # Lấy khách hàng
            partner = request.env['res.partner'].sudo().browse(customer_id)
            if not partner.exists():
                return {'error': 'Customer not found', 'code': 404}

            # Check credit
            check_result = partner.check_credit_limit(amount)

            data = {
                'customer_id': partner.id,
                'customer_name': partner.name,
                'amount_to_check': amount,
                'current_debt': partner.current_debt,
                'credit_limit': partner.credit_limit,
                'available_credit': partner.available_credit,
                'allowed': check_result['allowed'],
                'message': check_result['message'],
                'credit_status': partner.credit_status,
            }

            message = 'Credit check passed' if check_result['allowed'] else 'Credit limit exceeded'
            return self._success_response(data, message)

        except Exception as e:
            return self._handle_exception(e)

    @http.route('/api/sale/create', 
                type='json', auth='public', methods=['POST'], csrf=False)
    def create_sale_order(self, **kwargs):
        """
        API tạo Sale Order
        POST /api/sale/create
        Body: {
            "customer_id": 123,
            "order_lines": [
                {
                    "product_id": 456,
                    "quantity": 2,
                    "price_unit": 100000
                }
            ],
            "auto_confirm": false,
            "check_credit": true
        }
        """
        try:
            # Xác thực
            api_key = request.httprequest.headers.get('X-API-Key')
            auth_error = self._authenticate_api(api_key)
            if auth_error:
                return auth_error

            # Validate input
            customer_id = kwargs.get('customer_id')
            order_lines = kwargs.get('order_lines', [])
            auto_confirm = kwargs.get('auto_confirm', False)
            check_credit = kwargs.get('check_credit', True)

            if not customer_id:
                return {'error': 'customer_id is required', 'code': 400}

            if not order_lines:
                return {'error': 'order_lines is required', 'code': 400}

            # Lấy khách hàng
            partner = request.env['res.partner'].sudo().browse(customer_id)
            if not partner.exists():
                return {'error': 'Customer not found', 'code': 404}

            # Chuẩn bị dữ liệu order
            sale_order_vals = {
                'partner_id': partner.id,
                'state': 'draft',
            }

            # Tạo Sale Order
            sale_order = request.env['sale.order'].sudo().create(sale_order_vals)

            # Thêm order lines
            total_amount = 0
            for line_data in order_lines:
                product_id = line_data.get('product_id')
                quantity = line_data.get('quantity', 1)
                price_unit = line_data.get('price_unit')

                # Validate product
                product = request.env['product.product'].sudo().browse(product_id)
                if not product.exists():
                    sale_order.sudo().unlink()  # Cleanup
                    return {'error': f'Product {product_id} not found', 'code': 404}

                # Tạo order line
                line_vals = {
                    'order_id': sale_order.id,
                    'product_id': product.id,
                    'product_uom_qty': quantity,
                    'name': product.name,
                }

                if price_unit is not None:
                    line_vals['price_unit'] = price_unit
                    total_amount += quantity * price_unit
                else:
                    # Dùng giá mặc định từ product
                    line_vals['price_unit'] = product.list_price
                    total_amount += quantity * product.list_price

                request.env['sale.order.line'].sudo().create(line_vals)

            # Refresh để tính toán lại
            sale_order._compute_tax_totals()

            # Check credit nếu yêu cầu
            if check_credit:
                check_result = partner.check_credit_limit(sale_order.amount_total)
                if not check_result['allowed']:
                    sale_order.sudo().unlink()  # Cleanup
                    return {
                        'error': 'Credit limit exceeded',
                        'code': 400,
                        'credit_info': {
                            'message': check_result['message'],
                            'current_debt': partner.current_debt,
                            'credit_limit': partner.credit_limit,
                            'order_amount': sale_order.amount_total,
                        }
                    }

            # Auto confirm nếu yêu cầu
            if auto_confirm:
                try:
                    sale_order.action_confirm()
                except Exception as e:
                    return {'error': f'Cannot confirm order: {str(e)}', 'code': 400}

            # Trả về thông tin order
            data = {
                'sale_order_id': sale_order.id,
                'name': sale_order.name,
                'customer_id': partner.id,
                'customer_name': partner.name,
                'state': sale_order.state,
                'amount_untaxed': sale_order.amount_untaxed,
                'amount_tax': sale_order.amount_tax,
                'amount_total': sale_order.amount_total,
                'currency': sale_order.currency_id.name,
                'order_lines': [
                    {
                        'product_id': line.product_id.id,
                        'product_name': line.product_id.name,
                        'quantity': line.product_uom_qty,
                        'price_unit': line.price_unit,
                        'price_subtotal': line.price_subtotal,
                    }
                    for line in sale_order.order_line
                ],
                'credit_check': {
                    'current_debt': partner.current_debt,
                    'available_credit': partner.available_credit,
                    'credit_status': partner.credit_status,
                } if check_credit else None
            }

            message = f'Sale order {sale_order.name} created successfully'
            if auto_confirm and sale_order.state == 'sale':
                message += ' and confirmed'

            return self._success_response(data, message)

        except Exception as e:
            return self._handle_exception(e)

    @http.route('/api/sale/<int:order_id>/status', 
                type='json', auth='public', methods=['GET'], csrf=False)
    def get_sale_order_status(self, order_id, **kwargs):
        """
        API lấy trạng thái đơn hàng
        GET /api/sale/{order_id}/status
        """
        try:
            # Xác thực
            api_key = request.httprequest.headers.get('X-API-Key')
            auth_error = self._authenticate_api(api_key)
            if auth_error:
                return auth_error

            # Lấy đơn hàng
            sale_order = request.env['sale.order'].sudo().browse(order_id)
            if not sale_order.exists():
                return {'error': 'Sale order not found', 'code': 404}

            # Thông tin delivery
            deliveries = sale_order.picking_ids
            delivery_info = [
                {
                    'delivery_id': delivery.id,
                    'name': delivery.name,
                    'state': delivery.state,
                    'scheduled_date': delivery.scheduled_date.isoformat() if delivery.scheduled_date else None,
                }
                for delivery in deliveries
            ]

            # Thông tin invoice
            invoices = sale_order.invoice_ids
            invoice_info = [
                {
                    'invoice_id': invoice.id,
                    'name': invoice.name,
                    'state': invoice.state,
                    'payment_state': invoice.payment_state,
                    'amount_total': invoice.amount_total,
                    'amount_residual': invoice.amount_residual,
                }
                for invoice in invoices
            ]

            data = {
                'sale_order_id': sale_order.id,
                'name': sale_order.name,
                'state': sale_order.state,
                'amount_total': sale_order.amount_total,
                'customer_name': sale_order.partner_id.name,
                'deliveries': delivery_info,
                'invoices': invoice_info,
            }

            return self._success_response(data, 'Sale order status retrieved')

        except Exception as e:
            return self._handle_exception(e)

    @http.route('/api/credit/health', 
                type='json', auth='public', methods=['GET'], csrf=False)
    def api_health_check(self, **kwargs):
        """
        API health check
        GET /api/credit/health
        """
        try:
            return self._success_response({
                'status': 'healthy',
                'module': 'customer_management',
                'version': '1.0',
                'endpoints': [
                    'GET /api/credit/customer/{id}',
                    'GET /api/credit/customers',
                    'POST /api/credit/check',
                    'POST /api/sale/create',
                    'GET /api/sale/{id}/status',
                ]
            }, 'API is healthy')
        except Exception as e:
            return self._handle_exception(e)
