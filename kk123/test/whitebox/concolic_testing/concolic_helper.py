"""Small helper that records which lines of a function a CONCRETE run executes.

Concolic (CONCrete + symbOLIC) testing runs the program on a real input and,
at the same time, records the path it followed. ``run_concrete`` records the
executed line numbers (relative to the ``def`` line) of the target function,
so every concolic iteration can PROVE that it explored a path not seen before.

It works side by side with coverage.py: on Python 3.12+ it uses
``sys.monitoring`` with its own tool id; on older versions it uses sys.settrace.
"""

import sys


def run_concrete(func, *args):
    """Run ``func(*args)``; return (result_or_exception_name, executed_line_tuple)."""
    code = func.__code__
    lines = []
    if hasattr(sys, "monitoring"):
        return _run_with_monitoring(func, args, code, lines)
    return _run_with_settrace(func, args, code, lines)


def _call(func, args):
    try:
        return func(*args)
    except Exception as error:          # an exception is also an observed outcome
        return type(error).__name__


def _run_with_monitoring(func, args, code, lines):
    monitoring = sys.monitoring
    tool = next(i for i in (2, 3, 4, 5) if monitoring.get_tool(i) is None)
    monitoring.use_tool_id(tool, "concolic_helper")

    def on_line(code_object, line_number):
        if code_object is code:
            lines.append(line_number - code.co_firstlineno)

    monitoring.register_callback(tool, monitoring.events.LINE, on_line)
    monitoring.set_local_events(tool, code, monitoring.events.LINE)
    try:
        outcome = _call(func, args)
    finally:
        monitoring.set_local_events(tool, code, 0)
        monitoring.register_callback(tool, monitoring.events.LINE, None)
        monitoring.free_tool_id(tool)
    return outcome, tuple(lines)


def _run_with_settrace(func, args, code, lines):
    """Python < 3.12: only one tracer can be active, so if coverage.py is
    running we pause it for one recorded run, then run the function again
    normally so coverage still measures it. (Every Member D function gives
    the same result when called twice with the same input.)"""
    previous = sys.gettrace()

    def global_tracer(frame, event, arg):
        if frame.f_code is not code:
            return None

        def local_tracer(frame, event, arg):
            if event == "line":
                lines.append(frame.f_lineno - code.co_firstlineno)
            return local_tracer
        return local_tracer

    sys.settrace(global_tracer)
    try:
        outcome = _call(func, args)
    finally:
        sys.settrace(previous)
    if previous is not None:
        outcome = _call(func, args)
    return outcome, tuple(lines)