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
import datetime
from datetime import datetime
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo.tools import DEFAULT_SERVER_DATE_FORMAT
from operator import itemgetter
from odoo.exceptions import ValidationError
from markupsafe import Markup
class AccountMove(models.Model):
    _inherit = 'dev.helpdesk.ticket'

#    overdue_days = fields.Float(string="Overdue Day", compute='_compute_duration', readonly=False)
#    @api.depends('invoice_date_due')
#    def _compute_duration(self):
#        days = False
#        for each in self:
#            days = each.invoice_date_due - datetime.datetime.now().date()
#            each.overdue_days = -days.days




#      ___________________merge tickets____________________

    ticket_id = fields.Many2one('dev.helpdesk.ticket', string='Ticket')
    merge_ticket_count = fields.Integer('Ticket count', compute='_get_ticket_count')
    
    def _get_ticket_count(self):
        for ticket in self:
            ticket_ids = self.env['dev.helpdesk.ticket'].search([('ticket_id','=',ticket.id)])
            ticket.merge_ticket_count = len(ticket_ids)
    
    def action_view_tickets(self):
        ticket_ids = self.env['dev.helpdesk.ticket'].search([('ticket_id','=',self.id)])
        action = self.env["ir.actions.actions"]._for_xml_id("dev_all_in_one_helpdesk.action_tickets_view")
        if len(ticket_ids) > 1:
            action['domain'] = [('id', 'in', ticket_ids.ids)]
        elif len(ticket_ids) == 1:
            form_view = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = ticket_ids.id
        else:
            action = {'type': 'ir.actions.act_window_close'}

        context = {
            'create': 0,
            'edit':0,
        }
        action['context'] = context
        return action






#   _____________________helpdesk sub ticket__________________
    parent_id = fields.Many2one('dev.helpdesk.ticket', string='Parent')
    allow_subticket = fields.Boolean('Allow Subticket', compute='_check_allow_subticket')
    sub_ticket_count = fields.Integer('Sub Tickets', compute='_get_sub_ticket_count')
    
    def _get_sub_ticket_count(self):
        for ticket in self:
            ticket_ids = self.env['dev.helpdesk.ticket'].search([('parent_id','=',self.id)])
            ticket.sub_ticket_count = len(ticket_ids)
            
    @api.depends('company_id')
    def _check_allow_subticket(self):
        for ticket in self:
            if ticket.company_id.helpdesk_subticket:
                ticket.allow_subticket = True
            else:
                ticket.allow_subticket = False
    
    
    def action_view_sub_tickets(self):
        action = self.env.ref('dev_all_in_one_helpdesk.action_tickets_view').read()[0]
        ticket_ids = self.env['dev.helpdesk.ticket'].search([('parent_id','=',self.id)])
        if len(ticket_ids) > 1:
            action['domain'] = [('id', 'in', ticket_ids.ids)]
        elif ticket_ids:
            action['res_id'] = ticket_ids.id
            action['views'] = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
        else:
            action['views'] = [(self.env.ref('dev_all_in_one_helpdesk.form_ticket_view').id, 'form')]
            
        context={
            'default_parent_id':self.id,
            'default_name':self.name + ':',
            'default_subject_id':self.subject_id and self.subject_id.id or False,
            'default_partner_id':self.partner_id and self.partner_id.id or False,
            'default_email':self.email or '',
            'default_phone':self.phone or '',
            'default_type_id':self.type_id.id or False,
            'default_category_id':self.category_id and self.category_id.id or False,
            'default_sub_category_id':self.sub_category_id and self.sub_category_id.id or False,
            'default_source_id':self.source_id and self.source_id.id or False,
            'default_company_id':self.company_id and self.company_id.id or False,
            'default_team_id':self.team_id and self.team_id.id or False,
            'default_user_id':self.user_id and self.user_id.id or False,
            'default_assing_user_id':self.assing_user_id and self.assing_user_id.id or False,
            'default_priority':self.priority,
            'default_helpdesk_tag_ids':[(6,0, self.helpdesk_tag_ids.ids)]
        }
        action['context'] = context
        return action



#   ___________HELPDESK TICKET LIVECHAT_____________
    def _get_html_link(self, title=None):
        print("hiiiiiiiii====")
        """Generate the record html reference for chatter use.

        :param str title: optional reference title, the record display_name
            is used if not provided. The title/display_name will be escaped.
        :returns: generated html reference,
            in the format <a href data-oe-model="..." data-oe-id="...">title</a>
        :rtype: str
        """
        self.ensure_one()
        return Markup("<a href=# data-oe-model='%s' data-oe-id='%s'>%s</a>") % (
            self._name, self.id, title or self.display_name)

    chatbot_ticket_id = fields.Many2one('chatbot.script',string='Chatbot Script')


