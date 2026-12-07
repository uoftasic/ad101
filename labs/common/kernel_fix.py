"""A fix for a kernel bug that can hang a cell: ipykernel 7.0 to 7.3.

Each lab's Setup cell imports it, through the lab's src/kernel_fix.py. In
ipykernel 7.0 to 7.3 (IIC-OSIC-TOOLS 2026.08 has 7.3.0; 2026.11 has 7.4.0,
where apply() does nothing), the kernel reads
requests from its shell socket through a ZMQStream but writes its replies to
that socket directly. A request that
arrives while a reply is being written can stay unread: the kernel sits idle,
and VS Code shows the cell it sent as running until something else sends the
kernel a message. ipympl's plots make this much more likely, because each
plot's view in VS Code sends the kernel messages of its own while Run All
goes on.

ipykernel 7.4.0 fixes it (ipython/ipykernel#1529) by writing the replies
through the same ZMQStream. apply() does that in the running kernel. It does
nothing, and returns False, outside an ipykernel kernel, with ipykernel 7.4
or later, or when the kernel's internals aren't the ones it expects.
"""

from __future__ import annotations


def _ipykernel_version():
    import ipykernel

    info = getattr(ipykernel, "version_info", None)
    if info:
        return tuple(int(x) for x in info[:2] if isinstance(x, int))
    major, minor = (ipykernel.__version__.split(".") + ["0"])[:2]
    return int(major), int("".join(c for c in minor if c.isdigit()) or 0)


def apply() -> bool:
    """Send this kernel's shell replies through its shell ZMQStream."""
    try:
        from IPython import get_ipython

        if not (7, 0) <= _ipykernel_version() < (7, 4):
            return False
        kernel = getattr(get_ipython(), "kernel", None)
        thread = getattr(kernel, "shell_channel_thread", None)
        stream = getattr(kernel, "shell_stream", None)
        if thread is None or stream is None or stream.io_loop is not thread.io_loop:
            return False
        manager = thread.manager
        main_to_shell = manager._main_to_shell_channel
    except Exception:
        return False

    def send_on_shell_channel(msg):
        # Runs in the shell channel thread, which owns the stream.
        stream.send_multipart(msg)

    # Subshells created later use the manager's method; the main shell's
    # replies arrive on main_to_shell, whose callback was bound at start-up.
    manager._send_on_shell_channel = send_on_shell_channel
    thread.io_loop.add_callback(main_to_shell.on_recv, thread.io_loop, send_on_shell_channel)
    return True


applied = apply()
