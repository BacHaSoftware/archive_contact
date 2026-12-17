from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestArchiveContact(TransactionCase):
    def test_archiving_user_archives_linked_contact_only(self):
        user = self.env['res.users'].with_context(no_reset_password=True).create({
            'name': 'User to archive',
            'login': 'archive-test-user',
            'email': 'archive-test-user@example.com',
        })
        linked_partner = user.partner_id
        unrelated_partner = self.env['res.partner'].create({'name': 'Unrelated Partner'})

        user.write({'active': False})

        self.assertFalse(user.active)
        self.assertFalse(linked_partner.active)
        self.assertTrue(unrelated_partner.active)

    def test_unlinking_user_archives_linked_contact(self):
        user = self.env['res.users'].with_context(no_reset_password=True).create({
            'name': 'User to delete',
            'login': 'archive-test-delete-user',
            'email': 'archive-test-delete-user@example.com',
        })
        linked_partner = user.partner_id

        user.unlink()

        self.assertFalse(linked_partner.active)

    def test_archiving_parent_archives_child_contacts(self):
        parent = self.env['res.partner'].create({'name': 'Parent Contact'})
        child = self.env['res.partner'].create({
            'name': 'Child Contact',
            'parent_id': parent.id,
            'type': 'contact',
        })

        parent.write({'active': False})

        self.assertFalse(parent.active)
        self.assertFalse(child.active)

    def test_archiving_multiple_parents_archives_each_child(self):
        parents = self.env['res.partner'].create([
            {'name': 'Parent A'}, {'name': 'Parent B'},
        ])
        children = self.env['res.partner'].create([
            {'name': 'Child A', 'parent_id': parents[0].id},
            {'name': 'Child B', 'parent_id': parents[1].id},
        ])
        parents.write({'active': False})
        self.assertFalse(any(children.mapped('active')))

    def test_refusing_applicant_archives_linked_contact(self):
        partner = self.env['res.partner'].create({'name': 'Rejected Applicant Contact'})
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Rejected Applicant', 'partner_id': partner.id,
        })
        self.assertEqual(applicant.partner_id, partner)
        reason = self.env['hr.applicant.refuse.reason'].create({'name': 'Test refusal'})
        wizard = self.env['applicant.get.refuse.reason'].create({
            'applicant_ids': [(6, 0, applicant.ids)],
            'refuse_reason_id': reason.id,
            'send_mail': False,
        })
        wizard.action_refuse_reason_apply()
        self.assertFalse(applicant.active)
        self.assertFalse(partner.active)
