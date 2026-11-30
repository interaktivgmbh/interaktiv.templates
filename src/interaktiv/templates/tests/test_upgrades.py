from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from interaktiv.templates.upgrades import v1000_to_v1001
from interaktiv.templates.upgrades import v1001_to_v1002
from interaktiv.templates.upgrades import v1002_to_v1003
from plone import api
from plone.registry.interfaces import IRegistry
from Products.CMFCore.CatalogTool import CatalogTool
from zope.component import getUtility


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


class TestUpgradeV1002ToV1003(TestCase):
    layer = INTEGRATION_TESTING

    RECORD = "interaktiv.templates.allowed_types"

    def setUp(self):
        super().setUp()
        self.registry = getUtility(IRegistry)
        self.controlpanel = api.portal.get_tool("portal_controlpanel")
        del self.registry.records[self.RECORD]
        self.controlpanel.unregisterConfiglet("interaktiv-templates")

    def _configlet_ids(self):
        return [action.getId() for action in self.controlpanel.listActions()]

    def test_upgrade__adds_empty_setting(self):
        # precondition
        self.assertNotIn(self.RECORD, self.registry)

        # do it
        v1002_to_v1003.upgrade(None)

        # postcondition
        self.assertListEqual(self.registry[self.RECORD], [])

    def test_upgrade__adds_configlet(self):
        # precondition
        self.assertNotIn("interaktiv-templates", self._configlet_ids())

        # do it
        v1002_to_v1003.upgrade(None)

        # postcondition
        self.assertIn("interaktiv-templates", self._configlet_ids())

    def test_upgrade__keeps_a_setting_already_made(self):
        # setup
        v1002_to_v1003.upgrade(None)
        self.registry[self.RECORD] = ["Event"]

        # do it
        v1002_to_v1003.upgrade(None)

        # postcondition
        self.assertListEqual(self.registry[self.RECORD], ["Event"])
        self.assertEqual(self._configlet_ids().count("interaktiv-templates"), 1)
