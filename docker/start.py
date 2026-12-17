"""Initialize a newly mounted volume and permanently drop privileges before serving."""

import os
import pwd

os.umask(0o077)
if os.getuid() == 0:
    user = pwd.getpwnam("rice")
    os.chown("/data", user.pw_uid, user.pw_gid)
    os.setgroups([])
    os.setgid(user.pw_gid)
    os.setuid(user.pw_uid)
    # libpq looks for optional TLS client files relative to HOME.
    # setuid alone leaves the root process's environment in place.
    os.environ.update(HOME=user.pw_dir, USER=user.pw_name, LOGNAME=user.pw_name)
os.execvp(
    "uvicorn",
    [
        "uvicorn",
        "backend.app.main:app",
        "--host",
        "0.0.0.0",
        "--port",
        os.getenv("PORT", "8000"),
        "--workers",
        "1",
        "--no-access-log",
    ],
)
