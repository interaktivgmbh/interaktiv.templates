from plone import api
from Products.CMFCore.CatalogTool import CatalogTool
from Products.GenericSetup.tool import SetupTool


DEFAULT_TEMPLATE_TYPES = ["Document"]


# noinspection PyUnusedLocal
def upgrade(site_setup: SetupTool | None = None) -> None:
    catalog: CatalogTool = api.portal.get_tool("portal_catalog")

    if "template_types" not in catalog.indexes():
        catalog.addIndex("template_types", "KeywordIndex")
    if "template_types" not in catalog.schema():
        catalog.addColumn("template_types")

    for brain in catalog.unrestrictedSearchResults(portal_type="Template"):
        template = brain._unrestrictedGetObject()
        if not template.template_types:
            template.template_types = list(DEFAULT_TEMPLATE_TYPES)
        template.reindexObject()
