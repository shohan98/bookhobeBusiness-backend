#!/usr/bin/env python3
import sys

from django.core.management import execute_from_command_line

from runtime import configure


if __name__ == "__main__":
    configure()
    execute_from_command_line(sys.argv)
