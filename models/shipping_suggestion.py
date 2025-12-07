from odoo import fields, models, api


class ShippingSuggestion(models.Model):
    _name = "shipping.suggestion"
    _description = "Custom Shipping Suggestion"
    _rec_name = "booking_id"

    booking_id = fields.Many2one(comodel_name="courier.booking")
    route_line_id = fields.Many2one(comodel_name="route.line")
    estimated_days = fields.Integer()
    cost_per_kg = fields.Monetary(
        currency_field="currency_id", related="route_line_id.cost_per_kg"
    )
    estimated_cost = fields.Monetary(currency_field="currency_id")
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        default=lambda self: self.env.company.currency_id.id,
    )
    suggestion_type = fields.Selection(
        [("fastest", "Fastest"), ("balanced", "Balanced"), ("cheapest", "Cheapest")],
        required=True,
    )

    def action_select_route_line(self):
        self.booking_id.route_id = self.route_line_id.route_id
        self.booking_id.selected_mode_id = self.route_line_id.mode_id
        self.booking_id.delivery_estimated_days = self.route_line_id.estimated_days
        self.booking_id.cost = self.estimated_cost
        self.booking_id.cost_per_kg = self.route_line_id.cost_per_kg
