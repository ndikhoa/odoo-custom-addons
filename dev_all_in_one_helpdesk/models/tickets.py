# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle
#
##############################################################################

from odoo import fields, models,api,_, SUPERUSER_ID
from odoo.exceptions import ValidationError
from datetime import date

class helpdesk_ticket(models.Model):
    _name = 'dev.helpdesk.ticket'
    _inherit = ['rating.mixin', 'mail.thread.cc','portal.mixin','mail.activity.mixin']
    _description = 'Helpdesk Tickets'
    _order ='id desc'
    _rec_name='ticket_sequnce'


    def _compute_access_url(self):
        super(helpdesk_ticket, self)._compute_access_url()
        for ticket in self:
            ticket.access_url = '/my/ticket/%s' % (ticket.id)
    
    def _get_report_base_filename(self):
        self.ensure_one()
        return '%s %s' % (_('Ticket'), self.ticket_sequnce)
        
        
        
        
#    dev_task_helpdesk        
    task_count = fields.Integer(string='Task Count', compute='_get_task_count')

    def _get_task_count(self):
        for ticket in self:
            ticket_ids = self.env['project.task'].search([('ticket_id','=',ticket.id)])
            ticket.task_count = len(ticket_ids)

    def action_view_task(self):
        action = self.env.ref('project.action_view_all_task').read()[0]
        task_ids = self.env['project.task'].search([('ticket_id','=',self.id)])
        if len(task_ids) > 1:
            action['domain'] = [('id', 'in', task_ids.ids)]
        elif task_ids:
            action['views'] = [(self.env.ref('project.view_task_form2').id, 'form')]
            action['res_id'] = task_ids.id
        
        context = {
            'default_partner_id': self.partner_id and self.partner_id.id or False,
            'default_name':self.ticket_sequnce or '',
            'default_company_id':self.company_id.id or False,
            'default_description':self.notes or '',
            'default_ticket_id':self.id,
        }
        action['context'] = context
        return action

    def create_ticket_task(self):
        for data in self:
            return {
                'name': _('Ticket Task'),
                'view_mode': 'form',
                'res_model': 'project.task',
                'view_id': self.env.ref('project.view_task_form2').id,
                'type': 'ir.actions.act_window',
                'context': {
                            'default_partner_id': self.partner_id and self.partner_id.id or False,
                            'default_name':self.ticket_sequnce or '',
                            'default_company_id':self.company_id.id or False,
                            'default_ticket_id':self.id,
                            'default_description':self.notes or '',
                            },
                'target': 'new'
            }
        
        
        
        
        
        
        
        
        
        
        
        
        
        
    
    
    # @api.model
    # def create(self, vals):
    #     vals['ticket_sequnce'] = self.env['ir.sequence'].sudo().next_by_code('tickets.sequence') or 'New'
    #     ticket_ids =  super(helpdesk_ticket, self).create(vals)
    #     for ticket in ticket_ids:
    #         if ticket.stage_id and ticket.stage_id.mail_template_id:
    #             ticket.onchange_stage()
    #     if ticket_ids.partner_id:
    #         partner_ids = []
    #         for message_follower in ticket_ids.message_follower_ids:
    #             partner_ids.append(message_follower.partner_id.id)
    #         if ticket_ids.partner_id.id not in partner_ids:
    #             ticket_ids.message_follower_ids = [(0,0,{
	# 		            'res_model': 'dev.helpdesk.ticket',
    #                     'partner_id':ticket_ids.partner_id.id})]
    #     ticket_ids.sudo()._sla_apply()
    #     return ticket_ids
        
    @api.model
    def create(self, vals):
        vals['ticket_sequnce'] = self.env['ir.sequence'].sudo().next_by_code('tickets.sequence') or 'New'
        ticket_ids =  super(helpdesk_ticket, self).create(vals)
        for ticket in ticket_ids:
            if ticket.stage_id and ticket.stage_id.mail_template_id:
                ticket.onchange_stage()

        template_id = self.env.ref('dev_all_in_one_helpdesk.mail_template_user_notification')
        if ticket_ids.company_id.notification_user_id:
            template_id.email_from = ticket_ids.company_id.notification_user_id.partner_id.email
            template_id.email_to = vals.get('email')
            template_id.send_mail(ticket_ids.id, True)

        if ticket_ids.partner_id:
            partner_ids = []
            for message_follower in ticket_ids.message_follower_ids:
                partner_ids.append(message_follower.partner_id.id)
            if ticket_ids.partner_id.id not in partner_ids:
                ticket_ids.message_follower_ids = [(0,0,{
			            'res_model': 'dev.helpdesk.ticket',
                        'partner_id':ticket_ids.partner_id.id})]
        ticket_ids.sudo()._sla_apply()
        return ticket_ids
    
    
    @api.onchange('partner_id')
    def onchange_partner(self):
        if self.partner_id:
            self.write({
                'email':self.partner_id.email or '',
                'phone':self.partner_id.phone or '',
            })
    
    def action_add_team(self):
        if self._context.get('default_team_id_id'):
            return self._context.get('default_team_id_id')
        elif self.env.user.company_id.team_id:# and self._context.get('public'):
           return  self.env.user.company_id.team_id
        else:
            if self.env.user.team_id:
                return self.env.user.team_id
            else:
                team_id = self.env['dev.helpdesk.team'].search([('user_id','=',self.env.user.id)], limit=1)
                if team_id:
                    return team_id
        
    def action_add_user(self):
        if self._context.get('default_user_id'):
            return self._context.get('default_user_id')
        elif self.env.user.company_id.user_id and self._context.get('public'):
            return self.env.user.company_id.user_id
        else:
            if self.env.user.team_id.user_id:
                return self.env.user.team_id.user_id
            else:
                team_id = self.env['dev.helpdesk.team'].search([('user_id','=',self.env.user.id)], limit=1)
                if team_id:
                    return team_id.user_id
    
    def action_add_source(self):
        source=''
        if self.env.user.company_id.source_id:
           source = self.env.user.company_id.source_id
        return source
                    
    name = fields.Char('Name', tracking=1, copy=False)
    ticket_sequnce = fields.Char('Number')
    type_id = fields.Many2one('dev.helpdesk.ticket.type', string='Type', tracking=1)
    team_id = fields.Many2one('dev.helpdesk.team', string='Team', tracking=1, default=action_add_team)
    user_id = fields.Many2one('res.users', 'Team Leader', tracking=1, default=action_add_user)
    assing_user_id = fields.Many2one('res.users', 'Assigned To', tracking=1)
    subject_id = fields.Many2one('dev.helpdesk.subject', tracking=1)
    category_id = fields.Many2one('dev.helpdesk.categories', 'Category', tracking=1)
    sub_category_id = fields.Many2one('dev.helpdesk.categories', 'Sub Category')
    priority = fields.Selection([('0','Low'),('1','Medium'),('2','High'),('3','Very High')], string='Priority', tracking=1, default='0')
    date_deadline = fields.Date('Expected Closing', tracking=1)
    partner_id = fields.Many2one('res.partner', 'Customer',tracking=1)
    source_id = fields.Many2one('dev.helpdesk.source', 'Source', tracking=1, default=action_add_source)
    color = fields.Integer()
    email = fields.Char('Email')
    phone = fields.Char('Phone')
    stage_id = fields.Many2one('dev.helpdesk.stages', index=True, tracking=True, string='Stage', 
                                                      ondelete='restrict', compute='_compute_stage_id',  
                                                      group_expand='_read_group_stage_ids', readonly=False, store=True)
    notes = fields.Html('Description')
    helpdesk_tag_ids = fields.Many2many('dev.helpdesk.tags', string='Tags')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)
    is_readonly = fields.Boolean('Readonly Record', compute='set_readonly_record')
    timesheet_ids = fields.One2many('account.analytic.line','dev_helpdesk_ticket_id',string="Helpdesk Ticket")
    planned_hours = fields.Float(string="Initially Planned Hours" )
    hours_spent = fields.Float(string="Hours Spent", compute ="total_hour")
    remaining_hours = fields.Float(string="Remaining Hours",compute='remaining_hour')
    progress = fields.Float("Progress",compute='_compute_progress_hours', store=True, group_operator="avg", help="Display progress of current task.")
    
    #Logs:
    assign_date = fields.Date('Assign Date')
    stage_update_date = fields.Date('Stage Update Date')
    stage_update_by = fields.Many2one('res.users', string='Stage Update By')
    close_date = fields.Date('Close Date')
    close_by = fields.Many2one('res.users',string='Close By')
    cancel_date = fields.Date('Cancel Date')
    cancel_by = fields.Many2one('res.users', string='Cancel By')
    
    sla_ids = fields.Many2many('dev.helpdesk.sla', 'dev_helpdesk_sla_status', 'dev_ticket_id', 'dev_sla_id', string="SLAs", copy=False)
    sla_status_ids = fields.One2many('dev.helpdesk.sla.status', 'ticket_id', string="SLA Status")
    sla_reached_late = fields.Boolean("Has SLA reached late", compute='_compute_sla_reached_late', compute_sudo=True, store=True)
    sla_deadline = fields.Datetime("SLA Deadline", compute='_compute_sla_deadline', compute_sudo=True, store=True, help="The closest deadline of all SLA applied on this ticket")
    sla_fail = fields.Boolean("Failed SLA Policy", compute='_compute_sla_fail', search='_search_sla_fail')
    sla_success = fields.Boolean("Success SLA Policy", compute='_compute_sla_success', search='_search_sla_success')
    sla_count = fields.Integer('SLA Policy', compute='get_sla_count')
    feedback_rate = fields.Selection([('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4')], default='0',
                                     string='Rate', compute='_get_rating_value', readonly=True)
    feedback_date = fields.Date('Feedback Date', compute='_get_rating_value', readonly=True)
    review = fields.Text('Review', compute='_get_rating_value', readonly=True)
    rating_image = fields.Binary('Image', compute='_get_rating_value', readonly=True)
    rating_text = fields.Selection([
        ('top', 'Satisfied'),
        ('ok', 'Okay'),
        ('ko', 'Dissatisfied'),
        ('none', 'No Rating yet')], string='Rating', readonly=True)

    def get_sla_count(self):
        for ticket in self:
            ticket.sla_count = len(ticket.sla_ids)
    
    def action_view_sla(self):
        action = self.env["ir.actions.actions"]._for_xml_id("dev_all_in_one_helpdesk.action_helpdesk_sla_policy")
        if len(self.sla_ids) > 1:
            action['domain'] = [('id', 'in', self.sla_ids.ids)]
        elif len(self.sla_ids) == 1:
            form_view = [(self.env.ref('dev_all_in_one_helpdesk.view_helpdesk_sla_policy_form').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = self.sla_ids.id
        else:
            action = {'type': 'ir.actions.act_window_close'}

        action['context'] = {}
        return action
    
    @api.depends('sla_status_ids.deadline', 'sla_status_ids.reached_datetime')
    def _compute_sla_reached_late(self):
        """ Required to do it in SQL since we need to compare 2 columns value """
        mapping = {}
        if self.ids:
            self.env.cr.execute("""
                SELECT ticket_id, COUNT(id) AS reached_late_count
                FROM helpdesk_sla_status
                WHERE ticket_id IN %s AND deadline < reached_datetime
                GROUP BY ticket_id
            """, (tuple(self.ids),))
            mapping = dict(self.env.cr.fetchall())

        for ticket in self:
            ticket.sla_reached_late = mapping.get(ticket.id, 0) > 0
    
    @api.depends('sla_status_ids.deadline', 'sla_status_ids.reached_datetime')
    def _compute_sla_deadline(self):
        """ Keep the deadline for the last stage (closed one), so a closed ticket can have a status failed.
            Note: a ticket in a closed stage will probably have no deadline
        """
        for ticket in self:
            if not ticket.sla_deadline:
                deadline = False
                status_not_reached = ticket.sla_status_ids.filtered(lambda status: not status.reached_datetime and status.deadline)
                ticket.sla_deadline = min(status_not_reached.mapped('deadline')) if status_not_reached else deadline
    
    
    @api.depends('sla_deadline', 'sla_reached_late')
    def _compute_sla_fail(self):
        now = fields.Datetime.now()
        for ticket in self:
            if ticket.sla_deadline:
                ticket.sla_fail = (ticket.sla_deadline < now) or ticket.sla_reached_late
            else:
                ticket.sla_fail = ticket.sla_reached_late
    
    @api.depends('sla_deadline', 'sla_reached_late')
    def _compute_sla_success(self):
        now = fields.Datetime.now()
        for ticket in self:
            ticket.sla_success = (ticket.sla_deadline and ticket.sla_deadline > now)
    
    def write(self, vals):
        res = super(helpdesk_ticket, self).write(vals)
        sla_triggers = self._sla_reset_trigger()
        if any(field_name in sla_triggers for field_name in vals.keys()):
            self.sudo()._sla_apply(keep_reached=True)
        if 'stage_id' in vals:
            self.sudo()._sla_reach(vals['stage_id'])

        if 'stage_id' in vals or 'user_id' in vals:
            self.filtered(lambda ticket: ticket.user_id).sudo()._sla_assigning_reach()
        
        if vals.get('partner_id'):
            partner_ids = []
            for message_follower in self.message_follower_ids:
                partner_ids.append(message_follower.partner_id.id)
            if vals.get('partner_id') not in partner_ids:
                self.message_follower_ids = [(0,0,{
			            'res_model': 'dev.helpdesk.ticket',
                        'partner_id':vals.get('partner_id')})]
        return res
    
    #======================SLA START================================================
    
    
    def _sla_apply(self, keep_reached=False):
        """ Apply SLA to current tickets: erase the current SLAs, then find and link the new SLAs to each ticket.
            Note: transferring ticket to a team "not using SLA" (but with SLAs defined), SLA status of the ticket will be
            erased but nothing will be recreated.
            :returns recordset of new helpdesk.sla.status applied on current tickets
        """
        # get SLA to apply
        sla_per_tickets = self._sla_find()

        # generate values of new sla status
        sla_status_value_list = []
        for tickets, slas in sla_per_tickets.items():
            sla_status_value_list += tickets._sla_generate_status_values(slas, keep_reached=keep_reached)

        sla_status_to_remove = self.mapped('sla_status_ids')
        if keep_reached:  # keep only the reached one to avoid losing reached_date info
            sla_status_to_remove = sla_status_to_remove.filtered(lambda status: not status.reached_datetime)

        # if we are going to recreate many sla.status, then add norecompute to avoid 2 recomputation (unlink + recreate). Here,
        # `norecompute` will not trigger recomputation. It will be done on the create multi (if value list is not empty).
        if sla_status_value_list:
            sla_status_to_remove.with_context(norecompute=True)

        # unlink status and create the new ones in 2 operations (recomputation optimized)
        sla_status_to_remove.unlink()
        return self.env['dev.helpdesk.sla.status'].create(sla_status_value_list)
    
    def _sla_find(self):
        """ Find the SLA to apply on the current tickets
            :returns a map with the tickets linked to the SLA to apply on them
            :rtype : dict {<helpdesk.ticket>: <helpdesk.sla>}
        """
        tickets_map = {}
        sla_domain_map = {}

        def _generate_key(ticket):
            """ Return a tuple identifying the combinaison of field determining the SLA to apply on the ticket """
            fields_list = self._sla_reset_trigger()
            key = list()
            for field_name in fields_list:
                if ticket._fields[field_name].type == 'many2one':
                    key.append(ticket[field_name].id)
                else:
                    key.append(ticket[field_name])
            return tuple(key)

        for ticket in self:
            if ticket.team_id:  # limit to the team using SLA
                key = _generate_key(ticket)
                # group the ticket per key
                tickets_map.setdefault(key, self.env['dev.helpdesk.ticket'])
                tickets_map[key] |= ticket
                # group the SLA to apply, by key
                if key not in sla_domain_map:
                    sla_domain_map[key] = [
                        ('team_id', '=', ticket.team_id.id), ('priority', '<=', ticket.priority),
                        '|',
                            '&', ('stage_id.sequence', '>=', ticket.stage_id.sequence), ('target_type', '=', 'stage'),
                            ('target_type', '=', 'assigning'),
                        '|', ('ticket_type_id', '=', ticket.type_id.id), ('ticket_type_id', '=', False)]

        
        result = {}
        for key, tickets in tickets_map.items():  # only one search per ticket group
            domain = sla_domain_map[key]
            slas = self.env['dev.helpdesk.sla'].search(domain)
            result[tickets] = slas.filtered(lambda s: s.tag_ids <= tickets.helpdesk_tag_ids)  # SLA to apply on ticket subset
        return result
    
    
    def _sla_generate_status_values(self, slas, keep_reached=False):
        """ Return the list of values for given SLA to be applied on current ticket """
        status_to_keep = dict.fromkeys(self.ids, list())

        # generate the map of status to keep by ticket only if requested
        if keep_reached:
            for ticket in self:
                for status in ticket.sla_status_ids:
                    if status.reached_datetime:
                        status_to_keep[ticket.id].append(status.sla_id.id)

        # create the list of value, and maybe exclude the existing ones
        result = []
        for ticket in self:
            for sla in slas:
                if not (keep_reached and sla.id in status_to_keep[ticket.id]):
                    if sla.target_type == 'stage' and ticket.stage_id == sla.stage_id:
                        # in case of SLA of type stage and on first stage
                        reached_datetime = fields.Datetime.now()
                    elif sla.target_type == 'assigning' and (not sla.stage_id or ticket.stage_id == sla.stage_id) and ticket.user_id:
                        # in case of SLA of type assigning and ticket is already assigned
                        reached_datetime = fields.Datetime.now()
                    else:
                        reached_datetime = False
                    result.append({
                        'ticket_id': ticket.id,
                        'sla_id': sla.id,
                        'reached_datetime': reached_datetime
                    })

        return result
        
    def _sla_assigning_reach(self):
        """ Flag the SLA status of current ticket for the given stage_id as reached, and even the unreached SLA applied
            on stage having a sequence lower than the given one.
        """
        self.env['dev.helpdesk.sla.status'].search([
            ('ticket_id', 'in', self.ids),
            ('reached_datetime', '=', False),
            ('deadline', '!=', False),
            ('target_type', '=', 'assigning')
        ]).write({'reached_datetime': fields.Datetime.now()})

    def _sla_reach(self, stage_id):
        """ Flag the SLA status of current ticket for the given stage_id as reached, and even the unreached SLA applied
            on stage having a sequence lower than the given one.
        """
        stage = self.env['dev.helpdesk.stages'].browse(stage_id)
        stages = self.env['dev.helpdesk.stages'].search([('sequence', '<=', stage.sequence)])  # take previous stages
        self.env['dev.helpdesk.sla.status'].search([
            ('ticket_id', 'in', self.ids),
            ('sla_stage_id', 'in', stages.ids),
            ('reached_datetime', '=', False),
            ('target_type', '=', 'stage')
        ]).write({'reached_datetime': fields.Datetime.now()})

        # For all SLA of type assigning, we compute deadline if they are not succeded (is succeded = has a reach_datetime)
        # and if they are linked to a specific stage.
        self.env['dev.helpdesk.sla.status'].search([
            ('ticket_id', 'in', self.ids),
            ('sla_stage_id', '!=', False),
            ('reached_datetime', '=', False),
            ('target_type', '=', 'assigning')
        ])._compute_deadline()
            
    
    @api.model
    def _sla_reset_trigger(self):
        """ Get the list of field for which we have to reset the SLAs (regenerate) """
        return ['team_id', 'priority', 'type_id','helpdesk_tag_ids']

    def _get_rating_value(self):
        for request in self:
            request.write({
                'feedback_rate': False,
                'feedback_date': False,
                'rating_image': False,
                'review': '',
                'rating_'
                'text': False
            })
            rating_id = self.env['rating.rating'].search([('res_id', '=', self.id),
                                                          ('res_model', '=', 'dev.helpdesk.ticket')], order='id desc',
                                                         limit=1)
            if rating_id:
                rating = int(rating_id.rating)
                if rating > 4:
                    rating = 4
                request.write({
                    'feedback_rate': str(rating),
                    'feedback_date': rating_id.write_date,
                    'rating_image': rating_id.rating_image,
                    'review': rating_id.feedback,
                    'rating_text': rating_id.rating_text
                })
                
    
    @api.depends('planned_hours', 'hours_spent', 'remaining_hours')
    def _compute_progress_hours(self):
        for ticket in self:
            if ticket.planned_hours and ticket.hours_spent:
                if ticket.hours_spent > ticket.planned_hours:
                    ticket.progress = 100
                else:
                    ticket.progress = round(100.0 * ticket.hours_spent / ticket.planned_hours, 2)

    
    @api.depends('timesheet_ids')
    def total_hour(self):
        for timesheet in self:
            num = 0
            for line in timesheet.timesheet_ids:
                timesheet.hours_spent = line.unit_amount
                num += line.unit_amount
            timesheet.hours_spent = num
            
    @api.depends('planned_hours','hours_spent')
    def remaining_hour(self):
        for hour in self:
            hour.remaining_hours = hour.planned_hours - hour.hours_spent 
            
    def set_readonly_record(self):
        for ticket in self:
            ticket.is_readonly = False
            if ticket.company_id:
                company_id = ticket.company_id
                if ticket.stage_id.id == company_id.done_stage_id.id or ticket.stage_id.id == company_id.done_stage_id.id:
                    ticket.is_readonly = True
                    
    
    def unlink(self):
        stage_id = self.env.company.draft_stage_id
        if not stage_id:
            raise ValidationError (_('Please Assign Draft stage in Settings.'))
        for ticket in self:
            if ticket.stage_id.id != stage_id.id:
                raise ValidationError(_("You can delete tickets in %s Stage") % (stage_id.name))
        return super(helpdesk_ticket, self).unlink()
    

    def send_by_mail(self):
       template_id = self.env.ref('dev_all_in_one_helpdesk.email_template_helpdesk_ticket_send')
       ctx = {
       'default_model': 'dev.helpdesk.ticket',
       'default_res_ids': self.ids,
       'default_partner_ids': self.partner_id.ids,
       'default_template_id':template_id.id,
       'default_subject ' : self.name,
       'default_composition_mode': 'comment',
       'force_email': True,
       }
       return {
           'type': 'ir.actions.act_window',
           'view_mode': 'form',
           'res_model': 'mail.compose.message',
           'views': [(False, 'form')],
           'view_id': False,
           'target': 'new',
           'context': ctx,
       }
       return True
       
    @api.onchange('stage_id')
    def onchange_stage(self):
        if self.stage_id:
            if self._origin.id:
                query = "update dev_helpdesk_ticket set stage_update_date = %s, stage_update_by = %s where id = %s"
                params =(date.today(), self.env.user and self.env.user.id or False, self._origin.id)
                self.env.cr.execute(query, params)
            if self.company_id and self.company_id.close_stage_id:
                if self.stage_id.id == self.company_id.close_stage_id.id:
                    query = "update dev_helpdesk_ticket set close_date = %s, close_by = %s where id = %s"
                    params =(date.today(), self.env.user and self.env.user.id or False, self._origin.id)
                    self.env.cr.execute(query, params)
            
            if self.company_id and self.company_id.cancel_stage_id:
                if self.stage_id.id == self.company_id.cancel_stage_id.id:
                    query = "update dev_helpdesk_ticket set cancel_date = %s, cancel_by = %s where id = %s"
                    params =(date.today(), self.env.user and self.env.user.id or False, self._origin.id)
                    self.env.cr.execute(query, params)
                    
            # if self.stage_id.mail_template_id and self.ticket_sequnce:
            #     template_id = self.stage_id and self.stage_id.mail_template_id
            #     if template_id:
            #         template_id.send_mail(self.ids[0],force_send=True)
            # if self.stage_id.rating_template_id:
            #     print('--------ifff------')
            #    # self.stage_id.rating_template_id.send_mail(self.ids[0],True)
            #     print('--------send------')
            #     self.rating_send_request(self.stage_id.rating_template_id, lang=self.partner_id.lang, force_send=True)
            if self.stage_id.mail_template_id and self.ticket_sequnce:
                stage_id=self.stage_id
                template_id = self.stage_id and self.stage_id.mail_template_id
                if template_id:
                    template = template_id.with_context(lang=self.partner_id.lang)
                    self.with_context(mail_notify_force_send=True).message_post_with_source(
                        template,
                        email_layout_xmlid='mail.mail_notification_light',
                        force_send=True,
                        subtype_xmlid='mail.mt_note',
                    )

            if self.stage_id.rating_template_id:
                self.rating_send_request(self.stage_id.rating_template_id, lang=self.partner_id.lang, force_send=True)


    
    @api.onchange('team_id')
    def onchange_team_id(self):
        if self.team_id:
            self.user_id = self.team_id.user_id and self.team_id.user_id.id or False
            return {'domain':{'user_id':[('id','in',[self.team_id.user_id.id])],
                    'assing_user_id':[('id','in',self.team_id.member_ids.ids)]}}
        return {'domain':{'user_id':[('id','in',[])],
                'assing_user_id':[('id','in',[])]}}
             
    
    @api.onchange('assing_user_id')
    def onchange_assing_user(self):
        if self.assing_user_id:
            self.assign_date = date.today()
            
            
    @api.model
    def _read_group_stage_ids(self, stages, domain):
        search_domain=[]
        stage_ids = stages.sudo()._search(search_domain, order=stages._order)
        return stages.browse(stage_ids)
        
    @api.depends('partner_id', 'email')
    def _compute_stage_id(self):
        for ticket in self:
            if not ticket.stage_id:
                ticket.stage_id = self.env['dev.helpdesk.stages'].search([], order='sequence', limit=1).id
    
    
    def send_whatsapp_message_data(self):
        if not self.phone:
            raise ValidationError(_('''Please specify phone number for : %s''') % (self.ticket_sequnce))
        mobile_number = str(self.phone)
        mobile_number = mobile_number.replace(' ', '')
        mobile_number = mobile_number.replace('+', '')
        url = 'https://api.whatsapp.com/send?phone=' + str(mobile_number)
        message='HEllo %0aTEST MESSAGE'
        url = url + '&text=' + message
        return {'type': 'ir.actions.act_url', 'name': "Sending Message", 'target': 'new', 'url': url}
                    
                    
    @api.model
    def message_new(self, msg_dict, custom_values=None):
        if self.env.user.has_group('base.group_portal'):
            self = self.with_context(default_user_id=False)

        if self._uid == self.env.ref('base.user_root').id:
            self = self.with_context(default_user_id=False)

        if custom_values is None:
            custom_values = {}
        defaults = {
            'name':  msg_dict.get('subject') or _("No Subject"),
            'email': msg_dict.get('from'),
            'partner_id': msg_dict.get('author_id', False),
        }
        defaults.update(custom_values)
        return super(helpdesk_ticket, self).message_new(msg_dict, custom_values=defaults)
    
    # ---------------------------------------------------
    # Rating business
    # ---------------------------------------------------

    def _send_ticket_rating_mail(self, force_send=False):
        for ticket in self:
            rating_template = ticket.stage_id.rating_template_id
            if rating_template:
                ticket.rating_send_request(rating_template, lang=ticket.partner_id.lang, force_send=force_send)


    def _rating_get_partner(self):
        res = super(helpdesk_ticket, self)._rating_get_partner()
        if not res and self.partner_id:
            return self.partner_id
        return res

    def _rating_apply(self, rate, token=None, feedback=None, subtype_xmlid=None):
        return super(helpdesk_ticket, self)._rating_apply(rate, token=token, feedback=feedback, subtype_xmlid="dev_all_in_one_helpdesk.mt_ticket_rating")

    def _rating_get_parent_field_name(self):
        return 'partner_id'
        

class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    dev_helpdesk_ticket_id = fields.Many2one('dev.helpdesk.ticket',string="Helpdesk Ticket")
    
    account_id = fields.Many2one('account.analytic.account', 'Analytic Account', required=False, ondelete='restrict', index=True, check_company=True)
  

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
