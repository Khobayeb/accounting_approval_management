from odoo import api, fields, models


class DeletedProductLog(models.Model):
    _name = 'invoice.product.delete.log'

    product_id = fields.Many2one('product.product',string="Product ID")
    invoice_id = fields.Many2one('account.move',string="Invoice ID")
    so_reference = fields.Many2one('sale.order',string="Sale Order ID")
    creator = fields.Many2one('res.users',string="User ID")
