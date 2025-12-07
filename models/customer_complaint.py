from odoo import fields, models, api
from odoo.exceptions import UserError


class CustomerComplaint(models.Model):
    _name = "customer.complaint"
    _description = "Costomer Complaints"
    _rec_name = "booking_id"

    booking_id = fields.Many2one(comodel_name="courier.booking")
    complaint_category = fields.Selection(
        [
            ("delay", "Delay"),
            ("damage", "Damage"),
            ("wrong_delivery", "Wrong Delivery"),
            ("payment_issue", "Payment Issue"),
        ]
    )
    description = fields.Char()
    attachment = fields.Binary()
    ticket_number = fields.Char(default="New")
    assigned_to = fields.Many2one(comodel_name="delivery.agent")
    status = fields.Selection(
        [
            ("open", "Open"),
            ("in_progress", "In Progress"),
            ("resolved", "Resolved"),
            ("closed", "Closed"),
        ],
        default="open",
    )

    priority = fields.Selection(
        [("low", "Low"), ("medium,", "Medium"), ("high", "High")]
    )

    resolution_deadline = fields.Datetime()
    internal_notes = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals["ticket_number"] = self.env["ir.sequence"].next_by_code(
                "complaint.ticket.sequence"
            )
        return super().create(vals_list)

    def action_resolved(self):
        self.status = "resolved"

    def action_in_progress(self):
        if bool(self.assigned_to) != True:
            raise UserError("First assign the agent for taking complaint")
        self.status = "in_progress"

    def action_closed(self):
        self.status = "closed"

    @api.constrains("complaint_category")
    def _check_attachment(self):
        if self.attachment == False and self.complaint_category == "damage":
            raise UserError("Please upload attachment")