#   _______________________helpdesk start and end time__________________________
    start_date_flag = fields.Boolean(string='Start Date', default=False)
    
    def start_time(self):
        for data in self:
            if not data.company_id.project_id:
            
                raise ValidationError(_("Please define project in helpdesk configuration "))
                
            ana_line = []
            ana_line.append((0,0,{'date':fields.Date.today(),
                                  'project_id':data.company_id.project_id.id,
                                  
                                  'name':data.company_id.project_id.name,
                                  'start_date':fields.Datetime.now(),
                                  'ticket_id':self.id}))
            data.timesheet_ids = ana_line
            data.start_date_flag = True
        return True
    
    def stop_time(self):
        for data in self:
            analytic_line_id = self.env['account.analytic.line'].search([('ticket_id','=',self.id),
                                                                         ('start_date','!=',False),
                                                                          ('end_date','=',False)],limit=1)
            if analytic_line_id:
                analytic_line_id.end_date = fields.Datetime.now()
                data.start_date_flag = False
        return True






#     ______________________helpdesk stage history__________________
    stage_history_lines = fields.One2many('dev.stage.change.lines','ticket_id', string='Stage History')
    
    def apply_stage_change_history(self):
        for ticket in self:
            for line in ticket.stage_history_lines:
                if not line.date_out:
                    line.write({
                        'date_out':datetime.now(),
                        'date_out_by':ticket.env.user.id,
                    })
            ticket.env['dev.stage.change.lines'].create({
                'ticket_id':ticket.id,
                'date_in':datetime.now(),
                'date_in_by':ticket.env.user.id,
                'stage_id':ticket.stage_id.id,
            })
            
    def write(self,vals):
        res = super(AccountMove,self).write(vals)
        if 'stage_id' in vals:
            self.apply_stage_change_history()
        return res       

#      _____________________helpdesk solution________________
    solution_description = fields.Html(string='Solution')
    solution_document_ids = fields.One2many('ticket.solution.document','ticket_id',string='Solution Document')




#       _____________helpdesk signature______________
    signature_name = fields.Char(string='Full Name', tracking=True,copy=False)
    signature_date = fields.Datetime(string='Signature Date', tracking=True , copy=False)
    signature =  fields.Binary(string='Signature' , copy=False)





#     ______helpdesk portal cancel/close_______
    def cancel_stage(self):
        print ("self=======",self)
        return True
     


#    ___________helpdesk notification___________
    # @api.model
    # def create(self, vals):
    #     ticket_ids =  super(AccountMove, self).create(vals)
    #     template_id = self.env.ref('dev_all_in_one_helpdesk.mail_template_user_notification')
    #     if ticket_ids.company_id.notification_user_id:
    #         template_id.partner_to = ticket_ids.company_id.notification_user_id.partner_id.id
    #         template_id.send_mail(ticket_ids.id, True)
    #     return ticket_ids



#    ___________DOCUMENTS___________
    attachment_count = fields.Integer(compute='_get_attachment_count',string='Attchment Count')
    
    def _get_attachment_count(self):
        for ticket in self:
            att_ids = self.env['ir.attachment'].search([('res_id','=',ticket.id),('res_model','=','dev.helpdesk.ticket')])
            ticket.attachment_count = len(att_ids)
    
    def view_document(self):
        action = self.env.ref('base.action_attachment').read()[0]
        action['domain'] = [('res_id', '=', self.id),('res_model','=','dev.helpdesk.ticket')]
        return action
        
        
        
#  __________helpdesk due reminder________        
    due_date = fields.Date('Due Date')
    
    def get_due_date(self):
        if self.due_date:
            return self.due_date.strftime("%d-%m-%Y")
        else:
            return ''
            
            
#  __________helpdesk multi user________            
    multi_user_ids = fields.Many2many('res.users', string='Assign Multi Users')
    allow_multi_user = fields.Boolean('Allow Multi User', compute='_check_allow_multi_user')
    
    def _check_allow_multi_user(self):
        for ticket in self:
            ticket.allow_multi_user = False
            if ticket.company_id and ticket.company_id.allow_multi_user:
                ticket.allow_multi_user = True       
            
            
            
            
            
            
   


    @api.model
    def load_server_data_for_dashboard(self,vals={}):
        all_ticket ,close_ticket, done_ticket,open_tickt ,domain = [], [], [], [] ,[]
