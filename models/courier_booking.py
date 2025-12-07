from odoo import fields, models, api
from datetime import datetime, timedelta
from odoo.exceptions import UserError, ValidationError

class CourierBooking(models.Model):
    _name = "courier.booking"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Custom Courier Booking"
    _rec_name = "reference_no"

    reference_no = fields.Char(default="New")

    sender_id = fields.Many2one(
        comodel_name="res.partner", required=True, tracking=True
    )
    receiver_id = fields.Many2one(comodel_name="res.partner", tracking=True)

    rec_street = fields.Char(required=True)
    rec_street2 = fields.Char()
    rec_city_id = fields.Many2one(comodel_name="res.city", required=True)
    rec_state_id = fields.Many2one(comodel_name="res.country.state")
    rec_zip = fields.Char()
    rec_country_id = fields.Many2one(comodel_name="res.country")

    street = fields.Char(required=True)
    street2 = fields.Char()
    city_id = fields.Many2one(comodel_name="res.city", required=True)
    state_id = fields.Many2one(comodel_name="res.country.state")
    zip = fields.Char()
    country_id = fields.Many2one(comodel_name="res.country")

    product_id = fields.Many2one(
        comodel_name="product.product",
        domain=[("type", "!=", "service")],
        required=True,
    )
    weight = fields.Float()
    # dimensions = fields.Char()
    delivery_priority = fields.Selection(
        [("cheapest", "Low"), ("balanced", "Medium"), ("fastest", "High")],
        tracking=True,
    )

    suggested_mode_ids = fields.One2many(
        comodel_name="shipping.suggestion", inverse_name="booking_id"
    )

    selected_mode_id = fields.Many2one(comodel_name="shipping.mode")
    route_id = fields.Many2one(comodel_name="shipping.route")
    cost = fields.Monetary(currency_field="currency_id")
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        default=lambda self: self.env.company.currency_id.id,
    )
    delivery_estimated_days = fields.Integer()
    tracking_id = fields.Char()
    status = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("invoiced", "Invoiced"),
            ("picked", "Picked"),
            ("in_transit", "In Transit"),
            ("out_for_delivery", "Out For Delivery"),
            ("delivered", "Delivered"),
            ("returned", "Returned"),
        ],
        default="draft",
        tracking=True,
    )
    payment_status = fields.Selection(
        selection=[("pending", "Pending"), ("paid", "Paid")],
        compute="_compute_payment_status",
        default="pending",
        store=True,
        tracking=True,
    )

    length = fields.Float()
    width = fields.Float()
    hight = fields.Float()

    agent_id = fields.Many2one(comodel_name="delivery.agent")
    pickup_time = fields.Datetime()
    delivery_proof = fields.Binary()
    signature = fields.Image()
    complaint_ids = fields.One2many(
        comodel_name="customer.complaint", inverse_name="booking_id"
    )
    total_complaints = fields.Integer(compute="_compute_total_complaints", store=True)
    invoice_ids = fields.One2many(
        comodel_name="account.move", inverse_name="booking_id"
    )
    cost_per_kg = fields.Monetary(currency_field="currency_id")
    is_assigned_agent = fields.Boolean(default=False)

    @api.depends("complaint_ids")
    def _compute_total_complaints(self):
        for record in self:
            record.total_complaints = len(record.complaint_ids)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals["reference_no"] = self.env["ir.sequence"].next_by_code(
                "courier.booking.sequence"
            )
        return super().create(vals_list)

    def action_show_suggestions(self):
        if self.delivery_priority == False:
            raise UserError("Please select delivery priority first")
        self.suggested_mode_ids.unlink()

        route_id = self.env["shipping.route"].search(
            [
                ("source_city_id", "=", self.rec_city_id.id),
                ("destination_city_id", "=", self.city_id.id),
            ]
        )
        if self.delivery_priority == "balanced":
            route_line_ids = self.env["route.line"].search(
                [
                    ("route_id", "=", route_id.id),
                    ("is_active", "=", True),
                ]
            )
        else:
            route_line_ids = self.env["route.line"].search(
                [
                    ("route_id", "=", route_id.id),
                    ("mode_id.speed_rank", "=", self.delivery_priority),
                    ("is_active", "=", True),
                ]
            )
        print(route_line_ids)
        for root_line_id in route_line_ids:
            self.env["shipping.suggestion"].create(
                {
                    "booking_id": self.id,
                    "route_line_id": root_line_id.id,
                    "estimated_days": root_line_id.estimated_days,
                    "estimated_cost": root_line_id.cost_per_kg * self.weight,
                    "suggestion_type": root_line_id.mode_id.speed_rank,
                }
            )

    def action_customer_complaint(self):
        return {
            "type": "ir.actions.act_window",
            "name": "Customer Complaint",
            "res_model": "customer.complaint",
            "view_mode": "list,form",
            "help": 'Not found any complaint.',
            # "target": "new",
            "context": {
                "default_booking_id": self.id,
            },
            "domain": [("booking_id", "=", self.id)],
        }

    def action_confirm_booking(self):
        if self.weight <= 0:
            raise ValidationError("Weight must be Positive")
        if self.cost == 0:
            raise ValidationError("Please select shipping route")
        self.status = "confirmed"
        self.suggested_mode_ids.unlink()

    def action_reset_to_draft(self):
        self.status = "draft"

    def action_create_invoice(self):
        self.ensure_one()
        print(self.weight)
        print(self.cost_per_kg)
        self.env["account.move"].create(
            {
                "partner_id": self.sender_id.id,
                "move_type": "out_invoice",
                "invoice_line_ids": [
                    (
                        0,
                        0,
                        {
                            "product_id": self.product_id.id,
                            "quantity": self.weight,
                            "price_unit": self.cost_per_kg,
                        },
                    )
                ],
                "booking_id": self.id,
                "currency_id": self.currency_id.id,
                "invoice_date": datetime.now(),
                "invoice_date_due": datetime.now() + timedelta(days=30),
            }
        )
        self.status = "invoiced"

    def action_show_invoice(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Invoice",
            "res_model": "account.move",
            "view_mode": "form",
            "target": "current",
            "res_id": self.invoice_ids[0].id,
        }

    def action_assign_delivery_partner(self):
        if self.payment_status != "paid":
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": "Payment",
                    "type": "danger",
                    "message": "First you have to pay full payment.",
                },
            }
    
        return {
            "type": "ir.actions.act_window",
            "name": "Assign Delivery Agent",
            "res_model": "assign.delivery.partner",
            "view_mode": "form",
            "target": "new",
        }

    @api.depends("invoice_ids.payment_state")
    def _compute_payment_status(self):
        for rec in self:
            if rec.invoice_ids:
                if rec.invoice_ids.payment_state == "paid":
                    rec.payment_status = "paid"
                else:
                    rec.payment_status = "pending"
            else:
                rec.payment_status = "pending"