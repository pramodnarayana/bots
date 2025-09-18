"""
Bots plugoutindex

Create usersys/index.py
"""

import os
import sys

from . import botsinit
from . import botsglobal


def start():
    """
    Create usersys/index.py
    """
    usage = """
    This is "%(name)s" version %(version)s, part of Bots open source edi translator (https://bots-edi.org).
    A utility to generate the index file of a plugin; this can be seen as a database dump of the configuration.
    This is eg useful for version control.
    Usage:
        %(name)s  -c<directory>
    Options:
        -c<directory>   directory for configuration files (default: config).

    """ % {
        'name': os.path.basename(sys.argv[0]),
        'version': botsglobal.version,
    }
    configdir = None
    for arg in sys.argv[1:]:
        if arg.startswith('-c'):
            configdir = arg[2:]
            if not configdir:
                print('Error: configuration directory indicated, but no directory name.')
                sys.exit(1)
        else:
            print(usage)
            sys.exit(0)
    # ***end handling command line arguments**************************

    # find locating of bots, configfiles, init paths etc.
    botsinit.generalinit(configdir)

    # import here, import at start of file gives error; first initialize.  # pylint: disable=import-outside-toplevel
    from . import pluglib

    usersys = botsglobal.ini.get('directories', 'usersysabs')
    index_filename = os.path.join(usersys, 'index.py')
    dummy_for_cleaned_data = {
        'databaseconfiguration': True,
        'umlists': botsglobal.ini.getboolean('settings', 'codelists_in_plugin', True),
        'databasetransactions': False,
    }
    pluglib.make_index(dummy_for_cleaned_data, index_filename)


if __name__ == '__main__':
    start()