#        domain = [('move_type','=','out_invoice'),('state','=','posted')]
        date_val = vals.get('date_opt')

        def sd(date):
            return fields.Datetime.to_string(date)
        
        def previous_week_range(date):
            start_date = date + datetime.timedelta(-date.weekday(), weeks=-1)
            end_date = date + datetime.timedelta(-date.weekday() - 1)
            return {'start_date':start_date.strftime('%Y-%m-%d %H:%M:%S'), 'end_date':end_date.strftime('%Y-%m-%d %H:%M:%S')}

        if vals.get('user_id'):
            domain += [('user_id','=',int(vals.get('user_id')))]
        if vals.get('team_id'):
            domain += [('team_id','=',int(vals.get('team_id')))]
        if vals.get('partner_id'):
            domain += [('partner_id','=',int(vals.get('partner_id')))]

        start_date_ctx = self._context.get('DateFilterStartDate', False)
        end_date_ctx = self._context.get('DateFilterEndDate', False)

        today = fields.Date.today()
        this_week_end_date = fields.Date.to_string(fields.Date.from_string(datetime.datetime.today() + relativedelta(days=-today.weekday())) + datetime.timedelta(days=7))
#         this_week_end_date = sd(datetime.datetime.today() + relativedelta(days=-today.weekday())) + datetime.timedelta(days=7)
        week_ago = datetime.datetime.today() - datetime.timedelta(days=7)
        month_ago = (datetime.datetime.today() - relativedelta(months=1)).strftime('%Y-%m-%d %H:%M:%S')
        starting_of_year = datetime.datetime.now().date().replace(month=1, day=1)    
        ending_of_year = datetime.datetime.now().date().replace(month=12, day=31)

        if start_date_ctx and end_date_ctx:
            domain += [('create_date','>=',start_date_ctx),('create_date','<=',end_date_ctx)]
        if date_val and date_val == 'today':
            domain += [('create_date', '>=', datetime.datetime.strftime(date.today(),'%Y-%m-%d 00:00:00')),
             ('create_date', '<=', datetime.datetime.strftime(date.today(),'%Y-%m-%d 23:59:59'))]
        if date_val and date_val == 'yesterday':
            domain += [('create_date', '>=', datetime.datetime.strftime(date.today() - datetime.timedelta(days=1),'%Y-%m-%d 00:00:00')),
                       ('create_date', '<=', datetime.datetime.strftime(date.today() - datetime.timedelta(days=1),'%Y-%m-%d 23:59:59'))]
        if date_val and date_val == 'current_week':
            domain += [('create_date', '>=', sd(datetime.datetime.today() + relativedelta(days=-today.weekday()))), 
                       ('create_date', '<=', this_week_end_date)]
        if date_val and date_val == 'last_7_days':
            domain += [('create_date', '>=', sd(week_ago)), ('create_date', '<=', sd(datetime.datetime.today()))]
        if date_val and date_val == 'last_week':
            domain += [('create_date', '>=', previous_week_range(datetime.datetime.today()).get('start_date')), ('create_date', '<=', previous_week_range(datetime.datetime.today()).get('end_date'))]
        if date_val and date_val == 'current_month':
            domain += [
                       ("create_date", ">=", sd(today.replace(day=1))),
                       ("create_date", "<=", (today.replace(day=1) + relativedelta(months=1)).strftime('%Y-%m-%d 23:59:59'))
                    ]
        if date_val and date_val == 'current_year':
            domain += [
                       ("create_date", ">=", sd(starting_of_year)),
                       ("create_date", "<=", sd(ending_of_year)),
                    ]
