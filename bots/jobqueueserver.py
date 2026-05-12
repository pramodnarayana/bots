# -*- coding: utf-8 -*-
"""
Bots jobqueue: manage bots jobs by priority
There is the xml/rpc listner part, to add jobs in the queue
And some threads to run jobs in the queue.
"""

import atexit
import json
import logging
import os
import queue
import signal
import subprocess
import sys
import threading
import time
from urllib.parse import urlparse, parse_qs
from xmlrpc.server import SimpleXMLRPCServer, SimpleXMLRPCRequestHandler

import defusedxml.xmlrpc

from . import botsglobal
from . import botsinit
from . import botslib
from .botsinit import LOG_LEVELS, STARTINFO
from .botslib import gettext as _

# security patch of xmlrpc lib
defusedxml.xmlrpc.monkey_patch()

STDOUT = STDERR = subprocess.PIPE

# Job args
PRIORITY = 0
JOBNUMBER = 1
TASK = 2
PRIORITY_BLOCKING = 3

logger = logging.getLogger(__name__)

BOTS_TASKS = ['bots-engine']
AUTHORIZED_TASKS = BOTS_TASKS[:]
# Ensure bots-engine is always authorized even if not in PATH during server start
for path in os.environ.get('PATH', '').split(';' if os.name == 'nt' else ':'):
    for bots_task in BOTS_TASKS:
        task_path = os.path.join(path, bots_task)
        if os.path.isfile(task_path) and task_path not in AUTHORIZED_TASKS:
            AUTHORIZED_TASKS.append(task_path)


