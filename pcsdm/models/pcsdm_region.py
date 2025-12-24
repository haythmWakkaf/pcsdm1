from odoo import api, fields, models
from odoo.osv import expression
import re

class CountryStateCityRegion(models.Model):
    _name = 'res.country.state.city.region'
    _description = "Region in a City"
    _order = 'code'
    _rec_names_search = ['name', 'code']

    country_id = fields.Many2one(
        'res.country', string='Country', required=True
    )
    state_id = fields.Many2one(
        'res.country.state', string='State', required=True
    )
    city_id = fields.Many2one(
        'res.country.state.city', string='City', required=True
    )
    name = fields.Char(
        string='Region Name', required=True,
        help='Administrative division of a country state.'
    )
    code = fields.Char(
        string='Region Code', required=False,
        help='The region code.'
    )

    display_name = fields.Char(
        compute='_compute_display_name', store=False
    )

    # _sql_constraints = [
    #     ('name_code_uniq', 'unique(city_id, code, display_name)', 'The code of the region must be unique within the city.')
    # ]

    # Change handlers
    @api.onchange('city_id')
    def _onchange_city(self):
        if self.city_id:
            self.state_id = self.city_id.state_id
            self.country_id = self.city_id.country_id

    @api.onchange('state_id')
    def _onchange_state(self):
        if self.city_id and self.state_id != self.city_id.state_id:
            self.city_id = None
        if self.state_id:
            self.country_id = self.state_id.country_id
        if self.city_id and (self.state_id != self.city_id.state_id or self.country_id != self.city_id.country_id):
            self.city_id = None

    @api.onchange('country_id')
    def _onchange_country(self):
        if self.state_id and self.country_id != self.state_id.country_id:
            self.state_id = None
    # of change handlers

    @api.depends('state_id')
    def _compute_display_name(self):
        for record in self:
            city_name = record.state_id.name or ''
            record.display_name = f"{record.name} ({city_name})"

    def name_get(self):
        return [(rec.id, rec.display_name) for rec in self]

    @api.model
    def name_search(self, name='', args=None, operator='ilike', limit=100):
        result = []
        domain = args or []

        # Priority search by code (exact or like match)
        if operator not in expression.NEGATIVE_TERM_OPERATORS and name:
            code_domain = expression.AND([domain, [('code', '=like', name)]])
            regions = self.search(code_domain, limit=limit)
            result += [(region.id, region.display_name) for region in regions]
            if limit:
                limit -= len(regions)
                if limit <= 0:
                    return result
            domain = expression.AND([domain, [('id', 'not in', regions.ids)]])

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
        if city_id := self.env.context.get('city_id'):
            domain = expression.AND([domain, [('state_id', '=', city_id)]])
        return domain

    def _get_name_search_domain(self, name, operator):
        m = re.fullmatch(r"(?P<name>.+)\((?P<city>.+)\)", name)
        if m:
            return [
                ('name', operator, m['name'].strip()),
                '|',
                ('city_id.name', 'ilike', m['city'].strip()),
                ('city_id.code', '=', m['city'].strip()),
            ]
        return [expression.FALSE_LEAF]