#        all_invoice = self.search_read(domain,
#                     fields=['name','partner_id','invoice_date','invoice_date_due',
#                             'amount_total_signed','amount_residual','state','payment_state','overdue_days'],
#                     order="invoice_date_due desc")
        all_invoice = self.search_read(domain,
                     fields=['name','ticket_sequnce',
                             'subject_id','partner_id','email','team_id','user_id','stage_id','create_date'],
                     order="create_date desc")
                 
        open_stage_id = []
        if self.env.user.company_id.done_stage_id:
            open_stage_id.append(self.env.user.company_id.done_stage_id.id)
        if self.env.user.company_id.close_stage_id:
            open_stage_id.append(self.env.user.company_id.close_stage_id.id)
        if self.env.user.company_id.cancel_stage_id:
            open_stage_id.append(self.env.user.company_id.cancel_stage_id.id)
        
        for each in all_invoice:
            if each.get('stage_id')[0]:
                all_ticket.append(each)
            if each.get('stage_id')[0] == self.env.user.company_id.done_stage_id.id:
                done_ticket.append(each)
            if each.get('stage_id')[0] == self.env.user.company_id.close_stage_id.id:
                close_ticket.append(each)
            if each.get('stage_id')[0] not in open_stage_id:
                open_tickt.append(each)

        return {
            'all_invoices':all_invoice,
            'done_ticket': done_ticket,
            'close_ticket': close_ticket,
            'all_ticket': all_ticket,
            'open_tickt':open_tickt,
            'records_body': all_ticket , # all_ticket + cancel_tickt
#            'overdue_amount': sum(item.get('amount_residual') for item in all_invoice),
#            'journals': self.env['account.journal'].sudo().search_read([('company_id','=',vals.get('company_id')),
#                                                                          ('type','in',['bank','cash'])],fields=['name'])
        }
    
    @api.model
    def load_users_and_partners(self):
        return{
               'partners': self.env['res.partner'].sudo().search_read([],['name']),
               'users': self.env['res.users'].sudo().search_read([],['name']),
               'teams': self.env['dev.helpdesk.team'].sudo().search_read([],['name']),
            }
    
    def action_activity_mark_as_done(self):
        res = self.action_done()
        return res

    def action_done_and_schedule_next(self, vals):
        rec_id = self.sudo().create({
            'activity_type_id': vals.get('activity_type'),
            'date_deadline' : vals.get('due_date'),
            'user_id': vals.get('user_id'),
            'summary': vals.get('summary') or '',
            'res_model_id':self.res_model_id.id,
            'res_id': self.res_id,
        })
        res = self.action_done()
        return rec_id

    def action_send_email_by_dashboard(self):
        res = self.action_invoice_sent()
        composer = self.env['mail.compose.message'].with_context({
            'default_composition_mode': 'comment',
            'default_model': res.get('context').get('default_model'),
            'default_res_id': res.get('context').get('default_res_id'),
            'template_id': self.env['mail.template'].browse(res.get('default_template_id')).id or False,
        }).with_user(self.user_id).create({
            'partner_ids': [(4, self.partner_id.id)]
        })
        rec_id = self.env['account.invoice.send'].with_context({'active_ids':[self.id]}).create({
                                                          'is_email': self.env.company.invoice_is_email,
                                                          'is_print': self.env.company.invoice_is_print,
                                                          'invoice_ids' : [self.id],
                                                          'composer_id': composer.id,
                                                          'template_id': self.env['mail.template'].browse(res.get('context').get('default_template_id')).id or False,
                                                    })
        rec_id.onchange_template_id()
        email_send = rec_id.send_and_print_action()
        return True
    
    def action_create_payment_from_dashboard(self,vals):
        account_payment_obj = self.env['account.payment']
        account_journal_obj = self.env['account.journal'].browse(vals.get('journal_id'))
        if account_journal_obj:
            payment_id = account_payment_obj.create({
                'payment_type': 'inbound',
                'partner_id': self.partner_id.id,
                'partner_type': 'customer',
                'ref':self.name,
                'journal_id': account_journal_obj.id or False,
                'amount': vals.get('amount'),
                'payment_method_id': account_journal_obj.inbound_payment_method_ids.id,
            })
            payment_id.action_post()
            self.dev_payment_reconcile(payment_id, [self.id])
        return True
    
    def dev_payment_reconcile(self,payment,invoice_ids):
        if payment and invoice_ids:
            invoice_ids = self.env['account.move'].browse(invoice_ids)
            domain = [('account_internal_type', 'in', ('receivable', 'payable')), ('reconciled', '=', False)]
            payment_lines = payment.line_ids.filtered_domain(domain)
            invoice_move_line = self.env['account.move.line']
            for inv in invoice_ids:
                invoice_move_line += inv.line_ids.filtered_domain(domain)
            (payment_lines + invoice_move_line).reconcile()
            
            
            
            
            
            
            