class JobqueueRequestHandler(SimpleXMLRPCRequestHandler):
    """Handler for XML-RPC and HTTP GET for the jobqueue."""

    def authenticate_api_key(self):
        """Check if the API-key in the URL is valid."""
        # Note: avoid circular import by importing inside method
        from .models import UserProfile
        from django.db import close_old_connections
        close_old_connections()
        query = parse_qs(urlparse(self.path).query)
        api_key = query.get('apikey', [None])[0]

        if not api_key:
            return False, 'API key is mandatory'

        # Find profile/user in database
        try:
            profile = UserProfile.objects.select_related('user').get(apikey=api_key)
            if not profile.user.is_active:
                return False, 'User is not active'
            return True, None
        except UserProfile.DoesNotExist:
            return False, 'Invalid API key'
        except Exception as exc:
            logger.exception(f'Error during API key authentication: {exc}')
            return False, f'Internal authentication error'

    def do_GET(self):
        """Handle HTTP GET requests to list jobs."""
        if self.path.startswith('/api/'):
            is_valid, error_msg = self.authenticate_api_key()
            if not is_valid:
                self.send_response(401)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': error_msg}).encode('utf-8'))
                return

        parsed_path = urlparse(self.path)
        if parsed_path.path == '/':
            instance = getattr(self.server, 'instance', None)
            if instance:
                jobs = instance.listjobs()
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                environment_text = botsglobal.ini.get('webserver', 'environment_text')
                content = f'<html><body><h1>{environment_text} Job Queue</h1>'

                # Active Jobs
                active_jobs = jobs.get('active', [])
                if active_jobs:
                    content += '<h2>Active Jobs</h2>'
                    content += '<table border="1"><tr><th>Job ID</th><th>Task</th></tr>'
                    for job in active_jobs:
                        content += '<tr><td>%s</td><td>%s</td></tr>' % (
                            job[JOBNUMBER], ' '.join(job[TASK]))
                    content += '</table>'

                # Queued Jobs
                queued_jobs = jobs.get('queued', [])
                if queued_jobs:
                    content += '<h2>Queued Jobs</h2>'
                    content += '<table border="1"><tr><th>Priority</th><th>Job ID</th><th>Task</th></tr>'
                    for job in queued_jobs:
                        content += '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                            job[PRIORITY], job[JOBNUMBER], ' '.join(job[TASK]))
                    content += '</table>'

                if not active_jobs and not queued_jobs:
                    content += '<p>The job queue is empty.</p>'

                content += '</body></html>'
                self.wfile.write(content.encode('utf-8'))
            else:
                self.send_error(500, 'Server instance not found.')
        elif parsed_path.path == '/api/status':
            instance = getattr(self.server, 'instance', None)
            if instance:
                jobs = instance.listjobs()
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(jobs).encode('utf-8'))
            else:
                self.send_error(500, 'Server instance not found.')
        else:
            self.send_error(404, 'File not found.')

    def do_POST(self):
        """Handle HTTP POST requests (XML-RPC and REST API)."""
        parsed_path = urlparse(self.path)
        if parsed_path.path.startswith('/api/'):
            is_valid, error_msg = self.authenticate_api_key()
            if not is_valid:
                self.send_response(401)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': error_msg}).encode('utf-8'))
                return

        if parsed_path.path == '/api/add':
            # REST API: Add job
            instance = getattr(self.server, 'instance', None)
            if not instance:
                self.send_error(500, 'Server instance not found.')
                return

            try:
                content_length = int(self.headers.get('Content-Length', 0))
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode('utf-8'))

                task = data.get('task')
                arguments = data.get('arguments')
                priority = data.get('priority', botsglobal.ini.getint("jobqueue", "reserved_priority_threshold", 1) + 1)
                priority_blocking = data.get('priority_blocking')

                if not task:
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'No task specified'}).encode('utf-8'))
                    return

                result_code = instance.addjob(task, priority, priority_blocking, arguments=arguments)

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'result_code': result_code}).encode('utf-8'))
            except Exception as exc:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(exc)}).encode('utf-8'))
        else:
            # Fallback for XML-RPC POST requests
            super().do_POST()

    def do_DELETE(self):
        """Handle HTTP DELETE requests (REST API)."""
        parsed_path = urlparse(self.path)
        if parsed_path.path.startswith('/api/'):
            is_valid, error_msg = self.authenticate_api_key()
            if not is_valid:
                self.send_response(401)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': error_msg}).encode('utf-8'))
                return

        if parsed_path.path == '/api/clear':
            instance = getattr(self.server, 'instance', None)
            if not instance:
                self.send_error(500, 'Server instance not found.')
                return

            result_code = instance.clearjobq()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'result_code': result_code}).encode('utf-8'))
        else:
            self.send_error(404, 'File not found.')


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
        # track active jobs
        self.active_jobs = []
        self.active_jobs_lock = threading.Lock()
        # priority blocking setting
        self.priority_blocking = botsglobal.ini.getboolean("jobqueue", "priority_blocking", False)
        # priority for reserved threads
        self.reserved_priority_threshold = botsglobal.ini.getint("jobqueue", "reserved_priority_threshold", 1)

    def addjob(self, task, priority, priority_blocking=None, arguments=None):
        """Add job to queue"""
        if not task:
            logger.error(_('No task specified.'))
            return 2

        # Ensure task is a list and starts with 'bots-engine' if it's a bots task
        if isinstance(task, str):
            if task == 'isup':
                logger.info(_('%s is up.'), __name__)
                return 0
            if task not in AUTHORIZED_TASKS:
                task = ['bots-engine', task]
            else:
                task = [task]
        elif isinstance(task, list):
            if task and task[0] == 'isup':
                logger.info(_('%s is up.'), __name__)
                return 0
            if task and task[0] not in AUTHORIZED_TASKS:
                task.insert(0, 'bots-engine')

        # Add arguments if provided (REST API support)
        if arguments:
            if isinstance(arguments, list):
                for arg in arguments:
                    if not arg.startswith('-a'):
                        task.append('-a' + str(arg))
                    else:
                        task.append(str(arg))
            else:
                if not str(arguments).startswith('-a'):
                    task.append('-a' + str(arguments))
                else:
                    task.append(str(arguments))

        # Filter dangerous task, as non-bots-tasks might be started ...
        # authorise only bots tasks.
        if task[0] not in AUTHORIZED_TASKS:
            logger.error(_('Invalid task received: %(task)s'), {'task': task})
            return 3
        # canonize task (to better find duplicates)??.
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
                logger.warning(_('Duplicate job not added (already in queue): %(task)s'), {'task': task})
                return 4
        # check if job is already active
        with self.active_jobs_lock:
            for job in self.active_jobs:
                if job[TASK] == task:
                    logger.warning(_('Duplicate job not added (already active): %(task)s'), {'task': task})
                    return 4
        # add the job
        self.jobcounter += 1
        # Use provided priority_blocking, or fallback to server default
        if priority_blocking is None:
            priority_blocking = self.priority_blocking
        job = [priority, self.jobcounter, task, priority_blocking]
        self.jobqueue.put(job)
        logger.info(
            _('Added job %(job)s, priority %(priority)s, blocking %(blocking)s: %(task)s'),
            {'job': self.jobcounter, 'priority': priority, 'blocking': priority_blocking, 'task': task},
        )
        self._sort()
        return 0

    def listjobs(self):
        """List jobs queue"""
        with self.active_jobs_lock:
            active = list(self.active_jobs)
        queued = []
        if not self.jobqueue.empty():
            queued = list(self.jobqueue.queue)
        return {'active': active, 'queued': queued}

    def start_job(self, job):
        """Mark job as active"""
        with self.active_jobs_lock:
            self.active_jobs.append(job)

    def finish_job(self, job):
        """Mark job as finished"""
        with self.active_jobs_lock:
            if job in self.active_jobs:
                self.active_jobs.remove(job)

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
            # In Bots, priority 1 is highest, 9 is lowest.
            # Sort by priority (ascending), then by jobnumber (ascending) for FIFO within same priority.
            jobs.sort()
            self.jobqueue.queue.clear()
            self.jobqueue.queue.extend(jobs)
            logger.debug(
                'Sorted jobs queue: \n%s',
                "\n".join([repr(job) for job in self.jobqueue.queue])
            )
            # Unlock queue
            self.jobqueue.mutex.release_lock()

    def check_priority_block_and_start(self, job, is_reserved=False):
        """
        Check if there are jobs in the queue or active list with a HIGHER priority than the given job.
        If priority_blocking is enabled for this job, it cannot start if there are jobs with higher priority.
        In Bots: higher priority means a LOWER numeric value.
        If is_reserved is True, the job must have a priority <= reserved_priority_threshold.
        If NO blocking is found, the job is immediately marked as active (atomic operation).
        Returns: True if blocked/not allowed, False if job started.
        """
        target_priority = job[PRIORITY]

        if is_reserved and target_priority > self.reserved_priority_threshold:
            return True

        # Lock both queue and active_jobs to ensure atomicity
        self.jobqueue.mutex.acquire_lock()
        try:
            with self.active_jobs_lock:
                if job[PRIORITY_BLOCKING]:
                    # Check active jobs for higher priority
                    for active_job in self.active_jobs:
                        if active_job[PRIORITY] < target_priority:
                            return True

                    # Check queue for higher priority
                    for q_job in self.jobqueue.queue:
                        if q_job[PRIORITY] < target_priority:
                            return True

                # No blocking, mark as active
                self.active_jobs.append(job)
                return False
        finally:
            self.jobqueue.mutex.release_lock()


