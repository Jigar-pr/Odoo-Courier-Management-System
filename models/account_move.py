from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"
    _description = "Custom Account Move"

    booking_id = fields.Many2one(comodel_name="courier.booking")