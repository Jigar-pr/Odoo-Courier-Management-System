from odoo import fields, models
from datetime import datetime


class AssignDeliveryPartner(models.TransientModel):
    _name = "assign.delivery.partner"
    _description = "Assign Delivery Partner"

    partner_id = fields.Many2one(
        comodel_name="delivery.agent", domain=[("is_available", "=", True)]
    )

    def update_booking(self):
        active_id = self.env["courier.booking"].browse(self.env.context["active_id"])
        # active_id.receiver_id = self.partner_id.id

        active_id.tracking_id = self.env["ir.sequence"].next_by_code(
            "courier.tracking.sequence"
        )

        self.env["courier.tracking"].create(
            {
                "booking_id": active_id.id,
                "timestamp": datetime.now(),
                "delivery_agent": self.partner_id.name,
            }
        )
        active_id.is_assigned_agent = True
