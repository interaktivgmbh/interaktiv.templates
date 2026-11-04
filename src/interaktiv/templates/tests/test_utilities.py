from interaktiv.templates.contenttypes.template import ITemplate
from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from interaktiv.templates.utilities.helper import get_schema_from_template
from plone import api
from unittest.mock import MagicMock
from unittest.mock import patch
from zope.interface import alsoProvides


class TestHelper(TestCase):
    layer = INTEGRATION_TESTING

    def test_no_request_returns_same_schema(self):
        # setup
        schema = {"properties": {}}

        # do it
        with patch(
            "interaktiv.templates.utilities.helper.getRequest", return_value=None
        ):
            result = get_schema_from_template(schema, "Document")

        # postcondition
        self.assertEqual(result, schema)

    def test_no_blocks_layout_in_properties_returns_same_schema(self):
        # setup
        schema = {"properties": {}}
        mock_request = MagicMock()

        # do it
        with patch(
            "interaktiv.templates.utilities.helper.getRequest",
            return_value=mock_request,
        ):
            result = get_schema_from_template(schema, "Document")

        # postcondition
        self.assertEqual(result, schema)

    def test_template_not_found_returns_same_schema(self):
        # setup
        schema = {"properties": {"blocks_layout": {}}}
        mock_request = MagicMock()
        mock_request.form = {"template": "nonexistent-template-id"}

        # do it
        with patch(
            "interaktiv.templates.utilities.helper.getRequest",
            return_value=mock_request,
        ):
            result = get_schema_from_template(schema, "Document")

        # postcondition
        self.assertEqual(result, schema)

    def test_template_blocks_missing_returns_same_schema(self):
        # setup
        schema = {"properties": {"blocks_layout": {}}}
        mock_request = MagicMock()
        mock_request.form = {"template": "template-id"}
        mock_template = MagicMock()
        alsoProvides(mock_template, ITemplate)
        mock_template.template_types = ["Document"]
        mock_template.blocks = {}
        mock_template.blocks_layout = {}

        # do it
        with (
            patch(
                "interaktiv.templates.utilities.helper.getRequest",
                return_value=mock_request,
            ),
            patch(
                "interaktiv.templates.utilities.helper.uuidToObject",
                return_value=mock_template,
            ),
        ):
            result = get_schema_from_template(schema, "Document")

        # postcondition
        self.assertEqual(result, schema)

    def test_schema_updated_with_template_blocks(self):
        # setup
        schema = {
            "properties": {
                "blocks": {"default": {}},
                "blocks_layout": {"default": {"items": []}},
            }
        }
        mock_request = MagicMock()
        mock_request.form = {"template": "template-id"}
        mock_template = MagicMock()
        alsoProvides(mock_template, ITemplate)
        mock_template.template_types = ["Document"]
        mock_template.blocks = {"block-1": {"type": "text"}}
        mock_template.blocks_layout = {"items": ["block-1"]}

        # do it
        with (
            patch(
                "interaktiv.templates.utilities.helper.getRequest",
                return_value=mock_request,
            ),
            patch(
                "interaktiv.templates.utilities.helper.uuidToObject",
                return_value=mock_template,
            ),
            patch(
                "interaktiv.templates.utilities.helper.uuid4",
                side_effect=["new-block-id"],
            ),
        ):
            result = get_schema_from_template(schema, "Document")

        # postcondition
        expected_schema = {
            "properties": {
                "blocks": {"default": {"new-block-id": {"type": "text"}}},
                "blocks_layout": {"default": {"items": ["new-block-id"]}},
            }
        }
        self.assertEqual(result, expected_schema)


class TestHelperTemplateTypes(TestCase):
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

    def tearDown(self):
        self.request.form.pop("template", None)
        super().tearDown()

    def get_schema(self) -> dict:
        return {
            "properties": {
                "blocks": {"default": {}},
                "blocks_layout": {"default": {"items": []}},
            }
        }

    def test_released_type__applies_template_blocks(self):
        # do it
        result = get_schema_from_template(self.get_schema(), "Document")

        # postcondition
        blocks = result["properties"]["blocks"]["default"]
        self.assertListEqual(list(blocks.values()), [{"@type": "slate"}])

    def test_unreleased_type__keeps_schema(self):
        # do it
        result = get_schema_from_template(self.get_schema(), "Event")

        # postcondition
        self.assertDictEqual(result, self.get_schema())

    def test_template_without_types__keeps_schema(self):
        # setup
        self.template.template_types = None

        # do it
        result = get_schema_from_template(self.get_schema(), "Document")

        # postcondition
        self.assertDictEqual(result, self.get_schema())

    def test_uid_of_non_template__keeps_schema(self):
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
        result = get_schema_from_template(self.get_schema(), "Document")

        # postcondition
        self.assertDictEqual(result, self.get_schema())
