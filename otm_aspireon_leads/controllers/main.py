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

        description = '\n'.join(filter(None, [
            'Source: Aspireon Film Academy website',
            'Course interested: %s' % course if course else '',
            'Message: %s' % message if message else '',
        ]))
        vals = {
            'name': 'Aspireon Web - %s - %s' % (course or 'Enquiry', name),
            'contact_name': name,
            'phone': phone,
            'email_from': email or False,
            'city': city or False,
            'description': description,
        }
        try:
            lead = request.env['crm.lead'].sudo().with_context(
                mail_create_nosubscribe=True).create(vals)
        except Exception:
            _logger.exception('Aspireon lead creation failed')
            return self._json({'ok': False, 'error': 'Server error'}, 500)
        return self._json({'ok': True, 'id': lead.id})

    @staticmethod
    def _json(payload, status=200):
        return http.Response(
            json.dumps(payload), status=status,
            headers=[('Content-Type', 'application/json')])