#     ______________dev_sale_helpdesk________________     
            
    sale_count = fields.Integer(string='Sale Orders', compute='_compute_sale_order_count')
    sale_id = fields.Many2one('sale.order', string='Sale Order')
    sale_ticket_flag = fields.Boolean(string='Sale Ticket Flag')


    def _compute_sale_order_count(self):
        for order in self:
            sale_ids = self.env['sale.order'].search([('sale_ticket_id','=',self.id)])
            order.sale_count = len(sale_ids)

    def action_view_sale_order(self):
        action = self.env.ref('sale.action_quotations_with_onboarding').read()[0]
        sale_ids = self.env['sale.order'].search([('sale_ticket_id','=',self.id)])
        if len(sale_ids) > 1:
            action['domain'] = [('id', 'in', sale_ids.ids)]
        elif sale_ids:
            action['views'] = [(self.env.ref('sale.view_order_form').id, 'form')]
            action['res_id'] = sale_ids.id
        return action

    def get_product_sale_id(self):
        so_line = []
        for line in self.product_lines:
            print("line=======", line)
            so_line.append({
                'product_id': line.product_id.id if line.product_id else False,
                'product_template_id': line.product_id.product_tmpl_id.id if line.product_id else False,
                'name': line.name,
                'product_uom': line.uom_id.id if line.uom_id else False,
                'price_unit': line.product_id.list_price if line.product_id else 0.0,
                'product_uom_qty': line.quantity,
            })
        order_lines_data = [fields.Command.clear()]
        for line in so_line:
            order_lines_data.append(fields.Command.create(line))
        print("order_lines_data=========", order_lines_data)
        return order_lines_data

    def create_sale_order(self):
        print("Creating sale order")
        for data in self:
            print("data=======", data)
            all_product = self.get_product_sale_id()
            sale_order = self.env['sale.order'].create({
                'partner_id': self.partner_id.id if self.partner_id else False,
                'sale_ticket_id': self.id,
                'order_line': all_product,  # You can directly set the order lines here
            })
            return {
                'name': _('Sale Order'),
                'view_mode': 'form',
                'res_model': 'sale.order',
                'view_id': self.env.ref('sale.view_order_form').id,
                'type': 'ir.actions.act_window',
                'res_id': sale_order.id,  # Link to the created sale order
                'target': 'new'
            }
            
#================dev_helpdesk_purchase=================            
    po_count = fields.Integer(string='Purchase Orders', compute='_compute_po_count')
    purchase_id = fields.Many2one('purchase.order', string='Purchase Order')
    purchase_ticket_flag = fields.Boolean(string='Purchase Ticket Flag')
#    
#    
    def _compute_po_count(self):
        for order in self:
            purchase_ids = self.env['purchase.order'].search([('purchase_ticket_id','=',self.id)])
            order.po_count = len(purchase_ids)
#            
    def action_view_purchase_order(self):
        action = self.env.ref('purchase.purchase_rfq').read()[0]
        purchase_ids = self.env['purchase.order'].search([('purchase_ticket_id','=',self.id)])
        if len(purchase_ids) > 1:
            action['domain'] = [('id', 'in', purchase_ids.ids)]
        elif purchase_ids:
            action['views'] = [(self.env.ref('purchase.purchase_order_form').id, 'form')]
            action['res_id'] = purchase_ids.id
        return action

    def get_product_id(self):
        so_line = []
        for line in self.product_lines:
            so_line.append((0,0,{
                'product_id':line.product_id and line.product_id.id,
                'name':line.name,
                'product_uom':line.uom_id and line.uom_id.id or False ,
                'price_unit':line.product_id.list_price,
                'product_qty':line.quantity,
                }))
        return so_line
       
    def create_po_order(self):
        for data in self:
            return {
                'name': _('Purchase Order'),
                'view_mode': 'form',
                'res_model': 'purchase.order',
                'view_id': self.env.ref('purchase.purchase_order_form').id,
                'type': 'ir.actions.act_window',
                'context': {
                            'default_partner_id': self.partner_id and self.partner_id.id or False,
                            'default_order_line': self.get_product_id(),
                            'default_purchase_ticket_id':self.id,
                            'default_date_planned': fields.Date.today()
                            },
                'target': 'new'
            }
                    
                    
