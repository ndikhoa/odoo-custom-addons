# -*- coding: utf-8 -*-
{
    'name': "Advanced Segmentation",

    'summary': "Advanced customer segmentation and analysis",

    'description': """
Advanced customer segmentation module for Odoo:
- Customer segmentation based on multiple criteria
- Advanced analytics and reporting
- Custom segmentation rules
- Integration with sales and marketing
    """,

    'author': "IDB",
    'website': "https://idb.com.vn",

    'category': 'Sales',
    'version': '1.0',

    'depends': ['base', 'sale', 'crm'],

    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