def action_when_time_out(maxruntime, job, proc, kill=False):  # pylint: disable=unused-argument
    """Function called when a job subprocess timeout is reached."""
    # pylint: disable=possibly-unused-variable
    jobnumber, task_to_run = job[1:]
    logger.error(_('Job %(jobnumber)s exceeded maxruntime of %(maxruntime)s minutes'), locals())
    botslib.sendbotserrorreport(
        _('[Bots Job Queue] - Job exceeded maximum runtime'),
        _('Job %(jobnumber)s exceeded maxruntime of %(maxruntime)s minutes:\n %(task_to_run)s')
        % locals()
    )
    if kill and not proc.returncode:
        logger.info(_('Terminating job %(jobnumber)s: %(task_to_run)s'), locals())
        proc.terminate()
        if not proc.returncode:
            logger.info(_('Killing job %(jobnumber)s: %(task_to_run)s'), locals())
            proc.kill()


def launcher(jobqueue_instance, maxruntime, is_reserved=False):
    """
    Bots jobqueue launcher
    Listen jobs in queue and subprocess each one
    """
    jobqueue = jobqueue_instance.jobqueue
    timeout = maxruntime * 60
    # allow jobqserver to start
    time.sleep(2)
    thread_name = threading.current_thread().name
    logger.debug(_('Job launcher thread %(thread_name)s started (reserved=%(is_reserved)s)'), locals())

    while True:
        try:
            # We need to peek or check the queue without immediately removing
            # if priority blocking is active or if we are a reserved thread.
            job = jobqueue.get(block=True)
        except Exception:
            continue

        if job:
            if jobqueue_instance.check_priority_block_and_start(job, is_reserved=is_reserved):
                # Job is blocked by a higher priority job in queue or active,
                # OR this is a reserved thread and job priority is not high enough.
                # Put it back and wait a bit.
                jobqueue.put(job)
                jobqueue_instance._sort()
                time.sleep(1)
                continue

            jobnumber = job[JOBNUMBER]
            task_to_run = list(job[TASK])  # Make a copy to avoid modifying the original

            # Resolve 'bots-engine' to full path if it's not a full path and we have it in AUTHORIZED_TASKS
            if task_to_run[0] in BOTS_TASKS:
                for authorized_task in AUTHORIZED_TASKS:
                    if os.path.isabs(authorized_task) and os.path.basename(authorized_task) == task_to_run[0]:
                        task_to_run[0] = authorized_task
                        break

                # Check if -c flag is present, if not add it using the server's config directory
                has_config = False
                for arg in task_to_run[1:]:
                    if arg.startswith('-c'):
                        has_config = True
                        break
                if not has_config:
                    config_dir = botsglobal.ini.get('directories', 'config')
                    if config_dir:
                        config_dir = os.path.abspath(config_dir)
                        task_to_run.insert(1, '-c' + config_dir)

            logger.log(LOG_LEVELS['START'], _('Starting job %(jobnumber)s: %(task_to_run)s'), locals())
            try:
                starttime = time.time()
                proc = subprocess.Popen(task_to_run, stdout=STDOUT, stderr=STDERR)
                # Start a timer thread for process timeout action
                timer = threading.Timer(
                    timeout,
                    action_when_time_out,
                    args=(
                        maxruntime,
                        job,
                        proc,
                        botsglobal.ini.getboolean("jobqueue", "killjobsintimeout", False),
                    ),
                )
                timer.start()

                # Wait for process to finish (this makes the thread serial,
                # but we have multiple threads for parallelism)
                outs, errs = proc.communicate()
                timer.cancel()

                time_taken = time.time() - starttime
                returncode = proc.returncode

                if returncode != 0:
                    logger.error(_('job %(job)s, exit with code %(returncode)s'),
                                 {'job': job, 'returncode': returncode})
                if errs:
                    if isinstance(errs, bytes):
                        errs = errs.decode()
                    if returncode != 0:
                        logger.error("%s%s", os.linesep, errs)
                    else:
                        logger.log(LOG_LEVELS["STDERR"], "%s %s", os.linesep, errs)
                if outs:
                    if isinstance(outs, bytes):
                        outs = outs.decode()
                    logger.log(LOG_LEVELS['STDOUT'], "%s %s", os.linesep, outs)

                logger.log(
                    LOG_LEVELS['DONE'],
                    _(
                        'Finished job %(jobnumber)s, elapsed time: %(time_taken)s,'
                        ' exit code %(returncode)s'
                    ),
                    {"jobnumber": jobnumber, "time_taken": time_taken, "returncode": returncode},
                )
            except Exception as exc:  # pylint: disable=broad-exception-caught
                logger.error(
                    _("Error starting job %(jobnumber)s: %(exc)s"),
                    {"jobnumber": jobnumber, "exc": exc},
                )
                botslib.sendbotserrorreport(
                    _('[Bots Job Queue] - Error starting job'),
                    _('Error starting job %(jobnumber)s:\n %(task_to_run)s\n\n %(exc)s') % locals(),
                )
            finally:
                jobqueue_instance.finish_job(job)
                jobqueue.task_done()
        # End of while True loop


