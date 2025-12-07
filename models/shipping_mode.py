from odoo import fields,models,api

class ShippingMode(models.Model):
    _name = 'shipping.mode'
    _description = 'Custom Shipping Mode'
    _rec_name = 'name'

    name = fields.Char(required=True)
    speed_rank = fields.Selection([
        ('fastest', 'Fastest'),
        ('balanced', 'Balanced'),
        ('cheapest', 'Cheapest'),
    ])

