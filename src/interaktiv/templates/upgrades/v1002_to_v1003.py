from plone import api
from Products.GenericSetup.tool import SetupTool


PROFILE_ID = "profile-interaktiv.templates:default"


# noinspection PyUnusedLocal
def upgrade(site_setup: SetupTool | None = None) -> None:
    setup: SetupTool = api.portal.get_tool("portal_setup")

    setup.runImportStepFromProfile(PROFILE_ID, "plone.app.registry")
    setup.runImportStepFromProfile(PROFILE_ID, "controlpanel")
