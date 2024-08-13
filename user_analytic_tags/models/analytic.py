from odoo import api, fields, models, exceptions
from odoo.tools import frozendict, format_date, float_compare, Query

class AccountAnalyticDistributionModel(models.Model):
	_inherit = 'account.analytic.distribution.model'

	user_id = fields.Many2one(
		'res.users',
		string='User',
		ondelete='cascade',
		help="Select a user for which the analytic distribution will be used (e.g. create new customer invoice or Sales order if we select this user, it will automatically take this as an analytic account)",
	)


class AccountMoveLine(models.Model):
	_inherit = "account.move.line"


	@api.depends('account_id', 'partner_id', 'product_id','create_uid')
	def _compute_analytic_distribution(self):
		cache = {}
		for line in self:
			if line.display_type == 'product' or not line.move_id.is_invoice(include_receipts=True):
				arguments = frozendict({
					"product_id": line.product_id.id,
					"product_categ_id": line.product_id.categ_id.id,
					"partner_id": self.env.user.partner_id.id,
					"partner_category_id": line.partner_id.category_id.ids,
					"account_prefix": line.account_id.code,
					"company_id": line.company_id.id,
				})
				if arguments not in cache:
					cache[arguments] = self.env['account.analytic.distribution.model']._get_distribution(arguments)
				line.analytic_distribution = cache[arguments] or line.analytic_distribution