def start():
    """
    Start Bots Jobqueue
    """
    usage = """
    This is "%(name)s" version %(version)s,
    part of Bots open source edi translator (https://bots-edi.org).

    Server program that ensures only a single bots-engine runs at any time,
    and no engine run requests are lost/discarded.
    Each request goes to a queue and is run in sequence when the previous run completes.

    # Use of the job queue is optional and must be configured in bots.ini (jobqueue section):
        enabled = True

    # To authorize custom task to be launched, add in bots.ini (jobqueue section):
        authorized_tasks = /path/bin/custom /path/bin/custom2

    # Kill Jobs in timeout (jobs exceeded maxruntime)
        killjobsintimeout = False

    Usage:
        %(name)s -c<directory>

    Options:
        -c<directory>   directory for configuration files (default: config).

    """ % {
        'name': os.path.basename(sys.argv[0]),
        'version': botsglobal.version,
    }

    # ***command line arguments**************************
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
        print(_('Error: bots jobqueue is not enabled in %(configdir)s/bots.ini') % {
            'configdir': botsglobal.ini.get('directories', 'config')})
        sys.exit(1)

    botsglobal.logger = botsinit.initserverlogging(__name__)
    # atexit.register(logging.shutdown)
    logger.log(STARTINFO, _('Starting ...'))
    logger.log(
        STARTINFO,
        _('configdir: "%(configdir)s".'),
        {'configdir': botsglobal.ini.get('directories', 'config')},
    )
    # AUTHORIZED_TASKS in bots.ini
    if botsglobal.ini.get('jobqueue', 'authorized_tasks', False):
        authorized_tasks = botsglobal.ini.get('jobqueue', 'authorized_tasks').strip()
        globals()['AUTHORIZED_TASKS'] += list(filter(
            bool, authorized_tasks.replace(',', ' ').replace(';', ' ').split(' ')))
    logger.debug('AUTHORIZED_TASKS: %s', AUTHORIZED_TASKS)

    # Init job queue
    jobqueue_obj = queue.Queue()
    jobqueue_instance = Jobqueue(jobqueue_obj)
    atexit.register(jobqueue_obj.join)

    # start launcher thread(s)
    maxruntime = botsglobal.ini.getint('settings', 'maxruntime', 60)
    nr_threads = botsglobal.ini.getint('jobqueue', 'nr_threads', 1)
    nr_reserved_threads = botsglobal.ini.getint('jobqueue', 'nr_reserved_threads', 0)

    # Start normal threads
    for i in range(nr_threads):
        launcher_thread = threading.Thread(
            name=f'launcher_{i}',
            target=launcher,
            args=(jobqueue_instance, maxruntime, False),
        )
        launcher_thread.start()
        atexit.register(launcher_thread.join)

    # Start reserved threads
    for i in range(nr_reserved_threads):
        launcher_thread = threading.Thread(
            name=f'launcher_res_{i}',
            target=launcher,
            args=(jobqueue_instance, maxruntime, True),
        )
        launcher_thread.start()
        atexit.register(launcher_thread.join)

    port = botsglobal.ini.getint('jobqueue', 'port', 28082)
    host = botsglobal.ini.get('jobqueue', 'host', 'localhost')
    # the main thread is the xmlrpc server:
    # all adding, getting etc for jobqueue is done via xmlrpc.
    server = SimpleXMLRPCServer((host, port), requestHandler=JobqueueRequestHandler, logRequests=False, allow_none=True)
    server.register_instance(jobqueue_instance)
    atexit.register(server.shutdown)
    logger.log(
        STARTINFO,
        _('Listening xmlrpc request on port: "%(port)s".'),
        {'port': port},
    )

    try:
        server.serve_forever()

    except (KeyboardInterrupt, SystemExit):
        sys.stderr.write(os.linesep)

    logger.info(_('Exiting ...'))
    os.kill(os.getpid(), signal.SIGTERM)


if __name__ == '__main__':
    start()
