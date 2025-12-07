from odoo import fields,models,api

class ShippingRouteReport(models.Model):
    _name = 'shipping.route.report'
    _description = 'Shipping Route Report'
    _auto = False
    _rec_name = 'route_id'
    _order = 'route_id'

    booking_id = fields.Many2one('courier.booking', required=True, readonly=True)
    route_id = fields.Many2one('shipping.route', required=True, readonly=True)
    mode_id = fields.Many2one('shipping.mode', readonly=True)
    sender_id = fields.Many2one('res.partner', required=True, readonly=True)
    reciver_id = fields.Many2one('res.partner', readonly=True)
    delivery_estimated_days = fields.Integer(readonly=True)
    currency_id = fields.Many2one(
        comodel_name='res.currency',
        default=lambda self: self.env.user.company_id.currency_id.id,
        readonly=True,
    )
    cost = fields.Monetary(readonly=True)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('invoiced', 'Invoiced'),
            ('picked', 'Picked'),
            ('in_transit', 'In Transit'),
            ('out_for_delivery', 'Out for Delivery'),
            ('delivered', 'Delivered'),
            ('returned', 'Returned'),
        ],
        readonly=True,
        default='draft',
    )
    def action_open_courier_booking(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Courier Booking',
            'res_model': 'courier.booking',
            'view_mode': 'form',
            'res_id': self.booking_id.id,
        }

    def _select(self):
        select_ = f"""
        MIN(booking.id) AS id,
        booking.id AS booking_id,
        booking.sender_id AS sender_id,
        booking.receiver_id AS reciver_id,
        booking.route_id AS route_id,
        booking.selected_mode_id AS mode_id,
        booking.cost AS cost,
        booking.agent_id AS agent_id,
        booking.currency_id AS currency_id,
        booking.delivery_estimated_days AS delivery_estimated_days,
        booking.status AS state
        """
        return select_

    def _from(self):
        from_ = """
        courier_booking booking
        LEFT JOIN delivery_agent agent ON booking.agent_id = agent.id
        """
        return from_
    
    def _group_by(self):
        group_by_ = """
        booking.id,
        booking.sender_id,
        booking.receiver_id,
        booking.route_id,
        booking.selected_mode_id,
        booking.cost,
        booking.agent_id,
        booking.delivery_estimated_days,
        booking.status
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