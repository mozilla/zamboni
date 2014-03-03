import json

from django.template.context import get_standard_processors

import jingo
from rest_framework.renderers import (JSONRenderer as BaseJSONRenderer,
                                      XMLRenderer)

import amo
from amo.utils import JSONEncoder


class JSONRenderer(BaseJSONRenderer):

    encoder_class = JSONEncoder

    def render(self, data, *args, **kwargs):
        """
        Serialize with JSONEncoder and reload the json to generate
        a valid dict.
        """
        data = json.loads(json.dumps(data, cls=self.encoder_class))
        return super(JSONRenderer, self).render(data, *args, **kwargs)


class XMLTemplateRenderer(XMLRenderer):
    """
    Renders an XML template. Supports `template_name` kwargs from `Response`
    object or as class attribute.
    """

    def render(self, data, accepted_media_type=None, renderer_context=None):
        request = renderer_context['request']
        response = renderer_context['response']
        if not hasattr(self, 'template_name') and not response.template_name:
            raise Exception('the Response object is missing a "template_name"'
                            ' attribute.')

        template_name = response.template_name or self.template_name
        # This is a renderer that ensures a proper escaping.
        # Jingo.render does not do the job here.
        xml_env = jingo.env.overlay()
        old_finalize = xml_env.finalize
        xml_env.finalize = (
            lambda x: amo.helpers.strip_controls(old_finalize(x)))
        if not jingo._helpers_loaded:
            jingo.load_helpers()
        for processor in get_standard_processors():
            data.update(processor(request))
        template = xml_env.get_template(template_name)
        return template.render(data)
