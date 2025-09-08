# -*- coding: utf-8 -*-
from odoo import _, models, fields

class ChatbotScriptStepTicketLivechat(models.Model):
    _inherit = 'chatbot.script.step'

    step_type = fields.Selection(
        selection_add=[('create_ticket', 'Create Ticket')], ondelete={'create_ticket': 'cascade'}
    )

    def _chatbot_crm_prepare_ticket_values(self, discuss_channel, description):
        return {
            'name': _("%s's New Ticket", self.chatbot_script_id.title),
            'partner_id': self.env.user.partner_id.id,  # Assuming the user is logged in
            'email': self.env.user.partner_id.email,
            'phone': self.env.user.partner_id.phone,
            'notes': description + discuss_channel._get_channel_history(),
            'chatbot_ticket_id': self.chatbot_script_id.id,
        }

    def _process_step(self, discuss_channel):
        self.ensure_one()

        posted_message = super()._process_step(discuss_channel)

        if self.step_type == 'create_ticket':
            self._process_step_create_ticket(discuss_channel)

        return posted_message

    def _process_step_create_ticket(self, discuss_channel):
        """ When reaching a 'create_ticket' step, we extract the relevant information: visitor's
        email, phone and conversation history to create a dev.helpdesk.ticket. """

        customer_values = self._chatbot_prepare_customer_values(
            discuss_channel, create_partner=False, update_partner=True)

        create_values = self._chatbot_crm_prepare_ticket_values(
            discuss_channel, customer_values['description'])
        print("self---------",create_values)
        # Create the helpdesk ticket
        self.env['dev.helpdesk.ticket'].create(create_values)
