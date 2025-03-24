from odoo import api, fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    document_attachment_ids = fields.One2many("ir.attachment","task_id",string="Attachments",copy=False)

class IrAttachment(models.Model):
    _inherit = 'ir.attachment'

    task_id = fields.Many2one("project.task","Task")