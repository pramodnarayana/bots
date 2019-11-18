#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Bots jobqueue: manage bots jobs by priority
There is the xml/rpc listner part, to add jobs in the queue
And some threads to run jobs in the queue.
"""
from __future__ import absolute_import, division, print_function, unicode_literals

import atexit
import datetime
import logging
import os
import signal
import subprocess
import sys
import threading
import time

from django.utils.translation import ugettext as _

from . import botsinit
from . import botsglobal
from . import botslib

if sys.version_info[0] > 2:
    import queue
    from xmlrpc.server import SimpleXMLRPCServer
else:
    import Queue as queue
    from SimpleXMLRPCServer import SimpleXMLRPCServer

PROCESS_NAME = 'jobqueue'

# Job args
PRIORITY = 0
JOBNUMBER = 1
TASK = 2

logger = logging.getLogger(PROCESS_NAME)


class Jobqueue:
    """
    handles the jobqueue.
    methodes can be called over xmlrpc (except the methods starting with '_')
    """

    def __init__(self, jobqueue):
        """ """
        # queue list of jobs. in jobqueue are jobs are: (priority,jobnumber,task)
        self.jobqueue = jobqueue
        # to assign unique sequential job-number
        self.jobcounter = 0

    def addjob(self, task, priority):
        """Add job to queue"""
        # canonize task (to better find duplicates)??.
        # Is dangerous, as non-bots-tasks might be started....
        # first check if job already in queue
        for job in self.jobqueue.queue:
            if job[TASK] == task:
                if job[PRIORITY] != priority:
                    # change priority. is this useful?
                    job[PRIORITY] = priority
                    logger.info(
                        _('Duplicate job, changed priority to %(priority)s: %(task)s'),
                        {'priority': priority, 'task': task},
                    )
                    self._sort()
                    # zero or other code??
                    return 0
                logger.info(_('Duplicate job not added: %(task)s'), {'task': task})
                return 4
        # add the job
        self.jobcounter += 1
        job = [priority, self.jobcounter, task]
        self.jobqueue.put(job)
        logger.info(
            _('Added job %(job)s, priority %(priority)s: %(task)s'),
            {'job': self.jobcounter, 'priority': priority, 'task': task},
        )
        self._sort()
        return 0

    def listjobs(self):
        """List jobs queue"""
        if not self.jobqueue.empty():
            return list(self.jobqueue.queue)
        return 0

    def clearjobq(self):
        """Clear jobs queue"""
        self.jobqueue.queue.clear()
        logger.info(_('Job queue cleared.'))
        return 0

    def _sort(self):
        """Sort jobs by priority"""
        if not self.jobqueue.empty():
            # Lock queue
            self.jobqueue.mutex.acquire_lock()
            jobs = list(self.jobqueue.queue)
            jobs.sort(reverse=True)
            self.jobqueue.queue.clear()
            self.jobqueue.queue.extend(jobs)
            logger.debug(
                'Jobs queue: \n%s',
                ''.join(['%s\n' % repr(job) for job in self.jobqueue.queue])
            )
            # Unlock queue
            self.jobqueue.mutex.release_lock()


def maxruntimeerror(maxruntime, jobnumber, task_to_run):
    """ """
    logger.error(_('Job %(jobnumber)s exceeded maxruntime of %(maxruntime)s minutes'), locals())

    botslib.sendbotserrorreport(
        _('[Bots Job Queue] - Job exceeded maximum runtime'),
        _(
            'Job %(jobnumber)s exceeded maxruntime of %(maxruntime)s minutes:\n %(task_to_run)s'
            % locals()
        ),
    )


def launcher(jobqueue, maxruntime):
    """
    Bots jobqueue launcher
    Listen jobs in queue and subprocess each one
    """
    maxseconds = maxruntime * 60
    # allow jobqserver to start
    time.sleep(2)
    logger.debug(_('Job launcher running'))
    while True:
        # logger.debug('queue: %s', repr(jobqueue.queue))
        job = jobqueue.get(block=True, timeout=None)
        if job:
            logger.debug('job: %s', repr(job))
            jobnumber = job[1]
            task_to_run = job[2]
            # Start a timer thread for maxruntime error
            timer_thread = threading.Timer(
                maxseconds,
                maxruntimeerror,
                args=(maxruntime, jobnumber, task_to_run),
            )
            timer_thread.start()
            try:
                t0 = datetime.datetime.now()
                logger.info(_('Starting job %(jobnumber)s'), locals())
                result = subprocess.call(
                    task_to_run,
                    stdin=open(os.devnull, 'r'),
                    stdout=open(os.devnull, 'w'),
                    stderr=open(os.devnull, 'w'),
                )
                t1 = datetime.datetime.now()
                time_taken = (t1 - t0).seconds

                logger.info(
                    _(
                        'Finished job %(jobnumber)s, elapsed time: %(time_taken)ss,'
                        ' result %(result)s'
                    ),
                    locals()
                )
            except Exception as exc:
                logger.error(_('Error starting job %(jobnumber)s: %(exc)'), locals())

                botslib.sendbotserrorreport(
                    _('[Bots Job Queue] - Error starting job'),
                    _('Error starting job %(jobnumber)s:\n %(task_to_run)s\n\n %(exc)s') % locals())
                )

            timer_thread.cancel()
            jobqueue.task_done()


def start():
    # NOTE: bots directory should always be on PYTHONPATH - otherwise it will not start.
    # ***command line arguments**************************
    usage = """
    This is "%(name)s" version %(version)s,
    part of Bots open source edi translator (http://bots.sourceforge.net).
    Server program that ensures only a single bots-engine runs at any time,
    and no engine run requests are lost/discarded.
    Each request goes to a queue and is run in sequence when the previous run completes.
    Use of the job queue is optional and must be configured in bots.ini (jobqueue section,
    enabled = True).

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
                print(_('Error: configuration directory indicated, but no directory name.'))
                sys.exit(1)
        else:
            print(usage)
            sys.exit(0)
    # ***end handling command line arguments**************************

    # find locating of bots, configfiles, init paths etc.
    botsinit.generalinit(configdir)
    if not botsglobal.ini.getboolean('jobqueue', 'enabled', False):
        print(
            _(
                'Error: bots jobqueue is not enabled in %(configdir)s/bots.ini'
                % {'configdir': botsglobal.ini.get('directories', 'config')}
            )
        )
        sys.exit(1)

    botsinit.initserverlogging(PROCESS_NAME)
    # atexit.register(logging.shutdown)
    logger.log(25, 'Bots %s started.', PROCESS_NAME)
    logger.log(
        25,
        _('Bots %(PROCESS_NAME)s configdir: "%(configdir)s".'),
        {'PROCESS_NAME': PROCESS_NAME, 'configdir': botsglobal.ini.get('directories', 'config')},
    )
    port = botsglobal.ini.getint('jobqueue', 'port', 28082)
    logger.log(
        25,
        _('Bots %(PROCESS_NAME)s listens for xmlrpc at port: "%(port)s".'),
        {'PROCESS_NAME': PROCESS_NAME, 'port': port},
    )

    # Init job queue
    jobqueue = queue.Queue()
    atexit.register(jobqueue.join)

    # start launcher thread(s)
    maxruntime = botsglobal.ini.getint('settings', 'maxruntime', 60)
    nr_threads = botsglobal.ini.getint('jobqueue', 'nr_threads', 1)
    for __ in range(nr_threads):
        launcher_thread = threading.Thread(
            name='launcher',
            target=launcher,
            args=(jobqueue, maxruntime),
        )
        launcher_thread.start()
        atexit.register(launcher_thread.join)

    # the main thread is the xmlrpc server:
    # all adding, getting etc for jobqueue is done via xmlrpc.
    logger.info(_('Jobqueue server started.'))
    server = SimpleXMLRPCServer(('localhost', port), logRequests=False)
    server.register_instance(Jobqueue(jobqueue))
    atexit.register(server.shutdown)

    try:
        server.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        sys.stderr.write(os.linesep)
        logger.info(_('Exiting %s ...'), PROCESS_NAME)
        os.kill(os.getpid(), signal.SIGTERM)

    sys.exit(0)


if __name__ == '__main__':
    start()
