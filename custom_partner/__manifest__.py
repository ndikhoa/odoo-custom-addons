{
    "name": "Custom Partner Extension 2",
    "version": "1.0",
    "depends": ["base"],
    "author": "Duy Khoa",
    "category": "Contacts",
    "description": "Extends res.partner with custom fields",
    "data": [
        'security/ir.model.access.csv',
        "views/res_partner_view.xml",
    ],
    "installable": True,
    "application": False,
}