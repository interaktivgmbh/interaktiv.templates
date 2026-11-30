from interaktiv.templates.interfaces import IInteraktivTemplatesLayer
from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from interaktiv.templates.vocabularies.blocks_content_types import (
    available_content_types,
)
from plone import api
from plone.restapi.controlpanels.interfaces import IControlpanel
from plone.restapi.interfaces import ISerializeToJson
from zope.component import getAdapters
from zope.interface import alsoProvides


RECORD = "interaktiv.templates.allowed_types"


class TestTemplatesSettings(TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        super().setUp()
        alsoProvides(self.request, IInteraktivTemplatesLayer)

    def _panel(self):
        panels = dict(getAdapters((self.portal, self.request), IControlpanel))
        panel = panels["interaktiv-templates"]
        # the service names a panel as it lists them
        panel.__name__ = "interaktiv-templates"
        return panel

    def test_setting__is_empty_by_default(self):
        # do it
        result = api.portal.get_registry_record(RECORD)

        # postcondition
        self.assertListEqual(result, [])

    def test_setting__takes_a_type_with_blocks(self):
        # do it
        api.portal.set_registry_record(RECORD, ["Event"])

        # postcondition
        self.assertListEqual(api.portal.get_registry_record(RECORD), ["Event"])

    def test_controlpanel__is_listed_with_title_and_group(self):
        # do it
        result = self._panel()

        # postcondition
        self.assertEqual(result.title, "Templates")
        self.assertTrue(result.group)

    def test_controlpanel__serializes_the_setting(self):
        # setup
        api.portal.set_registry_record(RECORD, ["Event"])

        # do it
        result = ISerializeToJson(self._panel())()

        # postcondition
        self.assertIn("allowed_types", result["schema"]["properties"])
        values = [entry["token"] for entry in result["data"]["allowed_types"]]
        self.assertListEqual(values, ["Event"])


class TestAvailableContentTypesVocabulary(TestCase):
    layer = INTEGRATION_TESTING

    def test_vocabulary__contains_types_with_blocks(self):
        # do it
        result = available_content_types(self.portal)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Document", "Event", "News Item"})

    def test_vocabulary__keeps_types_with_blocks_when_setting_is_set(self):
        # setup
        api.portal.set_registry_record(RECORD, ["Event"])

        # do it
        result = available_content_types(self.portal)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Document", "Event", "News Item"})

    def test_vocabulary__keeps_stored_type_that_went_away(self):
        # setup
        api.portal.set_registry_record(RECORD, ["Event"])
        fti = api.portal.get_tool("portal_types")["Event"]
        behaviors = fti.behaviors
        fti._updateProperty(
            "behaviors", tuple(name for name in behaviors if name != "volto.blocks")
        )
        self.addCleanup(fti._updateProperty, "behaviors", behaviors)

        # do it
        result = available_content_types(self.portal)

        # postcondition
        self.assertSetEqual(set(result.by_value), {"Document", "Event", "News Item"})
        self.assertEqual(result.getTerm("Event").title, "Event")
