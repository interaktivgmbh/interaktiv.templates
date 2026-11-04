from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from plone import api


class TestTemplateTypesIndexer(TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        super().setUp()
        self.catalog = api.portal.get_tool("portal_catalog")
        self.templates_container = api.content.create(
            container=self.portal, type="TemplatesContainer", id="templates_container"
        )
        self.template_a = api.content.create(
            container=self.templates_container,
            type="Template",
            id="template_a",
            template_types=["Document", "Event"],
        )
        self.template_b = api.content.create(
            container=self.templates_container,
            type="Template",
            id="template_b",
            template_types=["Event"],
        )

    def test_index__finds_templates_by_type(self):
        # do it
        result = self.catalog(portal_type="Template", template_types="Document")

        # postcondition
        self.assertListEqual([brain.getId for brain in result], ["template_a"])

    def test_index__finds_all_templates_for_shared_type(self):
        # do it
        result = self.catalog(portal_type="Template", template_types="Event")

        # postcondition
        self.assertSetEqual(
            {brain.getId for brain in result}, {"template_a", "template_b"}
        )

    def test_metadata__contains_template_types(self):
        # do it
        result = self.catalog(UID=self.template_a.UID())

        # postcondition
        self.assertListEqual(result[0].template_types, ["Document", "Event"])

    def test_index__content_inside_template_is_not_indexed(self):
        # setup
        document = api.content.create(
            container=self.template_a, type="Document", id="document"
        )

        # precondition
        self.assertListEqual(document.template_types, ["Document", "Event"])

        # do it
        result = self.catalog(template_types="Document")

        # postcondition
        self.assertListEqual([brain.getId for brain in result], ["template_a"])