#===========dev_crm_helpdesk =================
    lead_count = fields.Integer(string='Lead Orders', compute='_compute_lead_count')
    lead_id = fields.Many2one('crm.lead', string='Lead')
    lead_ticket_flag = fields.Boolean(string='Lead Ticket Flag')
    
    
    def _compute_lead_count(self):
        for order in self:
            lead_ids = self.env['crm.lead'].search([('ticket_id','=',self.id)])
            order.lead_count = len(lead_ids)
            
    def action_view_lead(self):
        action = self.env.ref('crm.crm_lead_all_leads').read()[0]
        lead_ids = self.env['crm.lead'].search([('ticket_id','=',self.id)])
        if len(lead_ids) > 1:
            action['domain'] = [('id', 'in', lead_ids.ids)]
        elif lead_ids:
            action['views'] = [(self.env.ref('crm.crm_lead_view_form').id, 'form')]
            action['res_id'] = lead_ids.id
        return action
    
    def create_lead(self):
        for data in self:
            return {
                'name': _('Leads'),
                'view_mode': 'form',
                'res_model': 'crm.lead',
                'view_id': self.env.ref('crm.crm_lead_view_form').id,
                'type': 'ir.actions.act_window',
                'context': {'default_name': self.name,
                            'default_partner_id': self.partner_id and self.partner_id.id or False,
                            'default_email_from': self.email,
                            'default_ticket_id': self.id,
                            },
                'target': 'new'
            }
            
#======dev_invoice_helpdesk==========            
    inv_count = fields.Integer(string='Invoice Count', compute='_compute_inv_count')
    invoice_id = fields.Many2one('account.move', string='Invoice')
    invoice_ticket_flag = fields.Boolean(string='Invoice Ticket Flag')

    def _compute_inv_count(self):
        for order in self:
            invoice_ids = self.env['account.move'].search([('invoice_ticket_id','=',self.id)])
            order.inv_count = len(invoice_ids)


    def action_view_invoice(self):
        action = self.env.ref('account.action_move_out_invoice_type').read()[0]
        invoice_ids = self.env['account.move'].search([('invoice_ticket_id','=',self.id)])
        if len(invoice_ids) > 1:
            action['domain'] = [('id', 'in', invoice_ids.ids)]
        elif invoice_ids:
            action['views'] = [(self.env.ref('account.view_move_form').id, 'form')]
            action['res_id'] = invoice_ids.id
        return action

    def get_invoice_product(self):
        inv_line = []
        for line in self.product_lines:
            inv_line.append((0,0,{
                'product_id':line.product_id.id,
                'quantity':line.quantity,
                'name':line.name,
                'product_uom_id':line.uom_id and line.uom_id.id or False ,
                'price_unit':line.product_id.list_price,
                'tax_ids':line.product_id.taxes_id and line.product_id.taxes_id.ids or False ,
                'display_type':'product',
                'currency_id': self.env.user.company_id.currency_id.id,
                }))
        return inv_line
       
    def create_inv(self):
        for data in self:
            journal_pool = self.env['account.journal'].sudo()
            journal_id = journal_pool.search([('type','=','sale')],limit=1)
            return {
                'name': _('Invoice'),
                'view_mode': 'form',
                'res_model': 'account.move',
                'view_id': self.env.ref('account.view_move_form').id,
                'type': 'ir.actions.act_window',
                'context': {
                            'default_partner_id': self.partner_id and self.partner_id.id or False,
                            'default_invoice_line_ids': self.get_invoice_product(),
                            'default_invoice_ticket_id':self.id,
                            'default_move_type':'out_invoice',
                            'journal_id': journal_id and journal_id.id or False,
                            'currency_id': self.env.user.company_id.currency_id.id,
                            },
                'target': 'new'
            }

#========dev_helpdesk_product=======

    product_lines = fields.One2many('dev.helpdesk.product.lines','ticket_id', string='Requisition Lines')
    allow_product = fields.Boolean('Allow Product', compute='_check_allow_product')
    
    @api.depends('company_id')
    def _check_allow_product(self):
        for ticket in self:
            ticket.allow_product = False
            if ticket.company_id and ticket.company_id.manage_product:
                ticket.allow_product = True
    
    def get_product_name(self,product_lines):
        name = ''
        if product_lines:
            for line in product_lines:
                if name:
                    name += ', '+ line.product_id.name
                else:
                    name += line.product_id.name
        return name


class dev_helpdesk_product_lines(models.Model):
    _name = 'dev.helpdesk.product.lines'
    
    product_id = fields.Many2one('product.product', string='Product', required="1")
    name = fields.Text('Description')
    quantity = fields.Float('Quantity', default=1)
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure')
    uom_category_id = fields.Many2one('uom.category', string='UoM Category')
    ticket_id = fields.Many2one('dev.helpdesk.ticket', string='Ticket')  
    
    @api.onchange('product_id')
    def onchange_product_id(self):
        if self.product_id:
            self.name = self.product_id.display_name or self.product_id.name or ''
            self.uom_id = self.product_id.uom_po_id and self.product_id.uom_po_id.id or False
            self.uom_category_id = self.product_id.uom_po_id.category_id.id or False            
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
