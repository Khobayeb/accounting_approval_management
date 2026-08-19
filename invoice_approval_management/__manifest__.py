# -*- coding: utf-8 -*-
{
    'name': "Invoice_approval_management",
    "version": "18.0.1.0.1",
    'summary': """ Short (1 phrase/line) summary of the module's purpose, used as subtitle on modules listing or apps.openerp.com""",
    'description': """ Long description of module's purpose""",
    'author': "Unisoft Systems Limited",
    'website': "http://www.unisoft.com",
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'sale',
    'depends': ['base', 'sale'],
    # always loaded
    'data': [
        'views/account_move_inherit.xml',
        'views/templates.xml',
        'views/invoice_approval_settings.xml',
        'data/data.xml',
        # 'data/journal_sequence.xml',
        # 'security/security.xml',
        'security/ir.model.access.csv',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
