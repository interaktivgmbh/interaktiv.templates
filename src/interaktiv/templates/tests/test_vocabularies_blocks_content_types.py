from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from interaktiv.templates.vocabularies.blocks_content_types import blocks_content_types
from plone import api
from zope.component import getUtility
from zope.schema.interfaces import IVocabularyFactory
from zope.schema.interfaces import WrongContainedType


class TestBlocksContentTypesVocabulary(TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        super().setUp()
        self.folder_fti = api.portal.get_tool("portal_types")["Folder"]
        self.folder_behaviors = self.folder_fti.behaviors

    def tearDown(self):
        self.folder_fti._updateProperty("behaviors", self.folder_behaviors)
        super().tearDown()

    def test_vocabulary__contains_types_with_blocks(self):
        # do it
        result = blocks_content_types(self.portal)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Document", "Event", "News Item"})

    def test_vocabulary__excludes_template_types_site_and_lrf(self):
        # precondition
        self.assertIn(
            "volto.blocks", api.portal.get_tool("portal_types")["Template"].behaviors
        )

        # do it
        result = blocks_content_types(self.portal)

        # postcondition
        for portal_type in ("Template", "TemplatesContainer", "Plone Site", "LRF"):
            self.assertNotIn(portal_type, result)

    def test_vocabulary__contains_type_after_blocks_behavior_added(self):
        # precondition
        self.assertNotIn("Folder", blocks_content_types(self.portal))

        # setup
        self.folder_fti._updateProperty(
            "behaviors", (*self.folder_behaviors, "volto.blocks")
        )

        # do it
        result = blocks_content_types(self.portal)

        # postcondition
        self.assertIn("Folder", result)

    def test_vocabulary__tokens_equal_values(self):
        # do it
        result = blocks_content_types(self.portal)

        # postcondition
        for term in result:
            self.assertEqual(term.token, term.value)

    def test_vocabulary__is_registered(self):
        # do it
        result = getUtility(
            IVocabularyFactory, name="interaktiv.templates.BlocksContentTypes"
        )(self.portal)

        # postcondition
        self.assertListEqual(
            [term.value for term in result],
            [term.value for term in blocks_content_types(self.portal)],
        )


class TestBlocksContentTypesVocabularyAllowedTypes(TestCase):
    layer = INTEGRATION_TESTING

    RECORD = "interaktiv.templates.allowed_types"

    def setUp(self):
        super().setUp()
        self.templates_container = api.content.create(
            container=self.portal, type="TemplatesContainer", id="templates_container"
        )
        self.template = api.content.create(
            container=self.templates_container,
            type="Template",
            id="template_a",
            template_types=["Document"],
        )

    def test_vocabulary__contains_only_allowed_types(self):
        # setup
        api.portal.set_registry_record(self.RECORD, ["Event", "News Item"])

        # do it
        result = blocks_content_types(self.portal)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Event", "News Item"})

    def test_vocabulary__contains_all_types_without_a_choice(self):
        # setup
        api.portal.set_registry_record(self.RECORD, [])

        # do it
        result = blocks_content_types(self.portal)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Document", "Event", "News Item"})

    def test_vocabulary__template_keeps_its_type_that_is_no_longer_allowed(self):
        # setup
        api.portal.set_registry_record(self.RECORD, ["Event"])

        # do it
        result = blocks_content_types(self.template)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Document", "Event"})

    def test_vocabulary__content_in_a_template_offers_only_allowed_types(self):
        # setup
        api.portal.set_registry_record(self.RECORD, ["Event"])
        page = api.content.create(container=self.template, type="Document", id="page-a")

        # do it
        result = blocks_content_types(page)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Event"})

    def test_setting__refuses_a_type_without_blocks(self):
        # do it
        with self.assertRaises(WrongContainedType):
            api.portal.set_registry_record(self.RECORD, ["Event", "Folder"])
