#!/usr/bin/env python3
"""Entry point for the Fitness Center Management System."""

from fitness_center.app import FitnessCenterApp

if __name__ == "__main__":
    try:
        app = FitnessCenterApp()
        app.run()
    except RuntimeError as exc:
        print(exc)
