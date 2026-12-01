from base64 import b64encode
from interaktiv.templates.testing import INTEGRATION_TESTING
from interaktiv.templates.tests import TestCase
from plone import api
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.restapi.services.types.get import TypesGet
from plone.restapi.testing import RelativeSession
from Products.Five.browser import BrowserView
from zope.event import notify
from ZPublisher.pubevents import PubStart


class TestTemplateBlocksSchemaProvider(TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        super().setUp()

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

    def test_types__released_type_gets_template_blocks(self):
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

    def test_types__unreleased_type_gets_no_template_blocks(self):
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

    def test_types__type_not_allowed_gets_no_template_blocks(self):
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

    def test_types__allowed_type_gets_template_blocks(self):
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

    def test_types__service_is_the_one_of_plone_restapi(self):
        # do it
        result = self.traverse("/plone/@types/Document", method="GET")

        # postcondition
        self.assertIn(TypesGet, type(result).__mro__)
        self.assertEqual(type(result).__mro__[1], TypesGet)

    def test_types__blocks_and_layout_share_new_ids(self):
        # setup
        self.create_template()
        service = self.traverse("/plone/@types/Document", method="GET")

        # do it
        result = service.reply()

        # postcondition
        blocks = result["properties"]["blocks"]["default"]
        layout = result["properties"]["blocks_layout"]["default"]
        self.assertListEqual(layout["items"], list(blocks))
        self.assertNotIn("block-1", blocks)

    def test_types__without_template_keeps_the_defaults_of_the_type(self):
        # setup
        service = self.traverse("/plone/@types/Document", method="GET")

        # do it
        result = service.reply()

        # postcondition
        blocks = result["properties"]["blocks"].get("default", {})
        self.assertNotIn(
            "Template Value", [block.get("value") for block in blocks.values()]
        )

    def test_types__override_of_another_package_keeps_its_own_and_gets_blocks(self):
        # setup
        # plone.rest mixes the view in the same way when it registers a service
        class OtherTypesGet(TypesGet, BrowserView):
            def reply_for_type(self):
                schema = super().reply_for_type()
                schema["properties"]["title"]["default"] = "Titel A"
                return schema

        self.create_template()
        self.traverse("/plone/@types/Document", method="GET")
        service = OtherTypesGet(self.portal, self.request)
        service.params = ["Document"]

        # do it
        result = service.reply()

        # postcondition
        self.assertEqual(result["properties"]["title"]["default"], "Titel A")
        blocks = result["properties"]["blocks"]["default"]
        self.assertListEqual(
            [block.get("value") for block in blocks.values()], ["Template Value"]
        )
