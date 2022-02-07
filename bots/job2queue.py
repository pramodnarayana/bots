#!/usr/bin/env python
"""
Bots job2queue: Send job to bots jobqueue
"""
from __future__ import print_function
from __future__ import unicode_literals

import os
import socket
import sys

from django.utils.translation import gettext as _

# Bots-modules
from . import botsinit
from . import botsglobal

if sys.version_info[0] > 2:
    basestring = unicode = str
    import xmlrpc.client as xmlrpclib
else:
    import xmlrpclib


JOBQUEUEMESSAGE2TXT = {
    0: _('OK, job added to queue.'),
    1: _('Error, job not added to queue. Can not contact jobqueue-server !'),
    4: _('Duplicate, job already in queue, not added.'),
}


def send_job_to_jobqueue(task_args, priority=5):
    """
    adds a new job to the bots-jobqueueserver.
    is an xmlrpc client.
    Import this function in eg views.py.
    Received return codes  from jobqueueserver:
    0 = OK, job added to job queue.
    4 = job is a duplicate of job already in the queue
    """
    try:
        remote_server = xmlrpclib.ServerProxy(
            'http://localhost:' + unicode(botsglobal.ini.getint('jobqueue', 'port', 28082))
        )
        return remote_server.addjob(task_args, priority)
    except socket.error as exc:
        print('socket.error', exc)
        # jobqueueserver server not active
        return 1


def start():
    # NOTE: bots directory should always be on PYTHONPATH - otherwise it will not start.
    # ***command line arguments**************************
    # if config (-c option):
    #       - is before job argument:
    #               - will be used as config-dir of job2queue it self and not for job
    #       - is after job argument:
    #               - use both as config-dir of job2queue and as -c option of job.
    #       - is before and after job argument:
    #               - use only the after...
    #                 could change that but seems not to be useful.
    usage = """
    This is "%(name)s" version %(version)s,
    part of Bots open source edi translator (http://bots.sourceforge.net).
    Places a job in the bots jobqueue.
    Bots jobqueue takes care of correct processing of jobs.

    Usage:
        %(name)s  [-c<directory>] [-p<priority>] job [job-parameters]

    Options:
        -c<directory>   directory for configuration files (default: config).
        -p<priority>    priority of job, 1-9 (default: 5, highest priority is 1).

    Example of usage:
        %(name)s bots-engine
        %(name)s /usr/local/bin/bots-engine
        %(name)s -p1 bots-engine -cconfig2 myroute
        
    """ % {
        'name': os.path.basename(sys.argv[0]),
        'version': botsglobal.version,
    }
    configdir = None
    # default value
    priority = 5
    task_args = []
    for arg in sys.argv[1:]:
        if arg.startswith('-c'):
            configdir = arg[2:]
            if not configdir:
                print(_('Error: configuration directory indicated, but no directory name.'))
                sys.exit(1)
            if task_args:
                task_args.append(arg)
        elif arg.startswith('-p'):
            try:
                priority = int(arg[2:])
            except:
                print(_('Error: priority should be numeric (1=highest, 9=lowest).'))
                sys.exit(1)
        elif arg in ['?', '/?', '-h', '--help']:
            print(usage)
            sys.exit(0)
        else:
            task_args.append(arg)
    # ***end handling command line arguments**************************

    botsinit.generalinit(configdir)
    if not botsglobal.ini.getboolean('jobqueue', 'enabled', False):
        print(
            _(
                'Error: bots jobqueue is not enabled in %(configdir)s/bots.ini'
                % {'configdir': botsglobal.ini.get('directories', 'config')}
            )
        )
        sys.exit(1)

    terug = send_job_to_jobqueue(task_args, priority)
    print(JOBQUEUEMESSAGE2TXT[terug])
    sys.exit(terug)


if __name__ == '__main__':
    start()
