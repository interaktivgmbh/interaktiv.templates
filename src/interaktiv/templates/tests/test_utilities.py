from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from interaktiv.templates.utilities.helper import requested_portal_type
from interaktiv.templates.utilities.helper import template_blocks
from interaktiv.templates.utilities.helper import TEMPLATE_BLOCKS_KEY
from plone import api
from unittest.mock import MagicMock
from zope.annotation.interfaces import IAnnotations


class TestRequestedPortalType(TestCase):
    layer = INTEGRATION_TESTING

    def request_with_steps(self, steps: list) -> MagicMock:
        request = MagicMock()
        request.steps = steps
        return request

    def test_requested_portal_type__is_the_step_after_the_service(self):
        # setup
        request = self.request_with_steps(["plone", "@types", "News Item"])

        # do it
        result = requested_portal_type(request)

        # postcondition
        self.assertEqual(result, "News Item")

    def test_requested_portal_type__none_for_another_service(self):
        # setup
        request = self.request_with_steps(["plone", "@search"])

        # do it
        result = requested_portal_type(request)

        # postcondition
        self.assertIsNone(result)

    def test_requested_portal_type__none_for_the_list_of_types(self):
        # setup
        request = self.request_with_steps(["plone", "@types"])

        # do it
        result = requested_portal_type(request)

        # postcondition
        self.assertIsNone(result)

    def test_requested_portal_type__none_for_a_single_field(self):
        # setup
        request = self.request_with_steps(["plone", "@types", "Document", "title"])

        # do it
        result = requested_portal_type(request)

        # postcondition
        self.assertIsNone(result)

    def test_requested_portal_type__none_without_steps(self):
        # setup
        request = MagicMock(spec=[])

        # do it
        result = requested_portal_type(request)

        # postcondition
        self.assertIsNone(result)


class TestTemplateBlocks(TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        super().setUp()
        self.templates_container = api.content.create(
            container=self.portal, type="TemplatesContainer", id="templates_container"
        )
        self.template = api.content.create(
            container=self.templates_container,
            type="Template",
            id="template",
            template_types=["Document"],
            blocks={"block-1": {"@type": "slate"}},
            blocks_layout={"items": ["block-1"]},
        )
        self.request.form["template"] = self.template.UID()
        self.steps = self.request.steps
        self.request.steps = ["plone", "@types", "Document"]

    def tearDown(self):
        self.request.form.pop("template", None)
        self.request.steps = self.steps
        IAnnotations(self.request).pop(TEMPLATE_BLOCKS_KEY, None)
        super().tearDown()

    def test_released_type__applies_template_blocks(self):
        # do it
        result = template_blocks(self.request)

        # postcondition
        self.assertListEqual(list(result["blocks"].values()), [{"@type": "slate"}])
        self.assertListEqual(result["blocks_layout"]["items"], list(result["blocks"]))
        self.assertNotIn("block-1", result["blocks"])

    def test_unreleased_type__none(self):
        # setup
        self.request.steps = ["plone", "@types", "Event"]

        # do it
        result = template_blocks(self.request)

        # postcondition
        self.assertIsNone(result)

    def test_template_without_types__none(self):
        # setup
        self.template.template_types = None

        # do it
        result = template_blocks(self.request)

        # postcondition
        self.assertIsNone(result)

    def test_uid_of_non_template__none(self):
        # setup
        document = api.content.create(
            container=self.template,
            type="Document",
            id="document",
            blocks={"block-2": {"@type": "slate"}},
            blocks_layout={"items": ["block-2"]},
        )
        self.request.form["template"] = document.UID()

        # precondition
        self.assertListEqual(document.template_types, ["Document"])

        # do it
        result = template_blocks(self.request)

        # postcondition
        self.assertIsNone(result)

    def test_template_without_blocks__none(self):
        # setup
        self.template.blocks = {}
        self.template.blocks_layout = {"items": []}

        # do it
        result = template_blocks(self.request)

        # postcondition
        self.assertIsNone(result)

    def test_unknown_template__none(self):
        # setup
        self.request.form["template"] = "uid-a"

        # do it
        result = template_blocks(self.request)

        # postcondition
        self.assertIsNone(result)

    def test_no_request__none(self):
        # do it
        result = template_blocks(None)

        # postcondition
        self.assertIsNone(result)

    def test_asked_twice__same_ids(self):
        # do it
        first = template_blocks(self.request)
        second = template_blocks(self.request)

        # postcondition
        self.assertListEqual(list(first["blocks"]), list(second["blocks"]))
