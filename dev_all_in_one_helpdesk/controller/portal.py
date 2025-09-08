# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################
from collections import OrderedDict
from odoo import fields, http, _, SUPERUSER_ID
from odoo.exceptions import AccessError, MissingError
from odoo.http import request
# from odoo.addons.portal.controllers.mail import _message_post_helper
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager, get_records_pager
from odoo.osv import expression
import werkzeug
from datetime import datetime, date
from odoo.tools import groupby as groupbyelem
from operator import itemgetter
from datetime import timedelta
from dateutil.relativedelta import relativedelta
import base64
from odoo.osv.expression import OR
from odoo.tools.misc import get_lang


class Rating(http.Controller):

    @http.route('/rate/<string:token>/<int:rate>', type='http', auth="public", website=True)
    def action_open_rating(self, token, rate, **kwargs):
        if rate not in (1, 3, 5):
            raise ValueError(_("Incorrect rating: should be 1, 3 or 5 (received %d)"), rate)

        rating, record_sudo = self._get_rating_and_record(token)
        record_sudo.rating_apply(
            rate,
            rating=rating,
            feedback=_('Customer rated “%s”.', record_sudo.display_name),
            subtype_xmlid=None,
            notify_delay_send=True,
        )

        lang = rating.partner_id.lang or get_lang(request.env).code
        return request.env['ir.ui.view'].with_context(lang=lang)._render_template('rating.rating_external_page_submit', {
            'rating': rating,
            'token': token,
            'rate_names': {
                5: _("Satisfied"),
                3: _("Okay"),
                1: _("Dissatisfied"),
            },
            'rate': rate,
        })

    def _get_rating_and_record(self, token):
        rating_sudo = request.env['rating.rating'].sudo().search([('access_token', '=', token)])
        if not rating_sudo:
            raise werkzeug.exceptions.NotFound()

        record_sudo = request.env[rating_sudo.res_model].sudo().browse(rating_sudo.res_id)
        if not record_sudo.exists():
            raise werkzeug.exceptions.NotFound()
        return rating_sudo, record_sudo

