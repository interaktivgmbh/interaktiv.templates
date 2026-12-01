from interaktiv.templates.contenttypes.template import ITemplate
from interaktiv.templates.vocabularies.blocks_content_types import is_allowed_type
from plone.app.uuid.utils import uuidToObject
from uuid import uuid4
from zope.annotation.interfaces import IAnnotations


TYPES_SERVICE = "@types"
TEMPLATE_BLOCKS_KEY = "interaktiv.templates.template_blocks"


def requested_portal_type(request) -> str | None:
    """The type a request to @types/<type> asks the schema of."""
    steps = list(getattr(request, "steps", None) or [])
    if TYPES_SERVICE not in steps:
        return None

    params = steps[len(steps) - steps[::-1].index(TYPES_SERVICE) :]

    return params[0] if len(params) == 1 else None


def _template_blocks(request) -> dict | None:
    portal_type = requested_portal_type(request)
    if portal_type is None:
        return None

    template = uuidToObject(request.form.get("template", ""))
    if not ITemplate.providedBy(template):
        return None

    if portal_type not in (template.template_types or []):
        return None

    if not is_allowed_type(portal_type):
        return None

    template_blocks = getattr(template, "blocks", {})
    template_blocks_layout = getattr(template, "blocks_layout", {})
    if not (template_blocks and template_blocks_layout):
        return None

    blocks = {}
    for block_id in template_blocks_layout["items"]:
        blocks[str(uuid4())] = template_blocks[block_id]

    return {"blocks": blocks, "blocks_layout": {"items": list(blocks)}}


def template_blocks(request) -> dict | None:
    """The blocks of the template the request names, under new ids; None without."""
    if request is None:
        return None

    # both fields are asked one after the other and need the same ids
    annotations = IAnnotations(request)
    if TEMPLATE_BLOCKS_KEY not in annotations:
        annotations[TEMPLATE_BLOCKS_KEY] = _template_blocks(request)

    return annotations[TEMPLATE_BLOCKS_KEY]


def common_prefix_length(path1: tuple[str, ...], path2: tuple[str, ...]) -> int:
    """Calculates the length of the common path prefix of two path tuples."""
    count = 0
    for a, b in zip(path1, path2, strict=False):
        if a == b:
            count += 1
        else:
            break
    return count
