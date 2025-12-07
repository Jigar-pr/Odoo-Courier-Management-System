from odoo import fields, models, api


class CustomerComplaintReport(models.Model):
    _name = "customer.complaint.report"
    _description = "Customer Complaint Report"
    _auto = False
    _rec_name = 'ticket_number'

    booking_id = fields.Many2one(
        comodel_name="courier.booking", required=True, readonly=True
    )
    ticket_number = fields.Char(readonly=True)
    complaint_category = fields.Selection(
        [
            ("delay", "Delay"),
            ("damage", "Damage"),
            ("wrong_delivery", "Wrong Delivery"),
            ("payment_issue", "Payment Issue"),
        ],
        readonly=True,
    )
    agent_id = fields.Many2one(comodel_name='delivery.agent', readonly=True)
    assigned_to = fields.Many2one(comodel_name="delivery.agent", readonly=True)
    status = fields.Selection(
        [
            ("open", "Open"),
            ("in_progress", "In Progress"),
            ("resolved", "Resolved"),
            ("closed", "Closed"),
        ],
        default="open",
        readonly=True,
    )
    priority = fields.Selection(
        [("low", "Low"), ("medium,", "Medium"), ("high", "High")], readonly=True
    )
    resolution_deadline = fields.Datetime(readonly=True)

    def action_open_customer_complaint_report(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Customer Complaints',
            'res_model': 'customer.complaint',
            'view_mode': 'form',
            'res_id': self.id
        }

    def _select(self):
        return f"""
            MIN(complaint.id) AS id,
            complaint.booking_id AS booking_id,
            complaint.ticket_number AS ticket_number,
            complaint.complaint_category AS complaint_category,
            complaint.assigned_to AS assigned_to,
            complaint.status AS status,
            complaint.resolution_deadline AS resolution_deadline,
            complaint.priority AS priority
        """

    def _from(self):
        return f"""
        customer_complaint complaint
        LEFT JOIN courier_booking booking ON booking.id = complaint.booking_id
        """

    def _group_by(self):
        group_by_ = """
        complaint.id,
        complaint.booking_id,
        complaint.ticket_number,
        complaint.complaint_category,
        complaint.assigned_to,
        complaint.status,
        complaint.resolution_deadline,
        complaint.priority
        """
        return group_by_

    def _query(self):
        query = f"""
        SELECT {self._select()}
        FROM {self._from()}
        GROUP BY {self._group_by()}
        """
        return query

    @property
    def _table_query(self):
        return self._query()