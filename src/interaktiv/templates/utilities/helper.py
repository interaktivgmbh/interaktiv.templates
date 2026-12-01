from interaktiv.templates.contenttypes.template import ITemplate
from interaktiv.templates.vocabularies.blocks_content_types import is_allowed_type
from plone.app.uuid.utils import uuidToObject
from uuid import uuid4
from zope.globalrequest import getRequest


def get_schema_from_template(schema: dict, portal_type: str) -> dict:
    request = getRequest()
    if not request:
        return schema

    if "blocks_layout" not in schema["properties"]:
        return schema

    template_uid = request.form.get("template", "")
    template = uuidToObject(template_uid)

    if not ITemplate.providedBy(template):
        return schema

    if portal_type not in (template.template_types or []):
        return schema

    if not is_allowed_type(portal_type):
        return schema

    template_blocks = getattr(template, "blocks", {})
    template_blocks_layout = getattr(template, "blocks_layout", {})
    if not (template_blocks and template_blocks_layout):
        return schema

    schema["properties"]["blocks"]["default"] = {}
    schema["properties"]["blocks_layout"]["default"]["items"] = []
    for block_id in template_blocks_layout["items"]:
        new_block_id = str(uuid4())

        schema["properties"]["blocks"]["default"][new_block_id] = template_blocks[
            block_id
        ]
        schema["properties"]["blocks_layout"]["default"]["items"].append(new_block_id)

    return schema


def common_prefix_length(path1: tuple[str, ...], path2: tuple[str, ...]) -> int:
    """Calculates the length of the common path prefix of two path tuples."""
    count = 0
    for a, b in zip(path1, path2, strict=False):
        if a == b:
            count += 1
        else:
            break
    return count
