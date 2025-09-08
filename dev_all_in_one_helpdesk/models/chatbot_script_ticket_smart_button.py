# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields

class ChatbotScript(models.Model):
    _inherit = 'chatbot.script'

    ticket_count = fields.Integer(
        string='Generated Ticket Count', compute='_compute_ticket_count'
    )

    def _compute_ticket_count(self):
        for script in self:
            # Count the tickets related to this chatbot script
            ticket_data = self.env['dev.helpdesk.ticket'].search_count([('chatbot_ticket_id', '=', script.id)])
            script.ticket_count = ticket_data

    def action_view_ticket(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('dev_all_in_one_helpdesk.action_tickets_view')
        action['domain'] = [('chatbot_ticket_id', '=', self.id)]  # Use chatbot_ticket_id for filtering
        action['context'] = {'create': False}
        return action
