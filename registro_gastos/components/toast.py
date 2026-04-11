"""
Toast notification helpers for Reflex application.

Provides wrapper functions for rx.toast with preset configurations
for success, error, warning, and info notifications.
"""

import reflex as rx


def toast_success(message: str):
    """
    Display a success toast notification.

    Args:
        message: The success message to display.
    """
    return rx.toast.success(message)


def toast_error(message: str):
    """
    Display an error toast notification.

    Args:
        message: The error message to display.
    """
    return rx.toast.error(message)


def toast_warning(message: str):
    """
    Display a warning toast notification.

    Args:
        message: The warning message to display.
    """
    return rx.toast.warning(message)


def toast_info(message: str):
    """
    Display an informational toast notification.

    Args:
        message: The info message to display.
    """
    return rx.toast.info(message)
