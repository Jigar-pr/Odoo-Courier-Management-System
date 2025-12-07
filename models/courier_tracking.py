from odoo import fields, models, api
from datetime import datetime
from pytz import timezone
from markupsafe import Markup


class CourierTracking(models.Model):
    _name = "courier.tracking"
    _inherits = {"courier.booking": "booking_id"}
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Custom Courier Tracking"
    _rec_name = "booking_id"

    booking_id = fields.Many2one(
        comodel_name="courier.booking", required=True, ondelete="cascade"
    )

    timestamp = fields.Datetime()
    notes = fields.Text()
    delivery_agent = fields.Char(required=True)

    def action_pickup(self):
        self.booking_id.pickup_time = fields.Datetime.now()
        self.timestamp = fields.Datetime.now()
        self.booking_id.status = "picked"
        if self.notes:
            self.message_post(
                body=(f"Pick Up Time: {self.timestamp} {self.notes}")
                # body=Markup("Pick Up Time: %(self.timestamp)s {Markup('<br/>')}{self.notes}")
            )
        else:
            self.message_post(body=(f"Pick Up Time: {self.timestamp}"))
        self.notes = False

    def action_intransit(self):
        self.timestamp = fields.Datetime.now()
        self.booking_id.status = "in_transit"
        if self.notes:
            message = f"In Transit Time: {self.timestamp} \n message: {self.notes}"
            self.message_post(body=message)
        else:
            self.message_post(body=(f"In Transit Time: {self.timestamp}"))

    def action_delivered_info(self):
        doc = {
            "type": "ir.actions.act_window",
            "name": "Customer Information",
            "res_model": "customer.information",
            "view_mode": "form",
            "target": "new",
        }
        return doc

    def action_delivered(self):
        self.timestamp = fields.Datetime.now()
        self.booking_id.status = "delivered"
        if self.notes:
            self.message_post(
                body=(
                    f"Delivery Time: {self.timestamp} \n {self.notes} \n Delivery Completed"
                )
            )
        else:
            self.message_post(
                body=(f"Delivery Time: {self.timestamp} \n Delivery Completed")
            )

    def action_out_for_delivery(self):
        self.timestamp = fields.Datetime.now()
        self.booking_id.status = "out_for_delivery"
        if self.notes:
            self.message_post(
                body=(f"Out For Delivery Time: {self.timestamp} \n {self.notes}")
            )
        else:
            self.message_post(body=(f"Out For Delivery Time: {self.timestamp}"))

    def action_returned(self):
        self.timestamp = fields.Datetime.now()
        self.booking_id.status = "returned"

    def action_create_complaint(self):
        return {
            "type": "ir.actions.act_window",
            "name": "New Complaint",
            "res_model": "customer.complaint",
            "view_mode": "form",
            "target": "new",
            "views": [
                (
                    self.env.ref(
                        "gt_courier_management_system.customer_complaint_view_form"
                    ).id,
                    "form",
                )
            ],
            "context": {"default_booking_id": self.booking_id.id},
        }
