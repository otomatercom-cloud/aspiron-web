import json
import logging
import re

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class AspireonLeadController(http.Controller):

    @http.route('/aspireon/lead', type='http', auth='public',
                methods=['POST'], csrf=False, cors='*')
    def create_lead(self, **kw):
        try:
            data = json.loads(request.httprequest.get_data(as_text=True) or '{}')
        except ValueError:
            data = dict(kw)

        # honeypot: bots fill this hidden field
        if data.get('website'):
            return self._json({'ok': True})

        name = (data.get('name') or '').strip()[:128]
        phone = re.sub(r'[^\d+\-\s]', '', data.get('phone') or '')[:32]
        email = (data.get('email') or '').strip()[:128]
        course = (data.get('course') or '').strip()[:128]
        city = (data.get('city') or '').strip()[:64]
        message = (data.get('message') or '').strip()[:2000]

        if not name or len(re.sub(r'\D', '', phone)) < 7:
            return self._json({'ok': False, 'error': 'Name and valid phone are required'}, 400)

        source_name = 'Website'
        try:
            Source = request.env['leads.sources'].sudo()
            source = Source.search([('name', '=', source_name)], limit=1)
            if not source:
                source = Source.create({'name': source_name})
            course_rec = request.env['course.interested'].sudo().search(
                [('name', '=ilike', course)], limit=1) if course else False
            lead = request.env['leads.logic'].sudo().create({
                'name': name,
                'phone_number': phone,
                'email_address': email or False,
                'place': city or False,
                'course_interested': course or False,
                'preferred_course': course or False,
                'remarks': message or False,
                'course_inter': [(6, 0, course_rec.ids)] if course_rec else False,
                'leads_source': source.id,
            })
        except Exception as e:
            _logger.exception('Aspireon lead creation failed')
            return self._json({'ok': False, 'error': str(e)[:200]}, 500)
        return self._json({'ok': True, 'id': lead.id})

    @staticmethod
    def _json(payload, status=200):
        return http.Response(
            json.dumps(payload), status=status,
            headers=[('Content-Type', 'application/json')])
