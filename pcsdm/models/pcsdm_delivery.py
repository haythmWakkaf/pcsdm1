from odoo import models, fields

class SampleDelivery(models.Model):
    _name = 'pcsdm.delivery'
    _description = 'Visit Delivered Samples'

    visit_id = fields.Many2one(
        'pcsdm.visit',
        string='Visit'
    )
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True
    )
    quantity = fields.Integer(
        string='Quantity',
        required=True,
        default=1
    )
    
    product_category = fields.Many2one(
        'product.category',
        string='Category',
        related='product_id.categ_id',
        store=True,
        readonly=True
    )
