from odoo import fields,models
from odoo.exceptions import UserError

class CostmerInformation(models.TransientModel):
    _name = 'customer.information'
    _description = 'Customer Information'

    customer_id = fields.Many2one(comodel_name='res.partner', required=True)
    delivery_proof = fields.Binary()
    signeture = fields.Image()

    def update_courier_booking(self):
        if self.delivery_proof == False and self.signeture == False:
            raise UserError("Please give any one of the proof")

        active_id = self.env['courier.tracking'].browse(self.env.context.get('active_id'))

        active_id.booking_id.receiver_id = self.customer_id.id
        active_id.booking_id.delivery_proof = self.delivery_proof
        active_id.signature = self.signeture
        active_id.action_delivered()