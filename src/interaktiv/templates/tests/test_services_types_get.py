from base64 import b64encode
from interaktiv.templates.services.types.get import InteraktivTemplatesTypesGet
from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from plone import api
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.restapi.services.types.get import TypesGet
from plone.restapi.testing import RelativeSession
from unittest.mock import patch
from zope.event import notify
from ZPublisher.pubevents import PubStart


class TestTemplatesTypesGet(TestCase):
    layer = INTEGRATION_TESTING
    service: InteraktivTemplatesTypesGet

    def setUp(self):
        super().setUp()

        self.service = self.traverse("/plone/@types/Document", method="GET")

        portal_url = self.portal.absolute_url()
        self.api_session = RelativeSession(portal_url, test=self)
        self.api_session.headers.update({"Accept": "application/json"})
        self.api_session.auth = (SITE_OWNER_NAME, SITE_OWNER_PASSWORD)

    # from plone.restapi tests
    def traverse(self, path="/plone", accept="application/json", method="GET"):
        request = self.layer["request"]
        request.environ["PATH_INFO"] = path
        request.environ["PATH_TRANSLATED"] = path
        request.environ["HTTP_ACCEPT"] = accept
        request.environ["REQUEST_METHOD"] = method
        auth = f"{SITE_OWNER_NAME}:{SITE_OWNER_PASSWORD}"
        request._auth = f"Basic {b64encode(auth.encode('utf8')).decode('utf8')}"
        notify(PubStart(request))
        return request.traverse(path)

    def test_services_types_get__processes_schema(self):
        # setup
        mock_schema = {"properties": {}}

        # do it
        with (
            patch.object(
                TypesGet, "reply_for_type", return_value=mock_schema
            ) as mock_super_reply,
            patch(
                "interaktiv.templates.services.types.get.get_schema_from_template",
                return_value=mock_schema,
            ) as mock_get_schema_from_template,
        ):
            result = self.service.reply_for_type()

        # post condition
        mock_super_reply.assert_called_once()
        mock_get_schema_from_template.assert_called_once_with(mock_schema, "Document")
        self.assertEqual(result, mock_schema)

    def create_template(self) -> None:
        templates_container = api.content.create(
            container=self.portal, type="TemplatesContainer", id="templates_container"
        )
        template = api.content.create(
            container=templates_container,
            type="Template",
            id="template",
            template_types=["Document"],
            blocks={"block-1": {"@type": "slate", "value": "Template Value"}},
            blocks_layout={"items": ["block-1"]},
        )
        self.request.form["template"] = template.UID()

    def test_services_types_get__released_type_gets_template_blocks(self):
        # setup
        self.create_template()
        service = self.traverse("/plone/@types/Document", method="GET")

        # do it
        result = service.reply()

        # postcondition
        blocks = result["properties"]["blocks"]["default"]
        self.assertListEqual(
            [block.get("value") for block in blocks.values()], ["Template Value"]
        )

    def test_services_types_get__unreleased_type_gets_no_template_blocks(self):
        # setup
        self.create_template()
        service = self.traverse("/plone/@types/Event", method="GET")

        # do it
        result = service.reply()

        # postcondition
        blocks = result["properties"]["blocks"].get("default", {})
        self.assertNotIn(
            "Template Value", [block.get("value") for block in blocks.values()]
        )

    def test_services_types_get__type_not_allowed_gets_no_template_blocks(self):
        # setup
        self.create_template()
        api.portal.set_registry_record("interaktiv.templates.allowed_types", ["Event"])
        service = self.traverse("/plone/@types/Document", method="GET")

        # do it
        result = service.reply()

        # postcondition
        blocks = result["properties"]["blocks"].get("default", {})
        self.assertNotIn(
            "Template Value", [block.get("value") for block in blocks.values()]
        )

    def test_services_types_get__allowed_type_gets_template_blocks(self):
        # setup
        self.create_template()
        api.portal.set_registry_record(
            "interaktiv.templates.allowed_types", ["Document"]
        )
        service = self.traverse("/plone/@types/Document", method="GET")

        # do it
        result = service.reply()

        # postcondition
        blocks = result["properties"]["blocks"]["default"]
        self.assertListEqual(
            [block.get("value") for block in blocks.values()], ["Template Value"]
        )
