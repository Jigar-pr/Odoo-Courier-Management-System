from odoo import fields, models, api


class DeliveryAgent(models.Model):
    _name = "delivery.agent"
    _description = "Custom Delivery Agent"
    _rec_name = "name"

    name = fields.Char(string="Agent name", required=True)
    user_id = fields.Many2one(comodel_name="res.users")
    is_available = fields.Boolean()