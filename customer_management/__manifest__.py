# -*- coding: utf-8 -*-
{
    'name': 'Customer Credit Management',
    'version': '1.0',
    'depends': [
        'base',
        'sale_management',  # Sale module
        'stock',            # Inventory module  
        'account',          # Accounting module
        'contacts',         # Partner management
    ],
    'author': 'Keith Nguyen',
    'license': 'LGPL-3',
    'category': 'Sales',
    'description': '''
    Module quản lý công nợ khách hàng cho Mini ERP:
    - Thiết lập hạn mức công nợ cho khách hàng
    - Chặn tạo đơn hàng khi vượt hạn mức
    - Báo cáo công nợ PDF
    - Wizard lọc khách hàng
    - API tạo Sale Order từ bên ngoài
    ''',
    'data': [
        # Security
        'security/ir.model.access.csv',
        
        # Data
        'data/credit_limit_data.xml',
        
        # Views - Menu phải load trước
        'views/menu_views.xml',
        'views/res_partner_views.xml',
        'views/sale_order_views.xml',
        'views/credit_management_views.xml',
        
        # Wizards
        'wizards/credit_report_wizard_views.xml',
        
        # Reports
        'report/credit_report_action.xml',
        'report/credit_report_templates.xml',
    ],
    'demo': [
        'demo/customer_demo.xml',
    ],
    'controllers': [
        'controllers/main.py',
    ],
    'installable': True,
    'application': True,  # Đây là app chính
    'auto_install': False,
}
