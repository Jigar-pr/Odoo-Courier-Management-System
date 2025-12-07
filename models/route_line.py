from odoo import api, fields, models

class RouteLine(models.Model):
    _name = 'route.line'
    _description = 'Custom Route Line'
    _rec_name = 'route_id'


    route_id = fields.Many2one(comodel_name='shipping.route')
    mode_id = fields.Many2one(comodel_name='shipping.mode')
    cost_per_kg = fields.Monetary(currency_field='currency_id')
    currency_id = fields.Many2one(
        comodel_name='res.currency',
        default=lambda self: self.env.company.currency_id.id,
    )
    estimated_days = fields.Integer()
    is_active = fields.Boolean()