# -*- coding: utf-8 -*-
# from odoo import http


# class AdvancedSegmentation(http.Controller):
#     @http.route('/advanced_segmentation/advanced_segmentation', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/advanced_segmentation/advanced_segmentation/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('advanced_segmentation.listing', {
#             'root': '/advanced_segmentation/advanced_segmentation',
#             'objects': http.request.env['advanced_segmentation.advanced_segmentation'].search([]),
#         })

#     @http.route('/advanced_segmentation/advanced_segmentation/objects/<model("advanced_segmentation.advanced_segmentation"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('advanced_segmentation.object', {
#             'object': obj
#         })

