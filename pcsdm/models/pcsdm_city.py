from odoo import api, fields, models
from odoo.osv import expression
import re

class CountryStateCity(models.Model):
    _name = 'res.country.state.city'
    _description = "City of a Country State"
    _order = 'code'
    _rec_names_search = ['name', 'code']

    country_id = fields.Many2one(
        'res.country', string='Country', required=True
    )
    state_id = fields.Many2one(
        'res.country.state', string='State', required=True
    )
    name = fields.Char(
        string='City Name', required=True,
        help='Administrative division of a country state.'
    )
    code = fields.Char(
        string='City Code', required=True,
        help='The city code.'
    )

    display_name = fields.Char(
        compute='_compute_display_name', store=False
    )

    _sql_constraints = [
        ('name_code_uniq', 'unique(state_id, code)', 'The code of the city must be unique within the state.')
    ]

    @api.onchange('state_id')
    def _onchange_state(self):
        if self.state_id:
            self.country_id = self.state_id.country_id

    @api.onchange('country_id')
    def _onchange_country(self):
        if self.state_id and self.country_id != self.state_id.country_id:
            self.state_id = None

    @api.depends('state_id')
    def _compute_display_name(self):
        for record in self:
            state_name = record.state_id.name or ''
            record.display_name = f"{record.name} ({state_name})"

    def name_get(self):
        return [(rec.id, rec.display_name) for rec in self]

    @api.model
    def name_search(self, name='', args=None, operator='ilike', limit=100):
        result = []
        domain = args or []

        # Priority search by code (exact or like match)
        if operator not in expression.NEGATIVE_TERM_OPERATORS and name:
            code_domain = expression.AND([domain, [('code', '=like', name)]])
            cities = self.search(code_domain, limit=limit)
            result += [(city.id, city.display_name) for city in cities]
            if limit:
                limit -= len(cities)
                if limit <= 0:
                    return result
            domain = expression.AND([domain, [('id', 'not in', cities.ids)]])

        # Fallback to default name_search
        result += super().name_search(name, domain, operator, limit)
        return result

    @api.model
    def _search_display_name(self, operator, value):
        domain = super()._search_display_name(operator, value)

        if value and operator not in expression.NEGATIVE_TERM_OPERATORS:
            if operator in ('ilike', '='):
                domain = expression.OR([
                    domain, self._get_name_search_domain(value, operator)
                ])
            elif operator == 'in':
                domain = expression.OR([
                    domain,
                    *(self._get_name_search_domain(v, '=') for v in value)
                ])

        if country_id := self.env.context.get('country_id'):
            domain = expression.AND([domain, [('country_id', '=', country_id)]])
        if state_id := self.env.context.get('state_id'):
            domain = expression.AND([domain, [('state_id', '=', state_id)]])
        return domain

    def _get_name_search_domain(self, name, operator):
        m = re.fullmatch(r"(?P<name>.+)\((?P<state>.+)\)", name)
        if m:
            return [
                ('name', operator, m['name'].strip()),
                '|',
                ('state_id.name', 'ilike', m['state'].strip()),
                ('state_id.code', '=', m['state'].strip()),
            ]
        return [expression.FALSE_LEAF]
