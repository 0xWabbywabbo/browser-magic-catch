"""Browser-magic-catch CLI package.

This package provides a fast command-line interface for browser automation.
The CLI uses a daemon architecture for persistent browser sessions.

Usage:
    browser-magic-catch open https://example.com
    browser-magic-catch click 5
    browser-magic-catch type "Hello World"
    browser-magic-catch python "print(browser.url)"
    browser-magic-catch close
"""

__all__ = ['main']


def __getattr__(name: str):
	"""Lazy import to avoid runpy warnings when running as module."""
	if name == 'main':
		from browser_agent.skill_cli.main import main

		return main
	raise AttributeError(f'module {__name__!r} has no attribute {name!r}')
