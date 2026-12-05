import os
import sys
import time

inizio = time.monotonic()
from quadrio_gen import due_fasi_calcio

due_fasi_calcio._INIZIO_CLI = inizio
os.environ[due_fasi_calcio.ENV_LOG_TEMPI] = sys.argv[1]
sys.argv = sys.argv[:1]
due_fasi_calcio.main()
