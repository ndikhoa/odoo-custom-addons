# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from html import escape as html_escape
from odoo.tools import html2plaintext
from markupsafe import Markup

class DiscussChannel(models.Model):
    _inherit = 'discuss.channel'

    def execute_command_helpdesk(self, **kwargs):
        """
        Handle the /ticket command to create a new ticket.
        """
        key = kwargs['body']
        ticket_command = "/ticket"
        if key.strip() == ticket_command:
            msg = _(
                "Create a new ticket: "
                "%(pre_start)s%(ticket_command)s %(i_start)sticket title%(i_end)s%(pre_end)s",
                ticket_command=ticket_command,
                pre_start=Markup("<pre>"),
                pre_end=Markup("</pre>"),
                i_start=Markup("<i>"),
                i_end=Markup("</i>"),
            )
        else:
            lead = self._create_helpdesk_ticket(self.env.user.partner_id, key)
            msg = _("Created a new ticket: %s", lead._get_html_link())
        self.env.user._bus_send_transient_message(self, msg)
        

    def _create_helpdesk_ticket(self, partner, key):
        """
        Create a new helpdesk ticket with the given title.
        """
        ticket_title = key.strip()
        if ticket_title:
            ticket_vals = {
                'name': html2plaintext(key[7:]),
                'partner_id': partner.id, 
                'email': partner.email,
                'phone':partner.phone,  
                'user_id': False, 
                'notes': self._get_channel_history(),
            }

            ticket = self.env['dev.helpdesk.ticket'].create(ticket_vals)
            return ticket
        return None

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
