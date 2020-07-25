from __future__ import unicode_literals

import datetime

from . import botsglobal
from . import models
from .models import reverse_lazy
from . import viewlib


# save vars initialised at startup
my_context = {}


def set_context(request):
    """set variables in the context of templates."""
    if not my_context:
        # most context vars are from bots.ini or database. initialise these at startup
        my_context['bots_environment_text'] = botsglobal.ini.get(
            'webserver', 'environment_text', ' '
        )
        my_context['bots_environment_text_style'] = botsglobal.ini.get(
            'webserver', 'environment_text_style', 'color:%s' % botsglobal.ini.get(
                'webserver', 'environment_text_color', '#000')
        )
        my_context['botslogo'] = botsglobal.ini.get('webserver', 'botslogo', 'bots/botslogo.html')
        my_context['botsmenu'] = botsglobal.ini.get('webserver', 'botsmenu', 'bots/menu.html')
        my_context['bots_touchscreen'] = botsglobal.ini.getboolean(
            'webserver', 'bots_touchscreen', False
        )
        my_context['menu_automaticretrycommunication'] = botsglobal.ini.getboolean(
            'webserver', 'menu_automaticretrycommunication', False
        )
        my_context['menu_cleanup'] = botsglobal.ini.getboolean('webserver', 'menu_cleanup', False)
        # in bots.ini it is possible to add custom menus
        if botsglobal.ini.has_section('custommenus'):
            my_context['custom_menuname'] = botsglobal.ini.get('custommenus', 'menuname', 'Custom')
            my_context['custom_menus'] = [
                (key.title(), value)
                for key, value in botsglobal.ini.items('custommenus')
                if key != 'menuname'
            ]
        my_context['editypes'] = models.EDITYPES
        my_context['channeltypes'] = models.CHANNELTYPE

    # in bots.ini can be indicated that all routes (in config->routes, if route is activated)
    # can be run individually via menu
    if botsglobal.ini.get('webserver', 'menu_all_routes', '') == 'notindefaultrun':
        my_context['menu_all_routes'] = list(
            models.routes.objects.values_list('idroute', flat=True)
            .filter(active=True)
            .filter(notindefaultrun=True)
            .order_by('idroute')
            .distinct()
        )
    elif botsglobal.ini.getboolean('webserver', 'menu_all_routes', False):
        my_context['menu_all_routes'] = list(
            models.routes.objects.values_list('idroute', flat=True)
            .filter(active=True)
            .order_by('idroute')
            .distinct()
        )

    # bots_http_path is used in name of browser-window; this is derived from url/path
    bots_http_path = request.get_full_path()
    if bots_http_path.startswith(str(reverse_lazy('admin:app_list', kwargs={'app_label': 'bots'}))):
        bots_http_path = bots_http_path[12:]
    else:
        bots_http_path = bots_http_path[1:]
    if bots_http_path:
        if bots_http_path[-1] == '/':
            bots_http_path = bots_http_path[:-1]
    else:
        bots_http_path = 'home'
    my_context['bots_http_path'] = bots_http_path

    my_context['bots_mindate'] = datetime.datetime.strptime(
        viewlib.datetimefrom(), viewlib.DT_FORMAT
    )
    my_context['bots_maxdate'] = datetime.datetime.strptime(
        viewlib.datetimeuntil(), viewlib.DT_FORMAT
    )

    # ***variables are set now for template use, eg {{ bots_environment_text }}
    return my_context
