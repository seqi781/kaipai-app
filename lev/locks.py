"""A whole-machine lock on a file, on Linux, macOS and Windows (fcntl doesn't exist on Windows).

    with open(path, "w") as f:
        lock(f)                  # waits until no other process holds it
        lock(f, blocking=False)  # or: raises BlockingIOError right away if another process holds it
        ...                      # released when the file is closed (or the process ends)

    f = seat([a, b, c])          # any one of several (a lock with three seats for the whole machine)
"""

import os
import time

if os.name == "nt":
    import msvcrt

    def lock(f, blocking: bool = True) -> None:
        f.seek(0)
        while True:
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)  # lock the first byte
                return
            except OSError:
                if not blocking:
                    raise BlockingIOError("locked by another process") from None
                time.sleep(0.5)

else:
    import fcntl

    def lock(f, blocking: bool = True) -> None:
        fcntl.flock(f, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))


def seat(paths, wait: bool = True, poll: float = 1.0):
    """One of several whole-machine locks (len(paths) seats for the whole computer): the open file of the first
    free one, held until it is closed. All taken: wait for one (polling), or None with wait=False."""
    while True:
        for p in paths:
            f = open(p, "a+")  # not "w": that would wipe what the one holding it wrote there
            try:
                lock(f, blocking=False)
                return f
            except OSError:
                f.close()
        if not wait:
            return None
        time.sleep(poll)
