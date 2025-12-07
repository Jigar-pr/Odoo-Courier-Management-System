from odoo import fields, models, api

class ShippingModeReport(models.Model):
    _name = "shipping.mode.report"
    _description = "Shipping Mode Report"
    _auto = False
    _rec_name = "booking_id"    

    booking_id = fields.Many2one(
        comodel_name="courier.booking", required=True, readonly=True
    )
    mode_id = fields.Many2one(comodel_name="shipping.mode", readonly=True)
    sender_id = fields.Many2one(
        comodel_name="res.partner", readonly=True, required=True
    )
    reciver_id = fields.Many2one(comodel_name="res.partner", readonly=True)
        cost = fields.Monetary(readonly=True)
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        default=lambda self: self.env.user.company_id.currency_id.id,
        readonly=True,
    )
    delivery_estimated_days = fields.Integer(readonly=True)
    # color = fields.Integer(readonly="1")
    # rout_id = fields.Many2one(comodel_name="shipping.route", readonly=True)
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("invoiced", "Invoiced"),
            ("picked", "Picked"),
            ("in_transit", "In Transit"),
            ("out_for_delivery", "Out for Delivery"),
            ("delivered", "Delivered"),
            ("returned", "Returned"),
        ],
        readonly=True,
        default="draft",
    )

    def action_open_courier_booking(self):
        return {
            "type": "ir.actions.act_window",
            "name": "Courier Booking",
            "res_model": "courier.booking",
            "view_mode": "form",
            "res_id": self.booking_id.id,   
        }

    def _select(self):
        select_ = f"""
        MIN(booking.id) AS id,
        booking.id AS booking_id,
        booking.sender_id AS sender_id,
        booking.receiver_id AS reciver_id,
        booking.selected_mode_id AS mode_id,
        booking.cost AS cost,
        booking.currency_id AS currency_id,
        booking.delivery_estimated_days AS delivery_estimated_days,
        booking.status AS state,
        booking.agent_id AS agent_id
        """
        return select_

    def _from(self):
        return f"""
        courier_booking booking
        LEFT JOIN shipping_mode mode ON booking.selected_mode_id = mode.id
        """
    
    def _group_by(self):
        return f"""
            booking.id,
            booking.selected_mode_id,
            booking.sender_id,
            booking.receiver_id,
            booking.status,
            booking.agent_id,
            booking.delivery_estimated_days,
            booking.currency_id,
            booking.cost
        """

    def _query(self):
        return f"""
        SELECT {self._select()}
        FROM {self._from()}
        GROUP BY {self._group_by()}
        """

    @property
    def _table_query(self):
        return self._query()