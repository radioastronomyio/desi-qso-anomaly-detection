"""Linux resource sampler for one W2 worker tree, with per-stage receipts."""

import os
import shutil
import subprocess
import sys
import time

import psutil

from .full_keys import emit, root


def main():
    tag, module = sys.argv[1:]
    t = time.monotonic()
    free = shutil.disk_usage(root()).free
    proc = subprocess.Popen([sys.executable, "-B", "-m", "dqad_audit." + module])
    parent = psutil.Process(proc.pid)
    peak = 0
    io = {}
    while proc.poll() is None:
        total = 0
        try:
            for p in [parent, *parent.children(recursive=True)]:
                try:
                    total += p.memory_info().rss
                    st = p.io_counters()
                    io[p.pid] = (st.read_bytes, st.write_bytes, st.read_chars, st.write_chars)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        peak = max(total, peak)
        if peak >= 62 * 2**30 or free - shutil.disk_usage(root()).free > 30 * 2**30:
            for p in parent.children(recursive=True):
                p.terminate()
            proc.terminate()
            raise RuntimeError("approaching budget")
        time.sleep(0.25)
    result = dict(
        seconds=time.monotonic() - t,
        peak_sampled_process_tree_rss=peak,
        free_start=free,
        free_end=shutil.disk_usage(root()).free,
        read_write_and_logical_bytes=[sum(a) for a in zip(*io.values(), strict=True)],
        status=proc.returncode,
        blas_threads=os.environ["OPENBLAS_NUM_THREADS"],
        sample_interval=0.25,
    )
    emit("resources_" + tag + ".json", result)
    print(tag, result)
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
