from odoo import fields, models, api


class ShippingRoute(models.Model):
    _name = "shipping.route"
    _description = "Custom Shipping Route"
    _rec_name = "route"

    # name = fields.Char(required=True, default="New", compute="_compute_route")
    route = fields.Char(default="New", compute="_compute_route", store=True)
    source_city_id = fields.Many2one(comodel_name="res.city", required=True)
    destination_city_id = fields.Many2one(comodel_name="res.city", required=True)
    distance_km = fields.Float(required=True)
    route_line_ids = fields.One2many(comodel_name="route.line", inverse_name="route_id")

    @api.depends("source_city_id.name", "destination_city_id.name")
    def _compute_route(self):
        for rec in self:
            if rec.source_city_id and rec.destination_city_id:
                rec.route = f"{rec.source_city_id.name} to {rec.destination_city_id.name}"
            else:
                rec.route = "New"

    # @api.model_create_multi
    # def create(self, vals_list):
    #     for vals in vals_list:
    #         vals["route"] = (
    #             self.source_city_id.name + " to " + self.destination_city_id.name
    #         )
    #     return super().create(vals_list)
