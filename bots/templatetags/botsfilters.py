# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import os

from django import template
from bots.models import routes, translate


register = template.Library()


@register.filter
def shortpath(path):
    if path:
        # url path
        if '://' in path:
            return path
        terug = os.path.basename(path)
        if terug:
            return terug
        # In some cases, there is no good filename.....
        return '(file)'
    return ''


def adminlinkfilter(query, key, field=None):
    path = '?e=1'
    if query:
        c = query.count()
        if c == 1:
            path = '%s/change/?' % query.first().pk
        elif c >> 1:
            if field:
                path = '?%s=%s&' % (field, key)
            else:
                path = '?q=%s&' % key
    return path


@register.filter
def adminlinker(key, ct):
    if ct == 'routes':
        try:
            query = routes.objects.filter(idroute=key)
            return adminlinkfilter(query, key, field='idroute')
        except:
            pass
    return '?e=1'


@register.filter
def get_translate(frommessagetype, tscript):
    try:
        translats = translate.objects.filter(frommessagetype=frommessagetype, tscript=tscript)
        if translats.count() == 1:
            return translats.first()
        if translats.count() > 1:
            return translats.filter(active=True).first()
    except:
        pass
    return None

# @register.filter
# def inchoices(value, choices):
#     return value in [v[0] for v in choices]
