from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from interaktiv.templates.upgrades import v1000_to_v1001
from interaktiv.templates.upgrades import v1001_to_v1002
from plone import api
from Products.CMFCore.CatalogTool import CatalogTool


class TestUpgrades(TestCase):
    layer = INTEGRATION_TESTING

    def test_upgrade_v1020_to_v1030__changes_index_meta_type(self):
        catalog: CatalogTool = api.portal.get_tool("portal_catalog")
        catalog.delIndex("template_thumbnail")
        catalog.addIndex("template_thumbnail", "BooleanIndex")

        # precondition
        index_obj = catalog._catalog.getIndex("template_thumbnail")
        self.assertEqual(index_obj.meta_type, "BooleanIndex")

        # do it
        v1000_to_v1001.upgrade(None)

        # postcondition
        index_obj = catalog._catalog.getIndex("template_thumbnail")
        self.assertEqual(index_obj.meta_type, "FieldIndex")


class TestUpgradeV1001ToV1002(TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        super().setUp()
        self.catalog: CatalogTool = api.portal.get_tool("portal_catalog")
        self.templates_container = api.content.create(
            container=self.portal, type="TemplatesContainer", id="templates_container"
        )
        self.template_without_types = api.content.create(
            container=self.templates_container, type="Template", id="template_a"
        )
        self.template_with_types = api.content.create(
            container=self.templates_container,
            type="Template",
            id="template_b",
            template_types=["Event"],
        )
        self.catalog.delIndex("template_types")
        self.catalog.delColumn("template_types")

    def test_upgrade__adds_keyword_index_and_column(self):
        # precondition
        self.assertNotIn("template_types", self.catalog.indexes())
        self.assertNotIn("template_types", self.catalog.schema())

        # do it
        v1001_to_v1002.upgrade(None)

        # postcondition
        index = self.catalog._catalog.getIndex("template_types")
        self.assertEqual(index.meta_type, "KeywordIndex")
        self.assertIn("template_types", self.catalog.schema())

    def test_upgrade__assigns_document_to_templates_without_types(self):
        # precondition
        self.assertIsNone(self.template_without_types.template_types)

        # do it
        v1001_to_v1002.upgrade(None)

        # postcondition
        self.assertListEqual(self.template_without_types.template_types, ["Document"])

    def test_upgrade__keeps_existing_types(self):
        # do it
        v1001_to_v1002.upgrade(None)

        # postcondition
        self.assertListEqual(self.template_with_types.template_types, ["Event"])

    def test_upgrade__reindexes_templates(self):
        # do it
        v1001_to_v1002.upgrade(None)

        # postcondition
        result = self.catalog(portal_type="Template", template_types="Document")
        self.assertListEqual([brain.getId for brain in result], ["template_a"])
        self.assertListEqual(result[0].template_types, ["Document"])

    def test_upgrade__runs_twice_without_error(self):
        # setup
        v1001_to_v1002.upgrade(None)

        # do it
        v1001_to_v1002.upgrade(None)

        # postcondition
        result = self.catalog(portal_type="Template", template_types="Event")
        self.assertListEqual([brain.getId for brain in result], ["template_b"])