class CustomerPortal(CustomerPortal):
#    def _prepare_portal_layout_values(self):
#        values = super(CustomerPortal, self)._prepare_portal_layout_values()
#        user = request.env.user.partner_id
#        helpdesk_ticket = request.env['dev.helpdesk.ticket']
#        ticket_count = helpdesk_ticket.search_count(['|','|',('partner_id', '=',request.env.user.partner_id.id),('assing_user_id','=',request.env.user.id),('user_id','=',request.env.user.id)])
#        values.update({
#            'ticket_count': ticket_count,
#        })
#        return values

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        user = request.env.user.partner_id
        helpdesk_ticket = request.env['dev.helpdesk.ticket']
        ticket_count = helpdesk_ticket.search_count(['|','|',('partner_id', '=',request.env.user.partner_id.id),('assing_user_id','=',request.env.user.id),('user_id','=',request.env.user.id)])
        values.update({
            'ticket_count': ticket_count,
        })
        return values
        
    
    
    @http.route(['/my/ticket', '/my/ticket/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_expense(self, page=1, date_begin=None, date_end=None, sortby=None,filterby=None,groupby='none',search=None,search_in=None, **kw):
        values = self._prepare_portal_layout_values()
        helpdesk_ticket = request.env['dev.helpdesk.ticket']
        domain = ['|','|',('partner_id', '=',request.env.user.partner_id.id),('assing_user_id','=',request.env.user.id),('user_id','=',request.env.user.id)]

        searchbar_sortings = {
            'ticket_sequnce': {'label': _('Number'), 'order': 'ticket_sequnce desc'},
			'name': {'label': _('Name'), 'order': 'name desc'},
        }

        # default sortby order
        if not sortby:
            sortby = 'ticket_sequnce'

		
        today = fields.Date.today()
        this_week_end_date = fields.Date.to_string(fields.Date.from_string(today) + timedelta(days=7))
        week_ago = datetime.today() - timedelta(days=7)
        month_ago = (datetime.today() - relativedelta(months=1)).strftime('%Y-%m-%d %H:%M:%S')
        starting_of_year = datetime.now().date().replace(month=1, day=1)    
        ending_of_year = datetime.now().date().replace(month=12, day=31)

        def sd(date):
        	return fields.Datetime.to_string(date)
        def previous_week_range(date):
        	start_date = date + timedelta(-date.weekday(), weeks=-1)
        	end_date = date + timedelta(-date.weekday() - 1)
        	return {'start_date':start_date.strftime('%Y-%m-%d %H:%M:%S'), 'end_date':end_date.strftime('%Y-%m-%d %H:%M:%S')}
		
        searchbar_filters = {
            'all': {'label': _('All'), 'domain': []},
            'today': {'label': _('Today'), 'domain': [('date_deadline', '>=', datetime.strftime(date.today(),'%Y-%m-%d 00:00:00')),('date_deadline', '<=', datetime.strftime(date.today(),'%Y-%m-%d 23:59:59'))]},
            'yesterday':{'label': _('Yesterday'), 'domain': [('date_deadline', '>=', datetime.strftime(date.today() - timedelta(days=1),'%Y-%m-%d 00:00:00')),('date_deadline', '<=', datetime.strftime(date.today(),'%Y-%m-%d 23:59:59'))]},
            'week': {'label': _('This Week'),
                     'domain': [('date_deadline', '>=', sd(datetime.today() + relativedelta(days=-today.weekday()))), ('date_deadline', '<=', this_week_end_date)]},
            'last_seven_days':{'label':_('Last 7 Days'),
                         'domain': [('date_deadline', '>=', sd(week_ago)), ('date_deadline', '<=', sd(datetime.today()))]},
            'last_week':{'label':_('Last Week'),
                         'domain': [('date_deadline', '>=', previous_week_range(datetime.today()).get('start_date')), ('date_deadline', '<=', previous_week_range(datetime.today()).get('end_date'))]},
            
            'last_month':{'label':_('Last 30 Days'),
                         'domain': [('date_deadline', '>=', month_ago), ('date_deadline', '<=', sd(datetime.today()))]},
            'month':{'label': _('This Month'),
                    'domain': [
                       ("date_deadline", ">=", sd(today.replace(day=1))),
                       ("date_deadline", "<", (today.replace(day=1) + relativedelta(months=1)).strftime('%Y-%m-%d 00:00:00'))
                    ]
                },
            'year':{'label': _('This Year'),
                    'domain': [
                       ("date_deadline", ">=", sd(starting_of_year)),
                       ("date_deadline", "<=", sd(ending_of_year)),
                    ]
                }
        }

		
        if not filterby:
        	filterby = 'all'
        domain += searchbar_filters[filterby]['domain'] 

        sort_order = searchbar_sortings[sortby]['order']
	
        searchbar_groupby = {
            'none': {'input': 'none', 'label': _('All')},
            'partner_id': {'input': 'partner_id', 'label': _('Customer')},
            'type_id': {'input': 'type_id', 'label': _('Ticket Type')},
            
        }
        
        # count for pager
        exp_count = helpdesk_ticket.search_count(domain)


        searchbar_inputs = {
#            'ticket_sequnce': {'input': 'ticket_sequnce', 'label': _('Search in Number')},
            'name': {'input': 'name', 'label': _('Search in Name')},
			'partner_id': {'input': 'partner_id', 'label': _('Search in Customer')},
            'all': {'input': 'all', 'label': _('Search in All')},
        }
        if not search_in:
            search_in = 'name'
		# search
#         if search and search_in:
#         	search_domain = []
# #        	if search_in in ('ticket_sequnce', 'all'):
# #        		search_domain = OR([search_domain, ['|', ('ticket_sequnce', 'ilike', search)]])
#         	if search_in in ('name', 'all'):
#         		search_domain = OR([search_domain, [('name', 'ilike', search)]])
#         	if search_in in ('partner_id', 'all'):
#         		search_domain = OR([search_domain, [('partner_id', 'ilike', search)]])
#         	domain += search_domain

        if search and search_in:
            search_domain = []
            if search_in in ('ticket_sequnce'):
                search_domain = [('ticket_sequnce', 'ilike', search)]
            if search_in in ('name'):
                search_domain = [('name', 'ilike', search)]  #OR([search_domain, [('name', 'ilike', search)]])
            if search_in in ('partner_id'):
                search_domain = [('partner_id', 'ilike', search)]
            if search_in in ('all'):
                search_domain = ['|','|',('name', 'ilike', search),('partner_id', 'ilike', search)]
            domain += search_domain
        
        # make pager
        pager = portal_pager(
            url="/my/ticket",
            url_args={'date_begin': date_begin, 'date_end': date_end, 'sortby': sortby,'search_in': search_in,'search': search},
            total=exp_count,
            page=page,
            step=self._items_per_page
        )
        expense = helpdesk_ticket.search(domain, order=sort_order, limit=self._items_per_page, offset=pager['offset'])
        request.session['my_contact_history'] = expense.ids[:100] 
	
        if groupby == 'partner_id':
        	grouped_expense = [request.env['dev.helpdesk.ticket'].concat(*g) for k, g in groupbyelem(expense, itemgetter('partner_id'))]
        elif groupby == 'type_id':
        	grouped_expense = [request.env['dev.helpdesk.ticket'].concat(*g) for k, g in groupbyelem(expense, itemgetter('type_id'))]
        else:
        	grouped_expense = [expense]
        
#        product_id = request.env['product.product'].sudo().search([('can_be_expensed','=',True)])

        values.update({
            'date': date_begin,
            'ticket': expense.sudo(),
            'page_name': 'ticket_tree',
			'grouped_ticket': grouped_expense,
            'pager': pager,
            'default_url': '/my/ticket',
			'searchbar_filters': OrderedDict(sorted(searchbar_filters.items())),
			'searchbar_inputs': searchbar_inputs,
			'search_in': search_in,
			'search': search,
			'searchbar_sortings': searchbar_sortings,
			'searchbar_groupby':searchbar_groupby,
            'page_name': 'ticket_tree',
			'filterby': filterby,
            'sortby': sortby,
            'groupby': groupby,
#			'product_ids':product_id,


        })
        return request.render("dev_all_in_one_helpdesk.portal_my_ticket", values)
###    
    
    
    @http.route(['/my/ticket/<int:order_id>'], type='http', auth="public", website=True)
    def portal_hr_expense_page(self, order_id, report_type=None, access_token=None, message=False, download=False, **kw):
        try:
            helpdesk_ticket_sudo = self._document_check_access('dev.helpdesk.ticket', order_id, access_token=access_token)
        except (AccessError, MissingError):
            return request.redirect('/my')
        now = fields.Date.today()
        if report_type in ('html', 'pdf', 'text'):
            return self._show_report(model=helpdesk_ticket_sudo, report_type=report_type, report_ref='dev_all_in_one_helpdesk.ticket_menu_template', download=download)
            
#        if helpdesk_ticket_sudo and request.session.get('view_scrap_%s' % helpdesk_ticket_sudo.id) != now and request.env.user.share and access_token:
#            request.session['view_rma_%s' % helpdesk_ticket_sudo.id] = now
#            msg = _('Leave viewed by customer %s', author.name)
#            author = helpdesk_ticket_sudo.partner_id if request.env.user._is_public() else request.env.user.partner_id
#            helpdesk_ticket_sudo.message_post(author_id=author.id, body=msg, message_type='notification', subtype_xmlid="mail.mt_note", partner_ids=helpdesk_ticket_sudo.user_id.sudo().partner_id.ids )
            # body = _('Leave viewed by customer')
#            _message_post_helper(res_model='dev.helpdesk.ticket', res_id=helpdesk_ticket_sudo.id, message=body, token=helpdesk_ticket_sudo.access_token, message_type='notification', subtype="mail.mt_note", partner_ids=helpdesk_ticket_sudo.user_id.sudo().partner_id.ids)


        if request.env.user.share and access_token:
            # If a public/portal user accesses the order with the access token
            # Log a note on the chatter.
            today = fields.Date.today().isoformat()
            session_obj_date = request.session.get('view_scrap_%s' % helpdesk_ticket_sudo.id)
            if helpdesk_ticket_sudo != today:
                # store the date as a string in the session to allow serialization
                request.session['view_rma_%s' % helpdesk_ticket_sudo.id] = today
                context = {'lang': helpdesk_ticket_sudo.user_id.partner_id.lang or helpdesk_ticket_sudo.company_id.partner_id.lang}
                author = helpdesk_ticket_sudo.partner_id if request.env.user._is_public() else request.env.user.partner_id
                msg = _('Leave viewed by customer %s', author.name)
                del context
                helpdesk_ticket_sudo.message_post(
                    author_id=author.id,
                    body=msg,
                    message_type="notification",
                    subtype_xmlid="mail.mt_note",
                )

        values = {
            'ticket_ticket': helpdesk_ticket_sudo,
            'message': message,
            'token': access_token,
            'bootstrap_formatting': True,
            'report_type': 'html',
            'page_name': 'ticket_form',
            'p_name':helpdesk_ticket_sudo.ticket_sequnce,
		
        }
#        if helpdesk_ticket_sudo.company_id:
#            values['res_company'] = helpdesk_ticket_sudo.company_id
        history = []
        if helpdesk_ticket_sudo.name:
            history = request.session.get('my_contact_history', [])
        values.update(get_records_pager(history, helpdesk_ticket_sudo))
        return request.render('dev_all_in_one_helpdesk.ticket_portal_template', values)
        
        
        
        
#       ______________helpdesk cancel & close___________

    @http.route(['/my/ticket/<int:ticket_id>/close'], type='http', auth="public", methods=['POST'], website=True)
    def close_ticket(self, ticket_id, access_token=None, **post):
        print ("ticket_id====",ticket_id)
        try:
            ticket_sudo = self._document_check_access('dev.helpdesk.ticket', ticket_id, access_token=access_token)
        except (AccessError, MissingError):
            return request.redirect('/my')

        query_string = False
        if ticket_sudo.company_id.close_stage_id and ticket_sudo.company_id.close_stage_id.id:
            ticket_sudo.stage_id = ticket_sudo.company_id.close_stage_id.id
        url = ticket_sudo.get_portal_url()
        return werkzeug.utils.redirect(url)
        
    @http.route(['/my/ticket/<int:ticket_id>/cancel'], type='http', auth="public", methods=['POST'], website=True)
    def cancel_ticket(self, ticket_id, access_token=None, **post):
        try:
            ticket_sudo = self._document_check_access('dev.helpdesk.ticket', ticket_id, access_token=access_token)
        except (AccessError, MissingError):
            return request.redirect('/my')

        query_string = False
        if ticket_sudo.company_id.cancel_stage_id and ticket_sudo.company_id.cancel_stage_id.id:
            ticket_sudo.stage_id = ticket_sudo.company_id.cancel_stage_id.id
        url = ticket_sudo.get_portal_url()
        return werkzeug.utils.redirect(url)
        
        
        
#     _____________________________helpdesk signature___________________   
    @http.route(['/my/ticket/<int:inv_id>/accept'], type='json', auth="public", website=True)
    def portal_invoice_accept(self, inv_id, access_token=None, name=None, signature=None):
        # get from query string if not on json param
        access_token = access_token or request.httprequest.args.get('access_token')
        try:
            helpdesk_ticket_sudo = self._document_check_access('dev.helpdesk.ticket', inv_id, access_token=access_token)
        except (AccessError, MissingError):
            return {'error': _('Invalid Ticket.')}

        if not signature:
            return {'error': _('Signature is missing.')}

#        try:
        helpdesk_ticket_sudo.write({
            'signature_name': name,
            'signature_date': fields.Datetime.now(),
            'signature': signature,
        })
        request.env.cr.commit()
        return {
            'force_refresh': True,
            'redirect_url': helpdesk_ticket_sudo.get_portal_url(),
        }


#   ______________________helpdesk ticket tracking________________

    @http.route(['/dev_helpdesk_ticket_track'], type='json', methods=['POST'], website=True, auth="public")
    def dev_track_helpdesk_ticket(self, do_no, **kw):
        ticket_id = request.env['dev.helpdesk.ticket'].sudo().search([('ticket_sequnce','=',do_no)],limit=1)
        number = name = status = False
        if ticket_id:
            status =  ticket_id.stage_id.name
            number = ticket_id.ticket_sequnce
            name = ticket_id.name
            
            address = ''
            partner = ticket_id.partner_id
            if partner:
                if partner.street:
                    if address:
                        address = address +', ' +partner.street
                    else:
                        address = partner.street
                
                if partner.street2:
                    if address:
                        address = address+', ' + partner.street2
                    else:
                        address = partner.street2
                
                if partner.city:
                    if address:
                        address = address +', ' + partner.city
                    else:
                        address = partner.city + '\n'
            city = partner.city
            if partner.zip:
                if city:
                    city = city+ '  ' + partner.zip
                else:
                    city = partner.zip
            if partner.country_id:
                if city:
                    city = city +' , '+ partner.country_id.name
                else:
                    city = partner.country_id.name
                
            
            
            res = {
                'customer':partner.name or '',
                'street':partner.street or '',
                'street2':partner.street2 or '',
                'city':city or '',
                'status':status,
                'address':address or '',
                'ticket_number':number,
                'ticket_name':name,
            }
            return res
        else:
            return False
            
    @http.route(['/helpdesk/ticket/tracking'], type='http', auth="public", website=True)
    def helpdek_ticket_tracking(self, **post):
        return request.render("dev_all_in_one_helpdesk.ticket_tracking_page")



#    _______________________helpdesk ticket request_______________________
   
   
    def get_ticket_default_values(self):
        values = {}
        user_id = request.env['res.users'].sudo().browse(request.uid)
        partner_id=request.env['res.partner'].sudo().search([('id','=',user_id.partner_id.id)])
        ticket_type_ids = request.env['dev.helpdesk.ticket.type'].sudo().search([])
        subject_ids = request.env['dev.helpdesk.subject'].sudo().search([])
        values['ticket_type_ids'] = ticket_type_ids
        values['subject_ids'] = subject_ids
        if partner_id:
            values['partner_id']=partner_id
        return values
        
    @http.route('/create/ticket_request', auth='public', website=True)
    def create_ticket_request(self, **kw):
        values = self.get_ticket_default_values()
        return request.render('dev_all_in_one_helpdesk.website_helpdesk_ticket_request', values)
    
    @http.route(['/dev_helpdesk_website_request/helpdesk_ticket_request_submitted'], auth="public", methods=['POST'], website=True)
    def helpdesk_ticket_submitted(self, **post):
        cr, uid, context, pool = http.request.cr, http.request.uid, http.request.context, request.env
        partner_id = subject_id = ticket_type_id = False
        values = self.get_ticket_default_values()
                
        if post['partner_id']:
            partner_id = pool['res.partner'].sudo().browse(int(post['partner_id']))
        if post['subject_id']:
            subject_id = pool['dev.helpdesk.subject'].sudo().browse(int(post['subject_id']))
        if post['ticket_type']:
            ticket_type_id = pool['dev.helpdesk.ticket.type'].sudo().browse(int(post['ticket_type']))
        ticket_id = pool['dev.helpdesk.ticket'].with_context(public=True).sudo().create({
            'name':post['name'],
            'email':post['email'],
            'phone':post['phone'],
            'partner_id':partner_id and partner_id.id or False,
            'subject_id':subject_id and subject_id.id or False,
            'type_id':ticket_type_id and ticket_type_id.id or False,
            'notes':post['description'],
            'priority':str(post['priority']),
        })
        if ticket_id.partner_id:
            ticket_id.onchange_partner()
        if post['document_file']:
            attachment_value = {
                'name': post['document_file'].filename,
                'datas': base64.encodebytes(post['document_file'].read()),
                'res_model': 'dev.helpdesk.ticket',
                'res_id': ticket_id.id,
            }
            attachment_id = request.env['ir.attachment'].sudo().create(attachment_value)
        if ticket_id:
            url = ticket_id.get_portal_url()
            values={
                'ticket_number':ticket_id.ticket_sequnce,
                'dev_company':ticket_id.company_id,
            }
            return request.render('dev_all_in_one_helpdesk.website_helpdesk_ticket_thank_you', values)







    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:    
