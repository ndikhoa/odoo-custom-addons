from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    gender = fields.Selection([
        ('male', 'Male'), ('female', 'Female')
    ], string='Gender', default='female')
    #thêm field customer_segment_id
    customer_segment_id = fields.Many2one('customer.segment', string='Customer Segment')