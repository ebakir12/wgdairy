from odoo import api, fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    document_attachment_ids = fields.One2many("ir.attachment","task_id",string="Attachments",copy=False)

    def write(self, vals):
        """Ensure documents are created or deleted when attachments change."""
        res = super(ProjectTask, self).write(vals)
        self._sync_documents()
        return res

    def _sync_documents(self):
        """Create missing documents for attachments and delete orphaned ones."""
        for task in self:
            partner = task.partner_id
            folder = self.env["documents.folder"].search([], limit=1)  # Fetch default folder

            if partner and folder:
                existing_docs = self.env["documents.document"].search([
                    ("partner_id", "=", partner.id)
                ])
                attachment_ids = task.document_attachment_ids.mapped("id")

                # Create missing documents
                for attachment in task.document_attachment_ids:
                    if not existing_docs.filtered(lambda d: d.attachment_id.id == attachment.id):
                        self.env["documents.document"].create({
                            "name": attachment.name,
                            "attachment_id": attachment.id,
                            "partner_id": partner.id,
                            "folder_id": folder.id,
                        })

                # Delete documents if the attachment was removed
                for doc in existing_docs:
                    if doc.attachment_id.id not in attachment_ids:
                        doc.sudo().unlink()


class IrAttachment(models.Model):
    _inherit = 'ir.attachment'

    task_id = fields.Many2one("project.task", "Task")

    def unlink(self):
        """Ensure linked documents are deleted when attachments are removed."""
        documents = self.env["documents.document"].search([("attachment_id", "in", self.ids)])
        documents.unlink()
        return super(IrAttachment, self).unlink()