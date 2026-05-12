## Job Queue Management

The Bots Job Queue ensures that EDI tasks (like `bots-engine`) are executed orderly, preventing race conditions and managing system resources through a prioritized queue system.

### Adding Jobs to the Queue

Jobs can be added to the queue through two primary methods:

#### 1. Command Line / XML-RPC (`job2queue.py`)
The `job2queue.py` script acts as an XML-RPC client that communicates with the `jobqueueserver`.
- **Usage:** `bots-job2queue [-p<priority>] [-b] [-a<parameters>] job`
- **Priority (`-p`):** Numeric value from 1 (highest) to infinity.
- **Blocking (`-b`):** If set, the job will not start if any jobs with a higher priority (lower number) are currently in the queue or active.
- **Arguments (`-a`):** Pass specific parameters to the task. These parameters can be accessed in any script by calling botsglobal.commandline_arguments.

#### 2. REST API
The `jobqueueserver` provides a modern REST interface for job management.
- **Authentication:** Requires an `apikey` parameter in the URL (e.g., `?apikey=YOUR_KEY`). API keys are managed in the `User` page of the Bots-GUI.
- **URL:** This service is available on the same port as the `jobqueueserver` configures in botsini (default: 28082). `http://hostname:28082`
- **Endpoints:**
    - `POST /api/add`: Add a job. Expects a JSON payload: `{"task": "myroute", "priority": 5, "priority_blocking": false, "arguments": "{\"key\":\"value\"}"}`.
    - `GET /api/status`: Returns JSON overview of active and queued jobs.
    - `DELETE /api/clear`: Clears all waiting jobs from the queue.

### Viewing Job Status
By default the jobqueueserver will display a summary of all active jobs in the queue, without using the REST API.
- **URL:** `http://hostname:28082`
- **Response:** HTML page containing a list of active jobs and their status.

### Threading and Execution

The `jobqueueserver` uses a multi-threaded architecture to handle jobs:

#### Thread Types
- **Normal Threads (`nr_threads`):** General purpose threads that pick up any job from the queue based on priority.
- **Reserved Threads (`nr_reserved_threads`):** Dedicated threads that only execute high-priority jobs. A job is considered high-priority if its priority value is less than or equal to the `reserved_priority_threshold`.
Make sure you've got enough CPU cores to accommodate the number of simultanious threads configured. This can vary depending on the complexity and therefor systemload of the translations.

#### Parallelism
Each launcher thread starts the `bots-engine` as a separate sub-process. This ensures memory isolation and prevents one failing translation from affecting others. The number of simultaneous jobs is governed by the total number of threads configured.

### Configuration (`bots.ini`)

Settings for the job queue are located in the `[jobqueue]` section of `bots.ini`:

| Parameter                     | Description                                                               | Default     |
|:------------------------------|:--------------------------------------------------------------------------|:------------|
| `enabled`                     | Enable or disable the job queue server.                                   | `False`     |
| `port`                        | Port for XML-RPC and REST API.                                            | `28082`     |
| `host`                        | Bind HTTP and REST API to this IP. Set to f.e. 0.0.0.0 to open to network | `localhost` |
| `nr_threads`                  | Number of normal launcher threads.                                        | `1`         |
| `nr_reserved_threads`         | Number of threads reserved for high-priority jobs.                        | `0`         |
| `reserved_priority_threshold` | Priority level at or below which a job can use reserved threads.          | `1`         |
| `priority_blocking`           | Default blocking behavior if not specified per job.                       | `False`     |
| `killjobsintimeout`           | If `True`, kills jobs that exceed `maxruntime`.                           | `False`     |

The `maxruntime` (in minutes) is defined under the `[settings]` section and applies to all jobs to prevent hanging processes from exhausting the thread pool.